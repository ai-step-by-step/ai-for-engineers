"""The installed app, in Chrome: python3 course/check_app.py [folder for pictures]. It needs Playwright, and Chrome.
It saves the site, opens every page without a connection, in English and in Spanish, and changes to a new version when the reader accepts."""
import functools
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import offline
import serve
from playwright.sync_api import Error, sync_playwright

STORE = "ai-for-engineers/files"
bad, done = [], 0
asked, connection, broken = [], True, ""


def ok(what, right):
    global done
    done += 1
    if not right:
        bad.append(what)
        print("FAIL", what, flush=True)


class Handler(serve.Handler):
    """The site is in a folder of its address, as on GitHub Pages. Without a connection it answers nothing: the browser of the tests only stops the requests of the pages, and not the ones of the worker."""
    def do_GET(self):
        name = self.path.split("?")[0].removeprefix("/ai-for-engineers/")
        if connection or name != "sw.js":   # the browser looks for a new version by itself
            asked.append(name)
        if not connection:
            self.close_connection = True
        elif name == broken or not self.path.startswith("/ai-for-engineers/"):
            self.send_error(404)
        else:
            super().do_GET()


def listed(site):
    return json.loads(re.search(r"^const FILES = (.*);$", (site / "sw.js").read_text(), flags=re.M)[1])


def main(folder, pictures):
    global connection, broken
    site = folder / "ai-for-engineers"
    subprocess.run([sys.executable, "-B", ROOT / "site/build.py", site], check=True, capture_output=True)
    drafts = [name for name in ("architectures/basic-rag", "decisions/assistant-search", "decisions/how-to-search") if (site / name).exists()]
    server = serve.Server(("127.0.0.1", 0), functools.partial(Handler, directory=folder))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    root, files = f"http://127.0.0.1:{server.server_port}/ai-for-engineers/", listed(site)
    pages = [f for f in files if f.endswith(".html")]
    ok("no page links to a file that the app does not save", not [d for d in drafts for f in pages if f'{d}/' in (site / f).read_text()])

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        visit = browser.new_page()
        visit.goto(root)
        visit.wait_for_timeout(500)
        ok("a normal visit saves nothing", visit.evaluate("async () => !(await navigator.serviceWorker.getRegistrations()).length && !(await caches.keys()).length"))
        browser.close()

        # Chrome with --app opens a window without its bar, as an installed app
        open_app = lambda name: p.chromium.launch_persistent_context(folder / "profile", channel="chrome", args=[f"--app={root}{name}"], viewport={"width": 390, "height": 844})
        app = open_app("es/")
        page = app.pages[0]
        errors, failed = [], []
        page.on("pageerror", lambda e: errors.append(f"{page.url}: {e}"))
        page.on("requestfailed", lambda r: "ERR_ABORTED" in (r.failure or "") or failed.append(r.url))
        page.on("response", lambda r: r.status >= 400 and failed.append(r.url))
        note = page.locator(".app-note")

        def says(text, seconds=30):
            try:
                note.filter(has_text=text).wait_for(timeout=seconds * 1000)
                return True
            except Error:
                return False

        saved = lambda name=STORE: page.evaluate("async name => (await (await caches.open(name)).keys()).length", name)
        ok("the window is the one of an installed app", page.evaluate("matchMedia('(display-mode: standalone)').matches"))
        problems = app.new_cdp_session(page).send("Page.getInstallabilityErrors")["installabilityErrors"]
        ok(f"Chrome can install it: {problems}", not problems)
        ok("says that it is saved, in Spanish", says("Listo."))
        ok("has every file", saved() == len(set(files.values())))
        ok("the bar has a color", (page.evaluate("document.querySelector('meta[name=theme-color]')?.content") or "").startswith("rgb("))
        # Another site at the same address. Its files must stay
        page.evaluate("async () => (await caches.open('ai-made-simple/files')).put('/other', new Response('x'))")

        connection = False
        app.set_offline(True)
        asked.clear()
        for name in pages:
            failed.clear()
            try:
                page.goto(root + name.removesuffix("index.html"), wait_until="load")
                page.evaluate("document.fonts.ready.then(() => 1)")
                right = page.locator("h1").count() and page.evaluate("[...document.images].filter(i => i.loading !== 'lazy').every(i => i.complete && i.naturalWidth) && [...document.fonts].every(f => f.status !== 'error')")
            except Error as e:
                right = failed.append(str(e))
            ok(f"without a connection, {name} is complete {failed}", right and not failed)
        ok(f"without a connection, it asks the server for nothing {asked[:5]}", not asked)
        failed.clear()
        connection = True
        app.set_offline(False)

        # A new version: one page changes, and one file is new
        lesson = "level-1/prompts/index.html"
        def change(words):
            (site / lesson).write_text(re.sub(r"<h1([^>]*)>.*?</h1>", rf"<h1\1>{words}</h1>", (site / lesson).read_text(), count=1, flags=re.S))
        heading = lambda: page.locator("h1").first.text_content()
        page.goto(root + lesson)
        change("Version two")
        (site / "new.txt").write_text("new")
        offline.write_worker(site, drafts)
        # First, the server does not give one of the files: the reader stays in the old version, and nothing breaks
        broken = "new.txt"
        page.reload()
        page.wait_for_timeout(1500)
        ok("half a version is never shown", "two" not in heading() and not note.text_content())
        broken = ""
        failed.clear()
        asked.clear()
        page.reload()
        ok("says that there is a new version", says("There is a new version."))
        ok(f"downloads only what changed {sorted(set(asked))}", set(asked) == {lesson, "new.txt", "sw.js"})
        ok("the page does not change alone", "two" not in heading())
        if pictures:
            for name, place in (("course", lesson), ("home", "es/"), ("guides", "guides.html")):
                page.goto(root + place)
                says("version" if name != "home" else "versión")
                page.wait_for_timeout(600)
                page.screenshot(path=pictures / f"{name}.png")
                ok(f"the message fits in a phone: {name}", page.evaluate("(() => { const b = document.querySelector('.app-note').getBoundingClientRect(); return b.left >= 0 && b.right <= innerWidth && b.bottom <= innerHeight; })()"))
            page.goto(root + lesson)
            says("There is a new version.")
        with page.expect_event("load"):
            note.get_by_role("button", name="Update").click()
        ok("the button opens the new version", "two" in heading())
        page.wait_for_timeout(500)
        ok("what is not used any more is deleted", saved() == len(set(listed(site).values())))
        ok("the files of another site stay", saved("ai-made-simple/files") == 1)

        # The app stays open, another version comes, and the reader closes the app without pressing the button
        change("Version three")
        offline.write_worker(site, drafts)
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        ok("looks for a new version when the reader comes back", says("There is a new version."))
        app.close()
        app = open_app(lesson)
        page = app.pages[0]
        page.wait_for_timeout(1500)
        page.goto(root + lesson)
        ok("closing the app also changes the version", "three" in heading())
        page.evaluate("name => caches.delete(name)", STORE)
        page.reload()
        until = time.time() + 15
        while time.time() < until and saved() != len(set(listed(site).values())):
            page.wait_for_timeout(250)
        ok("saved files that were deleted come back", saved() == len(set(listed(site).values())))
        app.close()
        ok(f"no errors in the pages: {errors[:3]}", not errors)
        ok(f"no failed requests: {failed[:3]}", not failed)
    server.shutdown()
    print(f"{done - len(bad)} of {done}, with {len(pages)} pages without a connection")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        main(pathlib.Path(folder).resolve(), pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None)
    sys.exit(bool(bad))
