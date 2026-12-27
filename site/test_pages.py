"""Every web page has the same format, which CONTRIBUTING.md explains. Run: python3 -m unittest discover site"""
import html
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

SITE = pathlib.Path(__file__).resolve().parent
TOPICS = re.compile(r'<body[^>]*><p class="topics" role="navigation" aria-label="Topics">(.*?)</p><main>')
HEADER = re.compile(
    r'<main><nav aria-label="Pages, by number">(?P<numbers>.*?)</nav>'
    r'<section id="top"><h1>[^<]*(?:<code>.*?</code>[^<]*)*</h1>'
    r'<div class="start"><p><b>You will learn:</b> [^<]+</p><p class="ways">(?P<ways>.*?)</p></div>\s*'
    r'<picture>.*?<img [^>]*alt="[^"]+"[^>]*>\s*</picture>', re.S)


def names(html):
    """The links above a page: their names, and the one of this page."""
    line = TOPICS.search(html)
    links = re.findall(r'<a href="[^"]+"( aria-current=true)?>([^<]+)</a>', line[1]) if line else []
    return [name for _, name in links], [name for here, name in links if here]


def problems(html):
    """What is different in a page. An empty list is a page with the format."""
    found, header = [], HEADER.search(html)
    if not header:
        return ["the header is not: numbers, title, “You will learn”, and drawing, in this order"]
    if header["numbers"].count('aria-current="page"') != 1 or header["numbers"].count("<div class=here>") != 1:
        found.append("the numbers do not show the page and its level")
    if "<details" in header[0]:
        found.append("something in the header folds")
    if len(names(html)[1]) != 1:
        found.append("the links above do not show the topic of the page")
    if not re.search(r'· <a href="[./]+guides\.html#the-path">All topics</a></p>\s*</section><section class="index"', html):
        found.append("the last line has no link to all the topics")
    if html.count("<h1") != 1:
        found.append("the title is not there once")
    for practice in re.findall(r'<div class="lab[^"]*" id="(\w+)"', html):
        if f'href="#{practice}"' not in header["ways"]:
            found.append(f"“You will learn” has no link to the practice {practice}")
    if not re.search(r'</section><section class="index" id="lessons">(?:(?!<details).)*</section></main>', html, re.S):
        found.append("the list of lessons is not open and at the end")
    return found


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        subprocess.run([sys.executable, "-B", SITE / "build.py", cls.folder.name], check=True, capture_output=True)
        cls.home = (pathlib.Path(cls.folder.name) / "guides.html").read_text()  # the first page of the guides; the one of the course is index.html, see test_course.py
        pages = {str(p.relative_to(cls.folder.name)): p.read_text() for p in pathlib.Path(cls.folder.name).glob("*/*/*.html") if not p.relative_to(cls.folder.name).parts[0].startswith(("level-", "es"))}
        cls.moved = {name: pages.pop(name) for name in [*pages] if 'http-equiv="refresh"' in pages[name]}
        cls.panels = {name: html for name, html in pages.items() if "panels.css" in html}  # the new design, with its own format
        cls.pages = {name: html for name, html in pages.items() if name not in cls.panels}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_every_page_has_the_same_format(self):
        self.assertTrue(self.pages)
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertEqual(problems(html), [])

    def test_the_pages_of_the_new_design_have_the_same_format(self):
        self.assertTrue(self.panels)
        for name, html in self.panels.items():
            with self.subTest(page=name):
                self.assertRegex(html, r'<main id="content"><section id="top"><div class="title"><h1>[^<]+</h1>\s*<p>(?:(?!</?p>).)+</p></div>\s*(?:<p>(?:(?!</?p>).)+</p>\s*){0,2}<div class="lab app[^"]*"')   # the topic, the case, and the practice
                self.assertEqual(html.count("<h1"), 1)
                self.assertEqual(re.search(r'<nav class="steps".*?</nav>', html, re.S)[0].count("aria-current=page"), 1)
                self.assertNotIn("style.css", html)
                self.assertNotIn("<picture", html)
                self.assertNotIn("<!--", html)

    def test_every_page_has_the_same_links_above(self):
        for name, html in self.pages.items():
            self.assertEqual(names(html)[0], names(self.home)[0], name)

    def test_the_home_page_leads_to_every_lesson_once(self):
        self.assertNotIn("<!--", self.home)
        self.assertEqual(self.home.count("<h1"), 1)
        listed = re.findall(r'<li><strong><a href="([^"]+)">', self.home)
        lessons = {name for name, html in self.pages.items() if '<strong>Level ' in html[html.rindex("<hr />"):]} | set(self.panels)
        self.assertEqual(sorted(listed), sorted(lessons))

    def test_an_old_address_opens_the_page_that_has_its_topic(self):
        self.assertEqual(len(self.moved), 18)
        for name, html in self.moved.items():
            place = pathlib.Path(self.folder.name) / name
            new = re.search(r'content="0;url=([^"]+)"', html)[1]
            self.assertIn("panels.css", (place.parent / new).read_text(), name)
            self.assertIn(f'<a href="{new}">', html)

    def test_every_link_to_a_page_opens_one(self):
        folder = pathlib.Path(self.folder.name).resolve()
        for name, html in {"guides.html": self.home, **self.pages, **self.panels}.items():
            for href, anchor in re.findall(r'href="(?!\w+:)([^"#]*\.html)?(?:#([^"]+))?"', html):
                page = (folder / name).parent / href if href else folder / name
                self.assertTrue(page.exists(), f"{name}: {href}")
                if anchor:
                    self.assertIn(f'id="{anchor}"', page.read_text(), f"{name}: {href}#{anchor}")

    def test_the_code_boxes_show_the_real_files(self):
        found = 0
        for name, page in {**self.pages, **self.panels}.items():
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
        html = next(iter(self.pages.values()))
        for old, new in [("<main><nav", "<main><details><summary>Index</summary></details><nav"), ("<picture>", "<p>Text</p><picture>"),
                         ('<div class="start">', '<div class="other">'), ("</section></main>", "<details></details></section></main>"), ("<div class=here>", "<div>"),
                         (" aria-current=true", ""), ("All topics", "Index")]:
            self.assertNotEqual(problems(html.replace(old, new, 1)), [], new)


if __name__ == "__main__":
    unittest.main()
