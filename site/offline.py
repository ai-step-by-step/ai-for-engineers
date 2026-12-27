"""What makes the site an app that can be installed: its name and picture for each language, and the list of the files that it saves.
site/build.py calls finish() at the end, when every page is written. The pictures come from site/icons/make.py."""
import hashlib
import json
import pathlib
import re
import shutil
from html import unescape

SITE = pathlib.Path(__file__).resolve().parent
APP, NAME = "ai-for-engineers", "AI for Engineers"
PAPER = "#050507"   # the color of the picture, for the moment when the app opens
MANIFEST = "app.webmanifest"
LANGUAGES = {"en": "", "es": "es/"}


def manifest(lang, place, about):
    up = "../" * place.count("/") or "./"
    icon = lambda size, purpose: {"src": f"{up}icons/icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png", "purpose": purpose}
    # The same id in every language: it is one app. The address of an id always starts at the main folder of the server.
    return json.dumps({"id": f"/{APP}/", "name": NAME, "short_name": "AI Engineers", "description": about, "lang": lang, "start_url": "./", "scope": up, "display": "standalone",
                       "background_color": PAPER, "theme_color": PAPER, "icons": [icon(192, "any"), icon(512, "any"), icon(512, "maskable")]}, ensure_ascii=False, indent=2)


def files(out, skip=()):
    """Every file that the app saves, with a mark of its content. The same files give the same list, so a build without changes is not a new version."""
    names = sorted(str(f.relative_to(out)) for f in out.rglob("*") if f.is_file() and f.name not in ("sw.js", ".DS_Store") and f.parent != out / "share")   # share/ has the pictures of the links, that the app never shows
    return {n: hashlib.sha256((out / n).read_bytes()).hexdigest()[:16] for n in names if not n.startswith(tuple(f"{s}/" for s in skip))}


def write_worker(out, skip=()):
    listed = json.dumps(files(out, skip), ensure_ascii=False, separators=(",", ":"))
    (out / "sw.js").write_text(f"const APP = {json.dumps(APP)};\nconst FILES = {listed};\n" + (SITE / "sw.js").read_text())


def finish(out, skip=()):
    """skip: the folders that no page links to, such as the drafts. They open with a connection, and the app does not save them."""
    shutil.copy(SITE / "app.js", out)
    shutil.copytree(SITE / "icons", out / "icons", ignore=shutil.ignore_patterns("*.py", "__pycache__"))
    for lang, place in LANGUAGES.items():
        if (out / place / "index.html").exists():
            about = re.search(r'<p class="what-is">(.*?)</p>', (out / place / "index.html").read_text())[1]
            (out / place / MANIFEST).write_text(manifest(lang, place, unescape(re.sub("<.*?>", "", about))))
    for page in out.rglob("*.html"):
        name, text = page.relative_to(out), page.read_text()
        up = "../" * (len(name.parts) - 1)
        place = LANGUAGES[re.search(r'<html lang="(\w+)"', text)[1]]
        head = (f'<link rel="manifest" href="{up}{place}{MANIFEST}"><link rel="apple-touch-icon" href="{up}icons/icon-180.png">'
                f'<meta name="apple-mobile-web-app-title" content="{NAME}"></head>')
        assert text.count("</head>") == 1 and text.count("</body>") == 1, f"{name}: the tags of the app need one </head> and one </body>"
        page.write_text(text.replace("</head>", head).replace("</body>", f'<script src="{up}app.js"></script></body>'))
    write_worker(out, skip)
