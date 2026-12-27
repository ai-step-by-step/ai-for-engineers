"""Turns the guides into web pages. The text comes from the Markdown files, so there is nothing to copy by hand.

pip install -r site/requirements.txt
python3 site/build.py            ->   _site/
python3 site/build.py ../draft   ->   another folder

The first page and its lessons are in course/, which is copied as it is. The guides have their own first page, guides.html.
Its version in Spanish, es/, comes from course/es/: see translate.py there.
To see it all: python3 site/serve.py

Notebooks, scripts, and the other files are not web pages: their links open the file in the repository.
FILES="vscode://file/<folder of the repository>/" makes a local copy whose links open the files in VS Code.
"""
import importlib.util
import json
import keyword
import os
import pathlib
import re
import shutil
import sys
from html import escape

from markdown_it import MarkdownIt

import offline
import repository
import share

SITE = pathlib.Path(__file__).resolve().parent
ROOT = SITE.parent
OUT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
FILES = os.environ.get("FILES", "https://github.com/ai-step-by-step/ai-for-engineers/blob/main/")
# Each guide: its short name for the menu, its simulator, the drawing of each level for the home page, and its levels. A level has a name and its pages, in order. Its notebook has the same name: example/level-1-prototype.ipynb.
GUIDES = {"concepts/learning": {
    "name": "Learning",
    "simulator": "learning",
    "art": ["learn"],
    "levels": {
        "Level 1: learn": ["README.md", "neural-networks.md", "did-it-learn.md"],
        "To build": [],
    },
}, "concepts/language": {
    "name": "Words",
    "simulator": "language",
    "art": ["words", "limits"],
    "levels": {
        "Level 1: words": ["README.md", "how-a-language-model-writes.md", "embeddings.md"],
        "Level 2: limits": ["why-it-invents.md", "context-and-memory.md"],
        "To build": [],
    },
}, "concepts/transformers": {
    "name": "Transformers",
    "simulator": "transformers",
    "art": ["understand", "create"],
    "levels": {
        "Level 1: understand": ["README.md", "from-text-to-assistant.md", "long-contexts.md", "types-of-transformers.md"],
        "Level 2: create": ["create-a-small-one.md", "use-adapt-or-train.md"],
        "To build": [],
    },
}, "architectures/rag": {
    "name": "RAG",
    "simulator": "rag",
    "design": "panels",      # the new design. The other guides have the first one
    "example": "architectures/rag/example/short-documents",
    "art": ["prototype", "chat", "company"],
    "levels": {
        "Level 1: prototype": ["README.md", "extraction.md", "chunks.md", "embeddings.md", "search.md", "answers.md", "testing.md"],
        "Level 2: chat": ["storage.md", "conversation.md", "real-use.md"],
        "Level 3: company": ["permissions.md", "re-ranking.md", "operation.md"],
        "To build": [],
    },
}, "architectures/tool-agent": {
    "name": "Agents",
    "simulator": "tool-agent",
    "art": ["agent", "work", "yours"],
    "levels": {
        "Level 1: one agent": ["README.md", "designing-tools.md", "prompt-injection.md", "evaluating-an-agent.md"],
        "Level 2: long work": ["workflow-or-agent.md", "state-and-resumption.md", "several-agents.md"],
        "Level 3: yours": ["create-your-own.md", "in-production.md"],
        "To build": [],
    },
}, "concepts/evaluation": {
    "name": "Evaluation",
    "simulator": "evaluation",
    "art": ["evaluate"],
    "levels": {
        "Level 1: evaluate": ["README.md", "a-model-as-a-judge.md", "observing-an-ai-system.md"],
        "To build": [],
    },
}}
# Pages that are being tested. They are built, and the home page and the links above do not name them. "topic" is the guide that they belong to.
DRAFTS = {}
# The addresses of the first guide of RAG, and of the two about search. Each one opens the page that has its topic now
MOVED = {f"architectures/basic-rag/{old}.html": f"architectures/rag/{new}.html" for old, new in {
    "index": "index", "preparing-documents": "chunks", "types-of-chunks": "chunks", "embeddings-and-search": "embeddings", "types-of-embeddings": "embeddings", "choosing-models": "embeddings",
    "answering-with-sources": "answers", "testing": "testing", "storing-and-updating": "storage", "conversation": "conversation", "hybrid-search": "search", "improving": "real-use",
    "permissions": "permissions", "search-in-stages": "re-ranking", "operating": "operation", "final-challenge": "operation"}.items()} | {f"decisions/{name}/index.html": "architectures/rag/search.html" for name in ("assistant-search", "how-to-search")}
