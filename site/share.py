"""What WhatsApp, LinkedIn, Slack, and others read when someone shares a link: the title of the page, a text, and a picture in its language.
site/build.py calls finish() when every page is written. The pictures come from site/share/make.py."""
import pathlib
import re
import shutil
from html import escape, unescape

SITE = pathlib.Path(__file__).resolve().parent
ADDRESS = "https://ai-step-by-step.github.io/ai-for-engineers/"   # the public address, with a slash at the end: these tags need complete addresses
NAME = "AI for Engineers"
WIDTH, HEIGHT = 1200, 630
LANGUAGES = {"en": "", "es": "es/"}
LOCALES = {"en": "en_US", "es": "es_LA"}
DRAWING = {"en": "Small spheres form six pieces on a ring.", "es": "Esferas pequeñas forman seis piezas en un anillo."}


def picture(lang):
    return f"share-{lang}.jpg"


def plain(html):
    return " ".join(unescape(re.sub("<.*?>", "", html)).split())


def about(out, place):
    """The sentence of the first page that says what the course is."""
    return plain(re.search(r'<p class="what-is">(.*?)</p>', (out / place / "index.html").read_text(), flags=re.S)[1])


def tags(name, text, abouts):
    lang = re.search(r'<html lang="(\w+)"', text)[1]
    title = plain(re.search(r"<title>(.*?)</title>", text, flags=re.S)[1])
    own = re.search(r'<meta name="description" content="([^"]*)">', text)
    words = unescape(own[1]) if own else abouts[lang]
    image, alt = f"{ADDRESS}share/{picture(lang)}", f"{NAME}. {abouts[lang]} {DRAWING[lang]}"
    meta = lambda kind, all: "".join(f'<meta {kind}="{key}" content="{escape(str(value))}">' for key, value in all)
    return (meta("name", [] if own else [("description", words)])
            + meta("property", [("og:title", title), ("og:description", words), ("og:url", ADDRESS + re.sub(r"(^|/)index\.html$", r"\1", name)), ("og:type", "website"),
                                ("og:site_name", NAME), ("og:locale", LOCALES[lang]), ("og:image", image), ("og:image:type", "image/jpeg"),
                                ("og:image:width", WIDTH), ("og:image:height", HEIGHT), ("og:image:alt", alt)])
            + meta("name", [("twitter:card", "summary_large_image"), ("twitter:title", title), ("twitter:description", words), ("twitter:image", image), ("twitter:image:alt", alt)]))


def finish(out):
    (out / "share").mkdir()
    for file in (SITE / "share").glob("*.jpg"):
        shutil.copy(file, out / "share")
    abouts = {lang: about(out, place) for lang, place in LANGUAGES.items()}
    for page in out.rglob("*.html"):
        text = page.read_text()
        assert text.count("</head>") == 1, f"{page}: the tags to share need one </head>"
        page.write_text(text.replace("</head>", tags(page.relative_to(out).as_posix(), text, abouts) + "</head>"))
