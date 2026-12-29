"""Every web page has the same format, which CONTRIBUTING.md explains. Run: python3 -m unittest discover site"""
import html
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

SITE = pathlib.Path(__file__).resolve().parent
OPENING = re.compile(r'<main>\s*<section class="hero"[^>]*>\s*<canvas role="img" aria-label="[^"]+"></canvas>\s*<p class="what-is">[^<]+</p>\s*<div class="end"><h1>(?:[^<]|<br>)+</h1><p class="why">[^<]+</p></div>\s*</section>')
# The pages of the course without a moving diagram: in a challenge, it would give the answer
CHALLENGES = ["level-1/challenge", "level-2/paid", "level-3/scholarship", "level-4/building", "level-5/fund", "level-6/travel"]
OWN = ["", "level-1/why-it-invents", "level-4/extraction", "level-2/tools"]   # their drawings move with their own scripts


def problems(html):
    """What is different in a page of the guides. An empty list is a page with the format."""
    found = []
    if not re.search(r'<header class="top"><a href="[./]+index\.html">AI for Engineers</a>', html):
        found.append("the line above does not lead to the course")
    if not OPENING.search(html):
        found.append("the first screen is not: drawing, what it is, title, and why it matters")
    if html.count("<h1") != 1:
        found.append("the title is not there once")
    if html.count('<div id="mv"></div><p class="mv-hide">') != 1 or not re.search(r'<script src="[^"]*base/move\.js"></script><script src="[^"]*base/moves\.js"></script><script src="[^"]+\.move\.js"></script>', html):
        found.append("there is no moving diagram, with its description and its scripts")
    if not re.search(r"import hero from '[./]+base/hero\.js';", html):
        found.append("the drawing of the first screen does not start")
    if html.count("aria-current=page") != 1 or not re.search(r'<section class="pages" id="pages">.*</section></div>\s*<nav class="go"', html, re.S):
        found.append("the list of the pages is not at the end, with this page in it")
    if "AGENTS.md</a>: the instructions for your coding agent" not in html:
        found.append("there is no link to the instructions for an agent")
    if "<picture" in html or "<!--" in html:
        found.append("something of the Markdown stayed: a drawing for GitHub, or a comment")
    return found


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        subprocess.run([sys.executable, "-B", SITE / "build.py", cls.folder.name], check=True, capture_output=True)
        folder = pathlib.Path(cls.folder.name)
        cls.home = (folder / "guides.html").read_text()  # the first page of the guides; the one of the course is index.html, see test_course.py
        every = {str(p.relative_to(folder)): p.read_text() for p in folder.rglob("*.html")}
        cls.moved = {name: every.pop(name) for name in [*every] if 'http-equiv="refresh"' in every[name]}
        cls.course = {name.removesuffix("index.html").strip("/"): html for name, html in every.items() if name == "index.html" or name.startswith(("level-", "es/"))}
        cls.pages = {name: html for name, html in every.items() if name.startswith(("concepts/", "architectures/"))}
        cls.rest = set(every) - {"guides.html"} - set(cls.pages) - {f"{name}/index.html".lstrip("/") for name in cls.course}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_every_page_has_the_same_format(self):
        self.assertEqual(len(self.pages), 39)
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertEqual(problems(html), [])

    def test_every_page_of_the_course_has_the_same_design(self):
        """All of them open with the drawing of spheres, and all but the challenges have a moving diagram."""
        self.assertEqual(self.rest, set())
        self.assertGreater(len(self.course), 90)
        for name, html in self.course.items():
            with self.subTest(page=name or "the first page"):
                place = name.removeprefix("es").strip("/")
                self.assertRegex(html, r'<section class="hero"[^>]*>\s*<canvas')
                self.assertEqual(html.count("<h1"), 1)
                self.assertIn('"imports":{"three"', html)
                if place not in OWN:
                    self.assertEqual("base/move.js" in html, place not in CHALLENGES)

    def test_every_page_has_a_way_out(self):
        """The line above comes back, a button goes up (base/top.js), and at the end of a lesson there are links to other pages and to its level."""
        for name, html in {"guides.html": self.home, **self.pages, **self.course}.items():
            with self.subTest(page=name or "the first page"):
                self.assertRegex(html, r'base/top\.css[^>]*>.*<script src="[^"]*base/top\.js')
                self.assertEqual(html.count('<header class="top">'), 1)
                place = name.removeprefix("es").strip("/")
                if place.count("/") == 1 and place.startswith("level-"):
                    self.assertRegex(html, r'<header class="top">.*<a class="at" href="(\.\./|\.\./\.\./level-1/)">')
                    end = re.search(r'<nav class="go".*?</nav>', html, re.S)
                    self.assertTrue(end and end[0].count("<a ") >= 1)

    def test_the_home_page_leads_to_every_lesson_once(self):
        self.assertNotIn("<!--", self.home)
        self.assertRegex(self.home, OPENING)
        self.assertEqual(self.home.count('<div id="mv"></div><p class="mv-hide">'), 1)
        self.assertEqual(sorted(re.findall(r'<li><a href="([^"]+)"><small>', self.home)), sorted(self.pages))

    def test_an_old_address_opens_the_page_that_has_its_topic(self):
        self.assertEqual(len(self.moved), 18)
        for name, html in self.moved.items():
            place = pathlib.Path(self.folder.name) / name
            new = re.search(r'content="0;url=([^"]+)"', html)[1]
            self.assertEqual(problems((place.parent / new).read_text()), [], name)
            self.assertIn(f'<a href="{new}">', html)

    def test_every_link_to_a_page_opens_one(self):
        folder = pathlib.Path(self.folder.name).resolve()
        for name, html in {"guides.html": self.home, **self.pages}.items():
            for href, anchor in re.findall(r'href="(?!\w+:)([^"#]*\.html)?(?:#([^"]+))?"', html):
                page = (folder / name).parent / href if href else folder / name
                self.assertTrue(page.exists(), f"{name}: {href}")
                if anchor:
                    self.assertIn(f'id="{anchor}"', page.read_text(), f"{name}: {href}#{anchor}")

    def test_the_code_boxes_show_the_real_files(self):
        found = 0
        for name, page in self.pages.items():
            self.assertNotIn("<!-- code", page, name)
            self.assertNotIn("<!-- end of code", page, name)
            for box in re.findall(r'<details class="code".*?</details>', page, re.S):
                found += 1
                tabs, editors = re.findall(r'role="tab" ', box), re.findall(r'<pre class="editor".*?aria-label="([^"]+)"><code>(.*?)</code></pre>', box, re.S)
                self.assertEqual(len(tabs), len(editors), name)
                for file, code in editors:
                    path = SITE.parent / pathlib.Path(name).parent / "example" / file
                    if not path.exists():
                        path = SITE.parent / "architectures/rag/example/short-documents" / file
                    self.assertEqual(html.unescape(re.sub(r"<[^>]+>", "", code)), path.read_text().rstrip("\n"), file)
        self.assertTrue(found)

    def test_the_check_sees_a_page_that_is_different(self):
        changes = [("<canvas", "<div"), ('<p class="why">', '<p class="other">'), ('<div id="mv">', "<div>"), ("base/hero.js", "hero.js"), ("base/moves.js", "moves.js"), (" aria-current=page", ""), ("AGENTS.md</a>: the instructions", "Agents</a>: the instructions"),
                   ("</main>", "<picture></picture></main>")]
        for name, html in self.pages.items():   # all of them: the first one is not the same on each computer
            for old, new in changes:
                with self.subTest(page=name, change=new):
                    self.assertNotEqual(problems(html.replace(old, new)), [])


if __name__ == "__main__":
    unittest.main()
