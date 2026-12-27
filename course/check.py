"""Opens every page of the course, in English and in Spanish, in a browser, on a computer and on a phone, light and dark: python3 course/check.py. It needs Playwright, and Chrome.
It stops with an error if a page has one, asks for a file that does not exist, is wider than the window, or has a link that does not open."""
import functools
import pathlib
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import serve
from playwright.sync_api import sync_playwright
from test_course import PAGES

SIZES = [("computer, light", {"viewport": {"width": 1280, "height": 800}, "color_scheme": "light"}), ("phone, dark", {"viewport": {"width": 390, "height": 844}, "color_scheme": "dark"})]


def look(job, address):
    (size, options), pages = job
    bad, links = [], set()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for name in pages:
            page = browser.new_page(**options)
            where = f"{name} ({size})"
            page.on("pageerror", lambda e: bad.append(f"{where}: {e}"))
            page.on("console", lambda m: m.type == "error" and bad.append(f"{where}: {m.text}"))
            page.on("response", lambda r: r.status >= 400 and bad.append(f"{where}: {r.status} {r.url}"))
            page.on("request", lambda r: r.url.startswith(("http:", "https:")) and not r.url.startswith(address) and bad.append(f"{where}: asks for {r.url}"))
            page.goto(address + name.removesuffix("index.html"), wait_until="load")
            page.wait_for_timeout(700)
            if page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                bad.append(f"{where}: wider than the window")
            links |= set(page.evaluate("[...document.links].map(a => a.href.split('#')[0])"))
            page.close()
        browser.close()
    return bad, links


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([sys.executable, "-B", ROOT / "site/build.py", folder], check=True, capture_output=True)
        server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=folder))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        address = f"http://127.0.0.1:{server.server_port}/"
        pages = PAGES + [f"es/{name}" for name in PAGES if (pathlib.Path(folder) / "es" / name).exists()]
        jobs = [(size, pages[i:i + 12]) for size in SIZES for i in range(0, len(pages), 12)]   # a new browser for each twelve: with more, it can stop without closing
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda job: look(job, address), jobs))
        bad, links = [b for r in results for b in r[0]], set().union(*(r[1] for r in results))
        for link in sorted(x for x in links if x.startswith(address)):
            path = pathlib.Path(folder) / link[len(address):].split("?")[0]
            if not (path / "index.html" if path.is_dir() else path).exists():
                bad.append(f"does not open: {link}")
    print("\n".join(bad) or f"{len(pages)} pages, {len(SIZES)} sizes, {sum(x.startswith(address) for x in links)} links: no errors")
    sys.exit(bool(bad))
