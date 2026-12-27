"""The installed app has every page, and only a change makes a new version. Run: python3 -m unittest discover site
What needs a browser is in course/check_app.py."""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import offline

SITE = pathlib.Path(__file__).resolve().parent


class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.folder.name) / "site"
        subprocess.run([sys.executable, "-B", SITE / "build.py", cls.out], check=True, capture_output=True)
        cls.files = json.loads(re.search(r"^const FILES = (.*);$", (cls.out / "sw.js").read_text(), flags=re.M)[1])

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_the_list_has_the_marks_of_the_finished_files(self):
        everything = offline.files(self.out)
        self.assertEqual(self.files, {n: everything[n] for n in self.files})
        left = {n for n in everything if n not in self.files}
        self.assertTrue(all(re.match(r"decisions/(how-to-search|assistant-search)/|architectures/rag/", n) for n in left), left)

    def test_every_page_has_its_manifest_and_its_script(self):
        for page in self.out.rglob("*.html"):
            text = page.read_text()
            for link in re.findall(r'<link rel="(?:manifest|apple-touch-icon)" href="([^"]+)"', text) + re.findall(r'<script src="([^"]*app\.js)"', text):
                self.assertTrue((page.parent / link).exists(), f"{page}: {link}")
            manifest = json.loads((page.parent / re.search(r'<link rel="manifest" href="([^"]+)"', text)[1]).read_text())
            self.assertIn(f'<html lang="{manifest["lang"]}"', text, page)
            self.assertEqual(text.count("app.js"), 1, page)

    def test_only_a_change_is_a_new_version(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = pathlib.Path(folder) / "site"
            shutil.copytree(self.out, copy)
            offline.write_worker(copy)
            before = (copy / "sw.js").read_text()
            offline.write_worker(copy)
            self.assertEqual((copy / "sw.js").read_text(), before)
            (copy / "home/home.js").write_text("// new")
            offline.write_worker(copy)
            self.assertNotEqual((copy / "sw.js").read_text(), before)


if __name__ == "__main__":
    unittest.main()
