"""Turns the guides into web pages. The text comes from the Markdown files, so there is nothing to copy by hand.

pip install -r site/requirements.txt
python3 site/build.py            ->   _site/
python3 site/build.py ../draft   ->   another folder

Notebooks, scripts, and the other files are not web pages: their links open the file in the repository.
FILES="vscode://file/<folder of the repository>/" makes a local copy whose links open the files in VS Code.
"""
import importlib.util
import json
import os
import pathlib
import re
import shutil
import sys

from markdown_it import MarkdownIt

SITE = pathlib.Path(__file__).resolve().parent
ROOT = SITE.parent
OUT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
FILES = os.environ.get("FILES", "https://github.com/ai-systems-atlas/ai-for-engineers/blob/main/")
# Each guide: its simulator, and its levels. A level has a name and its pages, in order. Its notebook has the same name: example/level-1-prototype.ipynb.
GUIDES = {"architectures/basic-rag": {
    "simulator": "basic-rag",
    "levels": {
        "Level 1: prototype": ["README.md", "preparing-documents.md", "embeddings-and-search.md", "answering-with-sources.md", "testing.md"],
        "Level 2: chat": ["storing-and-updating.md", "conversation.md", "hybrid-search.md", "improving.md"],
        "Level 3: company": ["permissions.md", "search-in-stages.md", "operating.md", "final-challenge.md"],
        "To choose and build": ["types-of-chunks.md", "types-of-embeddings.md", "choosing-models.md"],
    },
}, "concepts/transformers": {
    "simulator": "transformers",
    "levels": {"Level 1: understand": ["README.md"]},
}}
PAGES = {(ROOT / guide / name).resolve() for guide, g in GUIDES.items() for name in sum(g["levels"].values(), [])}

SHORT = {"types-of-chunks.md": "Chunks", "types-of-embeddings.md": "Embeddings", "choosing-models.md": "Models"}

ICONS = {
    "writers": '<path d="M14 6h26l10 10v38H14z"/><path d="M40 6v10h10M22 26h20M22 34h20M22 42h12"/>',
    "cut": '<path d="M6 32h30" stroke-dasharray="6 5"/><circle cx="54" cy="22" r="5"/><circle cx="54" cy="42" r="5"/><path d="M50 26L34 38M50 38L34 26"/>',
    "private": '<rect x="16" y="28" width="32" height="26" rx="3"/><path d="M22 28v-7a10 10 0 0 1 20 0v7M32 38v7"/>',
    "amount": '<rect x="8" y="10" width="36" height="24"/><path d="M14 40h36V18M20 46h36V24"/>',
}


def load(simulator):
    """The program that computes the data of the practices of a guide."""
    spec = importlib.util.spec_from_file_location(simulator, SITE / "simulators" / simulator / "labs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DATA = {g["simulator"]: load(g["simulator"]) for g in GUIDES.values()}


def slug(text):
    return re.sub(r"\s+", "-", re.sub(r"<.*?>|[^\w\s-]", "", text.lower()).strip())


def web(name):
    return re.sub(r"\.md\b", ".html", name.replace("README.md", "index.html"))


def link(match, folder):
    href = match[1]
    if re.match(r"https?:|#", href):
        return match[0]
    target = (folder / href.split("#")[0]).resolve()
    if not target.exists():
        return match[2]
    return match[0].replace(href, web(href) if target in PAGES else FILES + str(target.relative_to(ROOT)), 1)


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


def render(text, folder):
    html = MarkdownIt("commonmark", {"html": True}).enable("table").render(text)
    html = re.sub(r'<a href="([^"]+)">(.*?)</a>', lambda m: link(m, folder), html, flags=re.S)
    html = html.replace("<p><strong>Try it:", '<p class="try"><strong>Try it:')
    return re.sub(r"<table>.*?</table>", lambda m: table(m[0]), html, flags=re.S)


def about(text):
    """The header of a Markdown page, such as its line "learn"."""
    head = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
    return dict(re.findall(r'^(\w+): "?(.*?)"?$', head[1], flags=re.M)) if head else {}


def menu(guide, name):
    """Two menus with the same pages: the numbers, always visible, and the list with the titles, which also shows the progress."""
    numbers, titles, count, here = "", "", 0, name
    pages = [n for names in GUIDES[guide]["levels"].values() for n in names]
    if len(pages) == 1:  # nothing to choose, and no progress to show
        return ""
    lessons = [n for level, names in GUIDES[guide]["levels"].items() if level.startswith("Level") for n in names]
    for level, names in GUIDES[guide]["levels"].items():
        steps = items = ""
        for n in names:
            words = re.search(r"^# (.*)", (ROOT / guide / n).read_text(), flags=re.M)[1]
            number = lessons.index(n) + 1 if n in lessons else SHORT[n]
            current = ' aria-current="page"' if n == name else ""
            here = f"{f'Lesson {number} of {len(lessons)}' if n in lessons else 'To choose'}: {words}" if n == name else here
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
        numbers += f"<div><span>{level}</span>{steps}</div>"
        titles += f'<div><h2>{level} <small class="count"></small></h2><ol>{items}</ol></div>'
    return (f'<details class="index"><summary>{here}</summary><div class="titles">{titles}</div>'
            f'<p class="saved" hidden>Your progress is saved only in this browser. <button type="button" class="forget">Delete my progress</button></p></details>'
            f'<nav aria-label="Pages, by number">{numbers}</nav>')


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
    top = menu(guide, name)
    shared = [f"{up}copy.js", f"{up}progress.js"] if top else [f"{up}copy.js"]  # the progress lives in the menu
    (OUT / guide / web(name)).write_text(f'''<!DOCTYPE html>
<html lang="en" data-guide="{guide}" data-page="{web(name)}"><head><meta charset="utf-8"><title>{re.search(r"<h1>(.*?)</h1>", html)[1]}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}style.css"></head><body><main>{top}<section id="top">{html}</section></main>
{"".join(f'<script src="{script}"></script>' for script in [*shared, *scripts])}</body></html>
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
    html = html.replace("</h1>", "</h1>" + start(guide, name, text, html), 1)
    write(guide, name, html, ["../" * len(pathlib.Path(guide).parts) + "lab.js", *scripts] if scripts else [])


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    shutil.copy(SITE / "style.css", OUT)
    for script in ("copy.js", "progress.js", "lab.js"):
        shutil.copy(SITE / script, OUT)
    shutil.copytree(SITE / "fonts", OUT / "fonts")
    built = 0
    for guide, g in GUIDES.items():
        shutil.copytree(ROOT / guide / "assets", OUT / guide / "assets")
        for name in sum(g["levels"].values(), []):
            if (ROOT / guide / name).exists():
                page(guide, g["simulator"], name)
                built += 1
    print("Built", built, "pages in", OUT, "with links to files in", FILES)
