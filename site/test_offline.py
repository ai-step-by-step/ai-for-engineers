"""The installed app has every page, only a change makes a new version, and a shared link has a picture. Run: python3 -m unittest discover site
What needs a browser is in course/check_app.py."""
import json
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

import offline
import repository
import share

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
        self.assertFalse([n for n in self.files if n.startswith("share/")])
        self.assertTrue(all(re.match(r"decisions/(how-to-search|assistant-search)/|architectures/rag/", n) for n in left), left)

    def test_every_page_has_its_manifest_and_its_script(self):
        for page in self.out.rglob("*.html"):
            text = page.read_text()
            for link in re.findall(r'<link rel="(?:manifest|apple-touch-icon)" href="([^"]+)"', text) + re.findall(r'<script src="([^"]*app\.js)"', text):
                self.assertTrue((page.parent / link).exists(), f"{page}: {link}")
            manifest = json.loads((page.parent / re.search(r'<link rel="manifest" href="([^"]+)"', text)[1]).read_text())
            self.assertIn(f'<html lang="{manifest["lang"]}"', text, page)
            self.assertEqual(text.count("app.js"), 1, page)

    def test_every_page_links_to_its_repository_and_to_the_organization(self):
        for page in self.out.rglob("*.html"):
            text = page.read_text()
            lang = re.search(r'<html lang="(\w+)"', text)[1]
            self.assertEqual(text.count(repository.footer(lang)), 1, page)
            self.assertTrue((page.parent / re.search(r'<link rel="stylesheet" href="([^"]*repository\.css)"', text)[1]).exists(), page)
            first = page in [self.out / place / "index.html" for place in repository.LANGUAGES.values()]
            header = re.search(r'<header class="top">.*?</header>', text, flags=re.S)
            for link in (repository.REPOSITORY, repository.ORGANIZATION):
                self.assertEqual(bool(header) and f'href="{link}"' in header[0], first, page)

    def test_every_page_has_a_picture_to_share_in_its_language(self):
        for page in self.out.rglob("*.html"):
            text = page.read_text()
            lang = re.search(r'<html lang="(\w+)"', text)[1]
            found = lambda name: re.findall(rf'<meta (?:property|name)="{name}" content="([^"]*)">', text)
            for name in ("description", "og:title", "og:description", "og:url", "og:image", "og:image:alt", "twitter:card", "twitter:image"):
                self.assertEqual(len(found(name)), 1, f"{page}: {name}")
                self.assertTrue(found(name)[0].strip(), f"{page}: {name}")
            self.assertEqual(found("og:image"), [f"{share.ADDRESS}share/{share.picture(lang)}"], page)
            self.assertEqual(found("twitter:image"), found("og:image"), page)
            address = found("og:url")[0].removeprefix(share.ADDRESS)
            self.assertEqual(self.out / address / "index.html" if not address or address.endswith("/") else self.out / address, page)

    def test_the_pictures_to_share_have_the_right_size(self):
        for lang in share.LANGUAGES:
            data = (self.out / "share" / share.picture(lang)).read_bytes()
            self.assertLessEqual(len(data), 300_000, "too heavy for WhatsApp")
            self.assertEqual(data[:2], b"\xff\xd8")
            at = 2
            while data[at + 1] not in (0xC0, 0xC2):   # the part of a JPEG that has its size
                at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
            self.assertEqual(struct.unpack(">HH", data[at + 5:at + 9]), (share.HEIGHT, share.WIDTH))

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
