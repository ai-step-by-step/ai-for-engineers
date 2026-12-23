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


def write(guide, name, html, scripts=()):
    """Puts the menu of the levels around a page. A page that does not exist yet is not in the menu."""
    menu, count = "", 0
    for level, names in GUIDES[guide]["levels"].items():
        steps = ""
        for n in names:
            count += 1
            if (ROOT / guide / n).exists():
                words = re.search(r"^# (.*)", (ROOT / guide / n).read_text(), flags=re.M)[1]
                steps += f'<a href="{web(n)}" title="{words}" aria-label="{words}"' + (' aria-current="page"' if n == name else "") + f'>{count if level.startswith("Level") else SHORT[n]}</a>'
        book = f"example/{slug(level)}.ipynb"
        if level.startswith("Level") and (ROOT / guide / book).exists():
            steps += f'<a href="{FILES}{guide}/{book}" class="book" title="{book}">Notebook</a>'
        elif (ROOT / guide / "AGENTS.md").exists():
            steps += f'<a href="{FILES}{guide}/AGENTS.md" class="book" title="Instructions for your agent">AGENTS.md</a>'
        menu += f"<div><span>{level}</span>{steps}</div>"
    up = "../" * len(pathlib.Path(guide).parts)
    (OUT / guide / web(name)).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{re.search(r"<h1>(.*?)</h1>", html)[1]}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}style.css"></head><body><main><nav aria-label="Pages of this guide">{menu}</nav><section id="top">{html}</section></main>
{"".join(f'<script src="{script}"></script>' for script in [f"{up}copy.js", *scripts])}</body></html>
''')


def practice(source, name):
    """The box of a practice, and its script: the data that Python computed, and the code that shows it."""
    box = (source / "labs" / f"{name}.html").read_text()
    box = re.sub(r"\{\{(\w+)\}\}", lambda m: f'<svg viewBox="0 0 64 64" aria-hidden="true">{ICONS[m[1]]}</svg>', box)
    id = re.search(r'id="(\w+)"', box)[1]
    data = json.dumps(DATA[source.name].data(name), ensure_ascii=False, separators=(",", ":"))
    return box, f"// Written by build.py\nDATA.{id} = {data};\n\n" + (source / "labs" / f"{name}.js").read_text()


def page(guide, simulator, name):
    folder, source = ROOT / guide, SITE / "simulators" / simulator
    text = re.sub(r"\A---\n.*?\n---\n", "", (folder / name).read_text(), flags=re.S)
    html = sections(render(text, folder))
    scripts = []

    def insert(match):
        box, script = practice(source, match[1])
        (OUT / guide / f"{match[1]}.js").write_text(script)
        scripts.append(f"{match[1]}.js")
        return box

    html = re.sub(r"<!-- web: (\w+) -->", insert, html)
    write(guide, name, html, ["../" * len(pathlib.Path(guide).parts) + "lab.js", *scripts] if scripts else [])


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    shutil.copy(SITE / "style.css", OUT)
    for script in ("copy.js", "lab.js"):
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