ALL = {**GUIDES, **DRAFTS}
PAGES = {(ROOT / guide / name).resolve() for guide, g in ALL.items() for name in sum(g["levels"].values(), [])}

ICONS = {
    "writers": '<path d="M14 6h26l10 10v38H14z"/><path d="M40 6v10h10M22 26h20M22 34h20M22 42h12"/>',
    "cut": '<path d="M6 32h30" stroke-dasharray="6 5"/><circle cx="54" cy="22" r="5"/><circle cx="54" cy="42" r="5"/><path d="M50 26L34 38M50 38L34 26"/>',
    "private": '<rect x="16" y="28" width="32" height="26" rx="3"/><path d="M22 28v-7a10 10 0 0 1 20 0v7M32 38v7"/>',
    "amount": '<rect x="8" y="10" width="36" height="24"/><path d="M14 40h36V18M20 46h36V24"/>',
}


# The drawings of the home page: the robot of the cover, and one for each level.
ART = {
    "robot": ('<path d="M62 176v26M98 176v26" class="t"/><path d="M44 218q0 -18 18 -18t18 18zM80 218q0 -18 18 -18t18 18z" class="s"/><path d="M36 120Q8 126 6 150M124 120Q152 112 160 84" class="n t"/><circle cx="6" cy="158" r="9" class="h"/>'
              '<path d="M40 102h80l8 76h-96z" class="b"/><rect x="58" y="118" width="44" height="28" rx="3" class="s"/><path d="M63 133h8l5 -9l7 17l5 -8h9" class="n"/><rect x="-2" y="36" width="12" height="30" rx="4" class="b"/><rect x="150" y="36" width="12" height="30" rx="4" class="b"/>'
              '<rect x="10" y="4" width="140" height="94" rx="38" class="h"/><path d="M80 4v-14"/><circle cx="80" cy="-15" r="5" class="h"/><circle cx="54" cy="44" r="18" class="s"/><circle cx="106" cy="44" r="18" class="s"/><circle cx="58" cy="46" r="7" class="p"/><circle cx="102" cy="46" r="7" class="p"/><path d="M62 74q18 14 36 0" class="n t"/>'
              '<path d="M158 92l12 -62l12 2l-12 62l-8 10z" class="h"/><circle cx="163" cy="78" r="9" class="h"/>'),
    "prototype": '<path d="M38 8h48l16 16v78h-64z" class="s"/><path d="M86 8v16h16M50 38h38M50 50h38M50 76h38M50 88h24" class="n"/><path d="M26 63h88" class="n c"/><circle cx="112" cy="72" r="20" class="n t"/><path d="M126 87l16 16" class="t"/>',
    "chat": '<path d="M12 12h88v40h-60l-14 14v-14h-14z" class="s"/><path d="M26 26h58M26 38h36" class="n"/><path d="M60 62h88v34h-14v12l-14 -12h-60z" class="h"/><path d="M74 74h58M74 85h40" class="n"/>',
    "company": '<path d="M20 102V26h52v76zM72 102V46h40v56z" class="s"/><path d="M32 40h10M50 40h10M32 56h10M50 56h10M32 72h10M50 72h10M84 60h16M84 74h10" class="n t"/><path d="M10 102h110" /><rect x="100" y="70" width="42" height="34" rx="4" class="h"/><path d="M109 70v-9a12 12 0 0 1 24 0v9M121 82v10" class="n t"/>',
    "understand": '<path d="M24 70Q50 6 78 62M24 70Q80 -26 134 62" class="n"/><path d="M24 70Q80 -26 134 62" class="n t"/><rect x="6" y="72" width="40" height="28" class="h"/><rect x="60" y="72" width="40" height="28" class="s"/><rect x="114" y="72" width="40" height="28" class="b"/><path d="M16 86h20M70 86h20M124 86h20" class="n"/>',
    "learn": '<path d="M20 8v92h122" class="n t"/><path d="M26 88L138 20" class="n t"/><circle cx="38" cy="70" r="6" class="b"/><circle cx="54" cy="80" r="6" class="b"/><circle cx="68" cy="52" r="6" class="b"/><circle cx="86" cy="60" r="6" class="b"/><circle cx="100" cy="32" r="6" class="b"/><circle cx="122" cy="38" r="6" class="b"/>',
    "words": '<rect x="8" y="34" width="34" height="34" class="s"/><rect x="48" y="34" width="54" height="34" class="h"/><rect x="108" y="34" width="26" height="34" class="b"/><path d="M16 51h18M56 51h38M116 51h10" class="n"/><path d="M25 76v14M75 76v14M121 76v14" class="n"/><path d="M14 98h22M62 98h26M112 98h18" class="n t"/>',
    "limits": '<path d="M12 14h72v36h-44l-12 12v-12h-16z" class="s"/><path d="M24 26h48M24 38h30" class="n"/><rect x="70" y="58" width="78" height="44" rx="4" class="h"/><path d="M82 72h30M82 86h44" class="n"/><path d="M128 66l10 10m0 -10l-10 10" class="n t"/>',
    "agent": '<circle cx="80" cy="56" r="40" class="n t" stroke-dasharray="188 63"/><path d="M120 44v14h-14" class="n t"/><rect x="58" y="36" width="44" height="34" rx="12" class="h"/><circle cx="72" cy="52" r="5" class="s"/><circle cx="88" cy="52" r="5" class="s"/><rect x="4" y="44" width="28" height="24" class="s"/><rect x="128" y="44" width="28" height="24" class="b"/>',
    "work": '<path d="M36 56h22M102 56h22" class="n t"/><rect x="4" y="38" width="34" height="36" class="b"/><rect x="60" y="38" width="42" height="36" class="h"/><rect x="124" y="38" width="34" height="36" class="s"/><path d="M12 56l6 7l12 -14M70 56l8 8l14 -16" class="n t"/><path d="M81 74v24h60v-24" class="n" stroke-dasharray="5 5"/>',
    "yours": '<rect x="24" y="6" width="80" height="98" rx="4" class="s"/><path d="M36 26l5 5l9 -11M36 48l5 5l9 -11M36 70l5 5l9 -11M60 28h32M60 50h32M60 72h32" class="n"/><path d="M112 98l6 -26l26 -44l14 8l-26 44z" class="h"/>',
    "evaluate": '<path d="M20 8v92h122" class="n t"/><rect x="32" y="40" width="16" height="60" class="b"/><rect x="56" y="26" width="16" height="74" class="b"/><rect x="80" y="34" width="16" height="66" class="b"/><rect x="104" y="16" width="16" height="84" class="h"/><path d="M26 30h108" class="n" stroke-dasharray="6 5"/>',
    "create": '<path d="M30 28L80 16L130 28M30 28L80 55L130 28M30 28L80 94L130 28M30 82L80 16L130 82M30 82L80 55L130 82M30 82L80 94L130 82" class="n"/><circle cx="30" cy="28" r="12" class="s"/><circle cx="30" cy="82" r="12" class="s"/><circle cx="80" cy="16" r="12" class="h"/><circle cx="80" cy="55" r="12" class="h"/><circle cx="80" cy="94" r="12" class="h"/><circle cx="130" cy="28" r="12" class="b"/><circle cx="130" cy="82" r="12" class="b"/>',
}


