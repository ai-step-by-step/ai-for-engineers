"""The pages of the course are the ones that their programs write, and their links open. Run: python3 -m unittest discover site
What needs a browser is in course/check.py."""
import importlib.util
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "course/es"))
import translate
LESSONS = {1: "why-it-invents prompts context formats failures challenge model-notebook model-guide", 2: "choose tools loop check paid first-agent-notebook first-agent-guide", 3: "harness permissions memory instructions recovery person own scholarship harness-notebook harness-guide",
           4: "connect documents extraction outside building connect-notebook connect-guide", 5: "review plan several fund complex-notebook complex-guide", 6: "trace changes model versions travel closing production-notebook production-guide"}
PAGES = ["index.html"] + [f"level-{n}/{x}index.html" for n, names in LESSONS.items() for x in ["", *(f"{name}/" for name in names.split())]]


class Course(unittest.TestCase):
    def test_every_page_exists_and_no_other(self):
        found = {str(p.relative_to(ROOT / "course")) for p in (ROOT / "course").rglob("index.html")}
        self.assertEqual(found, set(PAGES))

    def test_the_pages_are_the_ones_that_their_programs_write(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = pathlib.Path(folder) / "course"
            shutil.copytree(ROOT / "course", copy)
            for name in ("levels", "site", "concepts", "architectures"):
                os.symlink(ROOT / name, pathlib.Path(folder) / name)
            programs = [*sorted(copy.glob("level-*/pages.py")), copy / "home/list.py"]
            if importlib.util.find_spec("markdown"):   # the notebooks and the guides, as pages
                programs.append(copy / "books.py")
            for program in programs:
                subprocess.run([sys.executable, "-B", program], check=True, capture_output=True)
            for page in PAGES:
                self.assertEqual((copy / page).read_text(), (ROOT / "course" / page).read_text(), page)

    def test_every_link_opens_something(self):
        guides = {"architectures", "concepts", "decisions"}
        for page in PAGES:
            text = (ROOT / "course" / page).read_text()
            for link in re.findall(r'(?:href|src)="(?!https?:|data:)([^"]+)"', text) + re.findall(r"from '(\.[^']+)'", text):
                path, _, anchor = link.split("?")[0].partition("#")
                if anchor and not path:
                    self.assertIn(f'id="{anchor}"', text, f"{page}: {link}")
                target = pathlib.Path(os.path.normpath((ROOT / "course" / page).parent / path))
                inside = target.relative_to(ROOT / "course")
                if inside.parts and inside.parts[0] in guides:   # a guide: site/build.py writes it from its Markdown
                    target = ROOT / inside.with_name("README.md" if inside.name == "index.html" else inside.stem + ".md")
                self.assertTrue((target / "index.html").exists() if target.is_dir() else target.exists(), f"{page}: {link}")

    def test_the_spanish_has_each_text_and_nothing_old(self):
        """A text without Spanish stops translate.py. A Spanish text that no page uses is an old one."""
        for page in translate.ready():
            self.assertIn(f"{page}/index.html" if page else "index.html", PAGES)
        # These show a file of the repository as it is, and the file is in English
        english_only = {p.removesuffix("/index.html") for p in PAGES if p.endswith(("-notebook/index.html", "-guide/index.html"))}
        self.assertEqual({p.removesuffix("index.html").rstrip("/") for p in PAGES} - set(translate.ready()), english_only)
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            for page in translate.ready():
                (out / page).mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / "course" / page / "index.html", out / page / "index.html")
            pages, old = translate.build(out)
            self.assertEqual(old, [])
            for page in pages:
                english, spanish = (out / page / "index.html").read_text(), (out / "es" / page / "index.html").read_text()
                self.assertIn('<html lang="es"', spanish, page)
                self.assertIn('class="lang"', english, page)
                self.assertEqual(re.findall(r'\bid="([^"]+)"', english), re.findall(r'\bid="([^"]+)"', spanish), page)
                # The scripts inside a page are the same, except for their words and the lines that its "code" changes
                for before, after in translate.words_of(page).page.get("code", {}).get("index.html", []):
                    english = english.replace(before, after)
                code = [[["".join(p[1] for p in translate.pieces(x) if p[0] == "code")] for x in re.findall(r"<script[^>]*>([\s\S]*?)</script>", text)] for text in (english, spanish)]
                self.assertEqual(*code, page)

    def test_no_spanish_script_looks_for_an_english_word(self):
        """A name of the code, such as NOTE['It starts again.'], has to change with the text that it looks for. If not, the page shows another text, without an error."""
        def words(parts):
            for part in parts:
                if part[0] == "string":
                    yield part[2]
                elif part[0] == "template":
                    yield from part[1]
                    for value in part[2]:
                        yield from words(value)
        # Formats takes these four by their place, and not by their name
        by_place = {"level-1/formats/data.js": {"restart", "go back", "renew", "ask a person"}}
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            for page in translate.ready():
                (out / page).mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / "course" / page / "index.html", out / page / "index.html")
            translate.build(out)
            for page in translate.ready():
                texts = translate.words_of(page).page["text"]
                for file in (out / "es" / (page or "home")).glob("*.js"):
                    code = re.sub(r"^window\.ORIGINAL = .*\n", "", file.read_text())
                    left = {w for w in words(translate.pieces(code)) if texts.get(w, w) != w}
                    self.assertEqual(left - by_place.get(f"{page}/{file.name}", set()), set(), f"{page}/{file.name}")

    def test_no_page_has_an_address_of_one_computer(self):
        for file in (ROOT / "course").rglob("*"):
            if file.suffix in (".html", ".js", ".css", ".py", ".json", ".md") and "vendor" not in file.parts:
                self.assertIsNone(re.search(r"127\.0\.0\.1:41\d\d|/Users/|\b192\.168\.", file.read_text()), file)


if __name__ == "__main__":
    unittest.main()
