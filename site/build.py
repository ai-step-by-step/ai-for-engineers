"""Turns the guides into web pages. The text comes from the Markdown files, so there is nothing to copy by hand.

pip install -r site/requirements.txt
python3 site/build.py   ->   _site/index.html
"""
import pathlib
import re
import shutil

from markdown_it import MarkdownIt

SITE = pathlib.Path(__file__).resolve().parent
ROOT = SITE.parent
OUT = ROOT / "_site"
GUIDES = {"architectures/basic-rag": ("basic-rag", ["README.md", "preparing-documents.md", "embeddings-and-search.md", "storing-and-querying.md", "answering-with-sources.md", "choosing-models.md", "architecture.md", "evaluating-and-fixing.md"])}  # guide: its simulator and its pages
PAGES = {(ROOT / guide / name).resolve() for guide, (_, names) in GUIDES.items() for name in names}

ICONS = {
    "writers": '<path d="M14 6h26l10 10v38H14z"/><path d="M40 6v10h10M22 26h20M22 34h20M22 42h12"/>',
    "cut": '<path d="M6 32h30" stroke-dasharray="6 5"/><circle cx="54" cy="22" r="5"/><circle cx="54" cy="42" r="5"/><path d="M50 26L34 38M50 38L34 26"/>',
    "private": '<rect x="16" y="28" width="32" height="26" rx="3"/><path d="M22 28v-7a10 10 0 0 1 20 0v7M32 38v7"/>',
    "amount": '<rect x="8" y="10" width="36" height="24"/><path d="M14 40h36V18M20 46h36V24"/>',
}


def slug(text):
    return re.sub(r"\s+", "-", re.sub(r"<.*?>|[^\w\s-]", "", text.lower()).strip())


def link(match, folder):
    href = match[1]
    if re.match(r"https?:|#", href):
        return match[0]
    target = (folder / href.split("#")[0]).resolve()
    if target in PAGES:
        return match[0].replace("README.md", "index.html").replace(".md", ".html")
    return f'<span class="elsewhere">{match[2]}</span>'  # the page is not part of this site yet


def table(html):
    """On a phone, a table with three columns or more shows each row as a card, except a table of numbers."""
    names = re.findall(r"<th.*?>(.*?)</th>", html)
    if len(names) < 3 or "text-align:right" in html and len(names) < 5:
        return f'<div class="table" tabindex="0">{html}</div>'
    count = iter(range(html.count("<td")))
    return '<div class="table cards">' + re.sub(r"<td", lambda _: f'<td data-name="{names[next(count) % len(names)]}"', html) + "</div>"


def page(guide, simulator, name):
    folder, source, out = ROOT / guide, SITE / "simulators" / simulator, OUT / guide
    text = re.sub(r"\A---\n.*?\n---\n", "", (folder / name).read_text(), flags=re.S)
    html = MarkdownIt("commonmark", {"html": True}).enable("table").render(text)
    html = re.sub(r'<a href="([^"]+)">(.*?)</a>', lambda m: link(m, folder), html, flags=re.S)
    html = re.sub(r"<table>.*?</table>", lambda m: table(m[0]), html, flags=re.S)
    html = re.sub(r"<h2>(Architecture decision.*?)</h2>", lambda m: f'</section><section class="decision" id="{slug(m[1])}"><h2>{m[1]}</h2>', html)
    html = re.sub(r"<h2>(.*?)</h2>", lambda m: m[0] if html[:m.start()].endswith('">') else f'</section><section id="{slug(m[1])}"><h2>{m[1]}</h2>', html)
    labs = dict(re.findall(r"<!-- (\w+) -->\n(.*?)(?=\n<!-- |\Z)", (source / "labs.html").read_text(), flags=re.S))
    labs["challenge"] = re.sub(r"\{\{(\w+)\}\}", lambda m: f'<svg viewBox="0 0 64 64" aria-hidden="true">{ICONS[m[1]]}</svg>', (source / "simulator.html").read_text())
    scripts = ["runs.js", "vectors.js", "labs.js"] + ["simulator.js"] * ("web: challenge" in html)
    html = re.sub(r"<!-- web: (\w+) -->", lambda m: labs[m[1]], html)
    title = re.search(r"<h1>(.*?)</h1>", html)[1]
    for script in scripts:
        shutil.copy(source / script, out)
    steps = "".join(f'<a href="{n.replace("README", "index").replace(".md", ".html")}"' + (' aria-current="page"' if n == name else "") + f'>{i}</a>' for i, n in enumerate(GUIDES[guide][1], 1))
    up = "../" * len(pathlib.Path(guide).parts)
    (out / name.replace("README", "index").replace(".md", ".html")).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}style.css"></head><body><main><nav aria-label="Pages of this guide">{steps}</nav><section id="top">{html}</section></main>
{"".join(f'<script src="{script}"></script>' for script in scripts)}</body></html>
''')


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    shutil.copy(SITE / "style.css", OUT)
    shutil.copytree(SITE / "fonts", OUT / "fonts")
    for guide, (simulator, names) in GUIDES.items():
        shutil.copytree(ROOT / guide / "assets", OUT / guide / "assets")
        for name in names:
            page(guide, simulator, name)
    print("Built", len(PAGES), "pages in _site")