def load(simulator):
    """The program that computes the data of the practices of a guide."""
    spec = importlib.util.spec_from_file_location(simulator, SITE / "simulators" / simulator / "labs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DATA = {g["simulator"]: load(g["simulator"]) for g in ALL.values()}


def slug(text):
    return re.sub(r"\s+", "-", re.sub(r"<.*?>|[^\w\s-]", "", text.lower()).strip())


def web(name):
    return re.sub(r"\.md\b", ".html", name.replace("README.md", "index.html"))


def web_from_home(target):
    return web(str(target.relative_to(ROOT)))


def link(match, folder, address=None):
    href = match[1]
    if re.match(r"https?:|#", href):
        return match[0]
    target = (folder / href.split("#")[0]).resolve()
    if not target.exists():
        return match[2]
    return match[0].replace(href, (address(target) if address else web(href)) if target in PAGES else FILES + str(target.relative_to(ROOT)), 1)


def table(html):
    """On a phone, a table with three columns or more shows each row as a card, except a table of numbers."""
    names = [re.sub("<.*?>", "", name) for name in re.findall(r"<th.*?>(.*?)</th>", html)]
    if len(names) < 3 or "text-align:right" in html and len(names) < 5:
        return f'<div class="table" tabindex="0">{html}</div>'
    count = iter(range(html.count("<td")))
    return '<div class="table cards">' + re.sub(r"<td", lambda _: f'<td data-name="{names[next(count) % len(names)]}"', html) + "</div>"


def sections(html):
    html = re.sub(r"<h2>(Architecture decision.*?)</h2>", lambda m: f'</section><section class="decision" id="{slug(m[1])}"><h2>{m[1]}</h2>', html)
    return re.sub(r"<h2>(.*?)</h2>", lambda m: m[0] if html[:m.start()].endswith('">') else f'</section><section id="{slug(m[1])}"><h2>{m[1]}</h2>', html)


def render(text, folder, address=None):
    html = MarkdownIt("commonmark", {"html": True}).enable("table").render(text)
    html = re.sub(r'<a href="([^"]+)">(.*?)</a>', lambda m: link(m, folder, address), html, flags=re.S)
    html = html.replace("<p><strong>Try it:", '<p class="try"><strong>Try it:')
    return re.sub(r"<table>.*?</table>", lambda m: table(m[0]), html, flags=re.S)


def about(text):
    """The header of a Markdown page, such as its line "learn"."""
    head = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
    return dict(re.findall(r'^(\w+): "?(.*?)"?$', head[1], flags=re.M)) if head else {}


def topics(here=""):
    """The line above every page: the home page, and each guide. here is the folder of the page.
    Each link names index.html, because without a server a link to a folder does not open its page."""
    up = "../" * len(pathlib.Path(here).parts)
    links = [("", "AI for Engineers")] + [(guide, g["name"]) for guide, g in GUIDES.items()]
    return '<p class="topics" role="navigation" aria-label="Topics">' + "".join(
        f'<a href="{up}{guide + "/" if guide else ""}index.html"{" aria-current=true" if guide == ALL.get(here, {}).get("topic", here) else ""}>{name}</a>' for guide, name in links) + "</p>"


def home():
    """The first page of the guides: the text of home.md, with the cover, the map of the levels, and the list of the pages."""
    stations = pages = ""
    for guide, g in GUIDES.items():
        path = (ROOT / guide / "README.md").read_text()
        row, lists, number = "", "", 0
        for (level, names), art in zip(g["levels"].items(), g["art"]):
            first, items = number + 1, ""
            for n in names:
                text, number = (ROOT / guide / n).read_text(), number + 1
                words = re.search(r"^# (.*)", text, flags=re.M)[1]
                line = re.search(rf"^{number}\. \*\*\[.*?\]\({re.escape(n)}\)\.?\*\* ?(.*)$", path, flags=re.M)      # what the path of the guide says about the page
                items += f'<li><strong><a href="{guide}/{web(n)}">{words}</a></strong><br>{line[1] if line and line[1] and line[1].lower() not in words.lower() else about(text)["learn"]}</li>'
            row += (f'<a href="{guide}/{web(names[0])}"><svg viewBox="0 0 160 110" aria-hidden="true">{ART[art]}</svg>'
                    f'<b>{level}</b><small>{f"Page {first}" if number == first else f"Pages {first}{' and ' if number == first + 1 else ' to '}{number}"}</small></a>')
            lists += f'<div><h4>{level}</h4><ol start="{first}">{items}</ol></div>'
        stations += f'<div class="stations"><h3>{g["name"]}</h3>{row}</div>'
        pages += f'<h3>{g["name"]}</h3><div class="lists-home">{lists}</div>'
    html = sections(render((SITE / "home.md").read_text(), SITE, web_from_home))
    cover = f'<div class="cover"><h1>AI for Engineers</h1><svg viewBox="-20 -30 210 255" aria-hidden="true">{ART["robot"]}</svg></div>'
    for mark, part in (("cover", cover), ("map", f'<div class="map">{stations}</div>'), ("pages", pages)):
        html = html.replace(f"<!-- {mark} -->", part)
    (OUT / "guides.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>AI for Engineers: the guides</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="style.css"></head><body class="home">{topics()}<main><section id="top">{html}</section></main></body></html>
''')


def menu(guide, name):
    """The same for every page: the numbers, at the top, and the list with the titles and the progress, at the end."""
    numbers, titles = "", ""
    lessons = [n for level, names in ALL[guide]["levels"].items() if level.startswith("Level") for n in names]
    for level, names in ALL[guide]["levels"].items():
        steps = items = ""
        for n in names:
            words = re.search(r"^# (.*)", (ROOT / guide / n).read_text(), flags=re.M)[1]
            number = lessons.index(n) + 1
            current = ' aria-current="page"' if n == name else ""
            steps += f'<a href="{web(n)}" data-page="{web(n)}" title="{words}" aria-label="{words}"{current}>{number}</a>'
            items += f'<li><a href="{web(n)}" data-page="{web(n)}"{current}>{words}</a></li>'
        book = f"example/{slug(level)}.ipynb"
        if level.startswith("Level") and not (ROOT / guide / book).exists():
            pass
        elif level.startswith("Level"):
            steps += f'<a href="{FILES}{guide}/{book}" class="book" title="{book}">Notebook</a>'
            items += f'<li><a href="{FILES}{guide}/{book}">Notebook of this level</a></li>'
        else:
            steps += f'<a href="{FILES}{guide}/AGENTS.md" class="book" title="Instructions for your agent">AGENTS.md</a>'
        numbers += f'<div{" class=here" if name in names else ""}><span>{level}</span>{steps}</div>'
        titles += items and f'<div><h3>{level} <small class="count"></small></h3><ol>{items}</ol></div>'
    return (f'<nav aria-label="Pages, by number">{numbers}</nav>',
            f'<section class="index" id="lessons"><h2>All the lessons</h2><div class="titles">{titles}</div>'
            f'<p class="saved" hidden>Your progress is saved only in this browser. <button type="button" class="forget">Delete my progress</button></p></section>')


def start(guide, name, text, html):
    """The box under the title: what you will learn, and links to read, to try each practice, and to open the notebook."""
    links = [f'<a href="#{re.search(r"""<section[^>]* id="([^"]+)""", html)[1]}">Read</a>'] if "<section" in html else []
    for id, words in re.findall(r'<(?:div class="lab[^"]*"|section) id="(\w+)"[^>]*><h3[^>]*>(.*?)</h3>', html):
        links.append(f'<a href="#{id}" class="practice">Try: {words}</a>')
    book = re.search(r"in sections? ([\d, and]+) of \[(level-[\w-]+)\.ipynb\]", text)
    if book:
        links.append(f'<a href="{FILES}{guide}/example/{book[2]}.ipynb">Notebook, section {book[1].strip()}</a>')
    return f'<div class="start"><p><b>You will learn:</b> {about(text)["learn"]}</p><p class="ways">{"".join(links)}</p></div>'


def write(guide, name, html, scripts=()):
    up = "../" * len(pathlib.Path(guide).parts)
    top, end = menu(guide, name)
    html = re.sub(r"(<hr />\n<p>(?:(?!</p>).)*)</p>\s*$", rf'\1 · <a href="{up}guides.html#the-path">All topics</a></p>', html, flags=re.S)
    (OUT / guide / web(name)).write_text(f'''<!DOCTYPE html>
<html lang="en" data-guide="{guide}" data-page="{web(name)}"><head><meta charset="utf-8"><title>{re.search(r"<h1>(.*?)</h1>", html)[1]}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}style.css"></head><body>{topics(guide)}<main>{top}<section id="top">{html}</section>{end}</main>
{"".join(f'<script src="{script}"></script>' for script in [f"{up}copy.js", *([f"{up}code.js"] if '<details class="code"' in html else []), f"{up}progress.js", *scripts])}</body></html>
''')


def build_yourself(guide, notes):
    """The end of a practice: where the same thing is in the code. It stops if a function or a section does not exist, so a link cannot get old."""
    note = dict(re.findall(r"^(\w+): (.*)$", notes, flags=re.M))
    example = ROOT / guide / "example"
    (file, function), (book, number) = note["code"].split(), note["notebook"].split()
    assert f"def {function}(" in (example / file).read_text(), note["code"]
    cells = json.loads((example / f"{book}.ipynb").read_text())["cells"]
    title = re.search(rf"^## ({number}\. .*)$", "\n".join("".join(c["source"]) for c in cells), flags=re.M)[1]
    code = lambda words: re.sub(r"`(.*?)`", r"<code>\1</code>", words)
    return (f'<details class="build"><summary>Build this yourself, or ask your agent</summary><dl>'
            f'<div><dt>Code</dt><dd><a href="{FILES}{guide}/example/{file}"><code>{function}()</code> in {file}</a></dd></div>'
            f'<div><dt>Notebook</dt><dd><a href="{FILES}{guide}/example/{book}.ipynb">{book}.ipynb</a>, section “{title}”</dd></div>'
            f'<div><dt>Change</dt><dd>{code(note["change"])}</dd></div><div><dt>Look at</dt><dd>{code(note["see"])}</dd></div></dl></details>')


def practice(guide, source, name):
    """The box of a practice, and its script: the data that Python computed, and the code that shows it."""
    box = (source / "labs" / f"{name}.html").read_text()
    box = re.sub(r"\{\{(\w+)\}\}", lambda m: f'<svg viewBox="0 0 64 64" aria-hidden="true">{ICONS[m[1]]}</svg>', box)
    box = re.sub(r"<!-- build\n(.*?)-->", lambda m: build_yourself(guide, m[1]), box, flags=re.S)
    id = re.search(r'id="(\w+)"', box)[1]
    data = json.dumps(DATA[source.name].data(name), ensure_ascii=False, separators=(",", ":"))
    return box, f"// Written by build.py\nDATA.{id} = {data};\n\n" + (source / "labs" / f"{name}.js").read_text()


COLORS = re.compile(r'''(?P<string>[fr]?"""[\s\S]*?"""|[fr]?"(?:\\.|[^"\\\n])*"|[fr]?'(?:\\.|[^'\\\n])*')|(?P<comment>#[^\n]*)|(?P<keyword>@\w+|\b(?:%s)\b)''' % "|".join(keyword.kwlist))


