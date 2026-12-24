"""Every web page has the same format, which CONTRIBUTING.md explains. Run: python3 -m unittest discover site"""
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

SITE = pathlib.Path(__file__).resolve().parent
HEADER = re.compile(
    r'<main><nav aria-label="Pages, by number">(?P<numbers>.*?)</nav>'
    r'<section id="top"><h1>[^<]*(?:<code>.*?</code>[^<]*)*</h1>'
    r'<div class="start"><p><b>You will learn:</b> [^<]+</p><p class="ways">(?P<ways>.*?)</p></div>\s*'
    r'<picture>.*?<img [^>]*alt="[^"]+"[^>]*>\s*</picture>', re.S)


def problems(html):
    """What is different in a page. An empty list is a page with the format."""
    found, header = [], HEADER.search(html)
    if not header:
        return ["the header is not: numbers, title, “You will learn”, and drawing, in this order"]
    if header["numbers"].count('aria-current="page"') != 1 or header["numbers"].count("<div class=here>") != 1:
        found.append("the numbers do not show the page and its level")
    if "<details" in header[0]:
        found.append("something in the header folds")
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
        cls.pages = {str(p.relative_to(cls.folder.name)): p.read_text() for p in pathlib.Path(cls.folder.name).rglob("*.html")}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_every_page_has_the_same_format(self):
        self.assertTrue(self.pages)
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertEqual(problems(html), [])

    def test_the_check_sees_a_page_that_is_different(self):
        html = next(iter(self.pages.values()))
        for old, new in [("<main><nav", "<main><details><summary>Index</summary></details><nav"), ("<picture>", "<p>Text</p><picture>"),
                         ('<div class="start">', '<div class="other">'), ("</section></main>", "<details></details></section></main>"), ("<div class=here>", "<div>")]:
            self.assertNotEqual(problems(html.replace(old, new, 1)), [], new)


if __name__ == "__main__":
    unittest.main()
