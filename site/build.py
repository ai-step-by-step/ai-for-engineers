"""Turns the guides into web pages. The text comes from the Markdown files, so there is nothing to copy by hand.

pip install -r site/requirements.txt
python3 site/build.py            ->   _site/
python3 site/build.py ../draft   ->   another folder
"""
import html as escape
import json
import pathlib
import re
import shutil
import sys

from markdown_it import MarkdownIt

SITE = pathlib.Path(__file__).resolve().parent
ROOT = SITE.parent
OUT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
# Each guide: its simulator, its levels, and its notebooks. A level has a name and its pages, in order.
GUIDES = {"architectures/basic-rag": {
    "simulator": "basic-rag",
    "levels": {
        "Level 1: prototype": ["README.md", "preparing-documents.md", "embeddings-and-search.md", "answering-with-sources.md", "testing.md"],
        "Level 2: chat": ["storing-and-updating.md", "conversation.md", "hybrid-search.md", "improving.md"],
        "Level 3: company": ["permissions.md", "search-in-stages.md", "operating.md", "final-challenge.md"],
        "To choose": ["types-of-chunks.md", "types-of-embeddings.md", "choosing-models.md"],
    },
    "notebooks": ["example/level-1.ipynb", "example/level-2.ipynb", "example/level-3.ipynb"],
}}
PAGES = {(ROOT / guide / name).resolve() for guide, g in GUIDES.items() for name in sum(g["levels"].values(), []) + g["notebooks"]}

SHORT = {"types-of-chunks.md": "Chunks", "types-of-embeddings.md": "Embeddings", "choosing-models.md": "Models"}

ICONS = {
    "writers": '<path d="M14 6h26l10 10v38H14z"/><path d="M40 6v10h10M22 26h20M22 34h20M22 42h12"/>',
    "cut": '<path d="M6 32h30" stroke-dasharray="6 5"/><circle cx="54" cy="22" r="5"/><circle cx="54" cy="42" r="5"/><path d="M50 26L34 38M50 38L34 26"/>',
    "private": '<rect x="16" y="28" width="32" height="26" rx="3"/><path d="M22 28v-7a10 10 0 0 1 20 0v7M32 38v7"/>',
    "amount": '<rect x="8" y="10" width="36" height="24"/><path d="M14 40h36V18M20 46h36V24"/>',
}


def slug(text):
    return re.sub(r"\s+", "-", re.sub(r"<.*?>|[^\w\s-]", "", text.lower()).strip())


def web(name):
    return re.sub(r"\.(md|ipynb)\b", ".html", name.replace("README.md", "index.html"))


def link(match, folder):
    href = match[1]
    if re.match(r"https?:|#", href):
        return match[0]
    target = (folder / href.split("#")[0]).resolve()
    if target in PAGES and target.exists():
        step = re.search(r"section (\d+)", match[2]) if target.suffix == ".ipynb" else None
        return match[0].replace(href, web(href) + (f"#section-{step[1]}" if step else ""))
    return f'<span class="elsewhere">{match[2]}</span>'  # the page is not part of this site yet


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


def notebook(path):
    """The cells and their saved results, to read. To run it, open the file in an editor."""
    html = ""
    for cell in json.loads(path.read_text())["cells"]:
        source = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            html += render(source, path.parent)
            continue
        html += f'<pre class="cell"><code>{escape.escape(source)}</code></pre>'
        saved = "".join("".join(o.get("text") or o.get("data", {}).get("text/plain", "")) for o in cell["outputs"])
        if saved:
            html += f'<pre class="saved"><code>{escape.escape(saved)}</code></pre>'
    html = re.sub(r"<h2>(\d+)\.", r'</section><section id="section-\1"><h2 class="step">\1.', html)
    note = f'<p class="try"><strong>Run it:</strong> open <code>{path.relative_to(ROOT)}</code> in VS Code. This page shows it with its saved results.</p>'
    return sections(html.replace("</h1>", "</h1>" + note, 1))


def write(guide, name, html, scripts=()):
    """Puts the menu of the levels around a page. A page that does not exist yet is not in the menu."""
    out, menu, count = OUT / guide / web(name), "", 0
    here = "../" * (len(pathlib.Path(name).parts) - 1)
    for level, names in GUIDES[guide]["levels"].items():
        steps = ""
        for n in names:
            count += 1
            if (ROOT / guide / n).exists():
                words = re.search(r"^# (.*)", (ROOT / guide / n).read_text(), flags=re.M)[1]
                steps += f'<a href="{here}{web(n)}" title="{words}" aria-label="{words}"' + (' aria-current="page"' if n == name else "") + f'>{count if level.startswith("Level") else SHORT[n]}</a>'
        book = f"example/level-{level[6]}.ipynb"
        if level.startswith("Level") and (ROOT / guide / book).exists():
            steps += f'<a href="{here}{web(book)}"' + (' aria-current="page"' if book == name else "") + ' class="book">Notebook</a>'
        menu += f"<div><span>{level}</span>{steps}</div>"
    up = "../" * (len(pathlib.Path(guide).parts) + len(pathlib.Path(name).parts) - 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{re.search(r"<h1>(.*?)</h1>", html)[1]}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}style.css"></head><body><main><nav aria-label="Pages of this guide">{menu}</nav><section id="top">{html}</section></main>
{"".join(f'<script src="{script}"></script>' for script in scripts)}</body></html>
''')


def page(guide, simulator, name):
    folder, source = ROOT / guide, SITE / "simulators" / simulator
    text = re.sub(r"\A---\n.*?\n---\n", "", (folder / name).read_text(), flags=re.S)
    html = sections(render(text, folder))
    labs = dict(re.findall(r"<!-- (\w+) -->\n(.*?)(?=\n<!-- |\Z)", (source / "labs.html").read_text(), flags=re.S))
    labs["challenge"] = re.sub(r"\{\{(\w+)\}\}", lambda m: f'<svg viewBox="0 0 64 64" aria-hidden="true">{ICONS[m[1]]}</svg>', (source / "simulator.html").read_text())
    scripts = ["runs.js", "vectors.js", "labs.js"] + ["simulator.js"] * ("web: challenge" in html)
    html = re.sub(r"<!-- web: (\w+) -->", lambda m: labs[m[1]], html)
    for script in scripts:
        shutil.copy(source / script, OUT / guide)
    write(guide, name, html, scripts)


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    shutil.copy(SITE / "style.css", OUT)
    shutil.copytree(SITE / "fonts", OUT / "fonts")
    built = 0
    for guide, g in GUIDES.items():
        shutil.copytree(ROOT / guide / "assets", OUT / guide / "assets")
        for name in sum(g["levels"].values(), []):
            if (ROOT / guide / name).exists():
                page(guide, g["simulator"], name)
                built += 1
        for name in g["notebooks"]:
            if (ROOT / guide / name).exists():
                write(guide, name, notebook(ROOT / guide / name))
                built += 1
    print("Built", built, "pages in", OUT)