def colored(code):
    """Python code as HTML, one element for each line, so the numbers of the lines are not copied."""
    def color(match):
        return "\n".join(f'<span class="{match.lastgroup}">{escape(line, quote=False)}</span>' for line in match[0].split("\n"))
    parts, end = [], 0
    for match in COLORS.finditer(code):
        parts += [escape(code[end:match.start()], quote=False), color(match)]
        end = match.end()
    html = "".join(parts) + escape(code[end:], quote=False)
    return "\n".join(f"<i>{line}</i>" for line in html.rstrip("\n").split("\n"))


def code_box(guide, name, notes):
    """The closed box "See the code": the real files of the example, what they printed, and what to notice."""
    folder = f"{guide}/example"
    if not (ROOT / folder / name).exists():  # a page can show the example of another folder
        folder = ALL[guide]["example"]
    example = ROOT / folder
    box = json.loads((example / name).read_text())
    id = name.removesuffix(".json").replace("_", "-")
    tabs = panels = ""
    for number, tab in enumerate(box["tabs"]):
        tabs += f'<button type="button" role="tab" id="{id}-tab-{number}" aria-controls="{id}-{number}" aria-selected="{"false" if number else "true"}">{tab["name"]}</button>'
        panels += (f'<div role="tabpanel" id="{id}-{number}" aria-labelledby="{id}-tab-{number}"><p class="file"><a href="{FILES}{folder}/{tab["file"]}">{tab["file"]}</a></p>'
                   f'<pre class="editor" tabindex="0" aria-label="{tab["file"]}"><code>{colored((example / tab["file"]).read_text())}</code></pre>'
                   f'<p class="file">What it printed</p><pre class="printed" tabindex="0"><b>$ {escape(tab["command"], quote=False)}</b>\n{escape(tab["output"], quote=False)}</pre></div>')
    return (f'<details class="code" id="{id}"><summary><b>&lt;/&gt; See the code:</b> {box["title"]}</summary>'
            f'<div role="tablist" aria-label="Versions of the code">{tabs}</div>{panels}'
            f'{f"""<p class="note">Recorded with {box["model"]}. Another model can write another answer.</p>""" if "model" in box else ""}'
            f'<div class="notice"><h3>What to notice</h3>{notes}</div></details>')


def write_panels(guide, name, html, scripts):
    """A page of the design "panels": the links above, the decisions of the topic, and the text. Its practices are panels."""
    up = "../" * len(pathlib.Path(guide).parts)
    links = "".join(f'<a href="{up}{g}/index.html"{" aria-current=true" if g == ALL[guide].get("topic", guide) else ""}>{x["name"]}</a>' for g, x in GUIDES.items())
    folder, steps, order = ROOT / guide, "", [("The map", "index.html", "")]
    for level in DATA[ALL[guide]["simulator"]].data("map"):
        items = ""
        for d in level["decisions"]:
            file, _, anchor = d["href"].partition("#")
            order.append((d["name"], web(file) + (f"#{anchor}" if anchor else ""), d["question"]))
            items += f'<a href="{order[-1][1]}"{" aria-current=page" if file == name else ""}>{d["name"]}</a>'
        steps += f'<span role="group" aria-label="{level["name"]}"><b>{level["name"]}</b>{items}</span>'
    here = next((i for i, (_, href, _) in enumerate(order) if href == web(name)), 0)
    after = f'<a class="next" href="{order[here + 1][1]}"><span>Next decision: {order[here + 1][0]}</span><b>{order[here + 1][2]}</b></a>' if here + 1 < len(order) else ""
    (OUT / guide / web(name)).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{re.sub("<.*?>", "", re.search(r"<h1>(.*?)</h1>", html)[1])}</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{escape(about((folder / name).read_text())["learn"])}">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}panels.css"><script src="{up}theme.js"></script></head><body><a class="skip" href="#content">Go to the content</a>
<header class="top"><nav aria-label="Topics"><a class="brand" href="{up}index.html">AI for Engineers</a>{links}</nav><button type="button" id="theme" hidden></button></header>
<nav class="steps" aria-label="Decisions of {ALL[guide]["name"]}" tabindex="0"><a href="index.html"{" aria-current=page" if name == "README.md" else ""}>The map</a>{steps}</nav>
<main id="content">{html}{after}</main>
{"".join(f'<script src="{script}"></script>' for script in [f"{up}copy.js", f"{up}code.js", f"{up}panels.js", *scripts])}</body></html>
''')


def page(guide, simulator, name):
    folder, source = ROOT / guide, SITE / "simulators" / simulator
    text = (folder / name).read_text()
    html = sections(render(re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S), folder))
    scripts = []

    def insert(match):
        box, script = practice(guide, source, match[1])
        (OUT / guide / f"{match[1]}.js").write_text(script)
        scripts.append(f"{match[1]}.js")
        return box

    html = re.sub(r"<!-- web: (\w+) -->", insert, html)
    html = re.sub(r"<!-- code: (\S+) -->(.*?)<!-- end of code -->", lambda m: code_box(guide, m[1], m[2]), html, flags=re.S)
    if ALL[guide].get("design") == "panels":
        html = re.sub(r"<!-- map -->.*?<!-- end of map -->", lambda _: insert(["", "map"]), html, flags=re.S)
        html = re.sub(r"<h1>.*?</p>", lambda m: f'<div class="title">{m[0]}</div>', html, count=1, flags=re.S)
        return write_panels(guide, name, f'<section id="top">{html}</section>', scripts)
    html = html.replace("</h1>", "</h1>" + start(guide, name, text, html), 1)
    write(guide, name, html, ["../" * len(pathlib.Path(guide).parts) + "lab.js", *scripts] if scripts else [])


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    for script in ("style.css", "copy.js", "code.js", "progress.js", "lab.js", "panels.css", "panels.js", "theme.js"):
        shutil.copy(SITE / script, OUT)
    shutil.copytree(SITE / "fonts", OUT / "fonts")
    shutil.copytree(ROOT / "course", OUT, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.py", "*.md", "body.html", "sources.json", "__pycache__", ".DS_Store", "es"))
    sys.path.insert(0, str(ROOT / "course/es"))
    import translate
    spanish, old = translate.build(OUT)
    home()
    built = 1
    for guide, g in ALL.items():
        if (ROOT / guide / "assets").exists():
            shutil.copytree(ROOT / guide / "assets", OUT / guide / "assets")
        (OUT / guide).mkdir(parents=True, exist_ok=True)
        for name in sum(g["levels"].values(), []):
            if (ROOT / guide / name).exists():
                page(guide, g["simulator"], name)
                built += 1
    for was, new in MOVED.items():
        (OUT / was).parent.mkdir(parents=True, exist_ok=True)
        up = "../" * (len(pathlib.Path(was).parts) - 1) + new
        (OUT / was).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>This page moved</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={up}">
<link rel="icon" href="data:,"></head><body><main><h1>This page moved</h1><p><a href="{up}">Open the new page</a></p></main></body></html>
''')
    repository.finish(OUT)
    share.finish(OUT)
    offline.finish(OUT, [*DRAFTS, "architectures/basic-rag", "decisions/assistant-search", "decisions/how-to-search"])      # after every other file, because it lists them
    for line in old:
        print("This Spanish is not used any more, because its English changed:", line)
    print("Built the course, with", len(spanish), "pages in Spanish, and", built, "pages of the guides in", OUT, "with links to files in", FILES)
