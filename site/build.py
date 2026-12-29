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
from openings import OPENINGS

SITE = pathlib.Path(__file__).resolve().parent
ROOT = SITE.parent
OUT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
FILES = os.environ.get("FILES", "https://github.com/ai-step-by-step/ai-for-engineers/blob/main/")
# Each guide: its short name, its simulator, and its levels. A level has a name and its pages, in order. Its notebook has the same name: example/level-1-prototype.ipynb.
GUIDES = {"concepts/learning": {
    "name": "Learning",
    "simulator": "learning",
    "levels": {
        "Level 1: learn": ["README.md", "neural-networks.md", "did-it-learn.md"],
        "To build": [],
    },
}, "concepts/language": {
    "name": "Words",
    "simulator": "language",
    "levels": {
        "Level 1: words": ["README.md", "how-a-language-model-writes.md", "embeddings.md"],
        "Level 2: limits": ["why-it-invents.md", "context-and-memory.md"],
        "To build": [],
    },
}, "concepts/transformers": {
    "name": "Transformers",
    "simulator": "transformers",
    "levels": {
        "Level 1: understand": ["README.md", "from-text-to-assistant.md", "long-contexts.md", "types-of-transformers.md"],
        "Level 2: create": ["create-a-small-one.md", "use-adapt-or-train.md"],
        "To build": [],
    },
}, "architectures/rag": {
    "name": "RAG",
    "simulator": "rag",
    "example": "architectures/rag/example/short-documents",
    "levels": {
        "Level 1: prototype": ["README.md", "extraction.md", "chunks.md", "embeddings.md", "search.md", "answers.md", "testing.md"],
        "Level 2: chat": ["storage.md", "conversation.md", "real-use.md"],
        "Level 3: company": ["permissions.md", "re-ranking.md", "operation.md"],
        "To build": [],
    },
}, "architectures/tool-agent": {
    "name": "Agents",
    "simulator": "tool-agent",
    "levels": {
        "Level 1: one agent": ["README.md", "designing-tools.md", "prompt-injection.md", "evaluating-an-agent.md"],
        "Level 2: long work": ["workflow-or-agent.md", "state-and-resumption.md", "several-agents.md"],
        "Level 3: yours": ["create-your-own.md", "in-production.md"],
        "To build": [],
    },
}, "concepts/evaluation": {
    "name": "Evaluation",
    "simulator": "evaluation",
    "levels": {
        "Level 1: evaluate": ["README.md", "a-model-as-a-judge.md", "observing-an-ai-system.md"],
        "To build": [],
    },
}}
# Pages that are being tested. They are built, and the first page of the guides does not name them.
DRAFTS = {}
# The addresses of the first guide of RAG, and of the two about search. Each one opens the page that has its topic now
MOVED = {f"architectures/basic-rag/{old}.html": f"architectures/rag/{new}.html" for old, new in {
    "index": "index", "preparing-documents": "chunks", "types-of-chunks": "chunks", "embeddings-and-search": "embeddings", "types-of-embeddings": "embeddings", "choosing-models": "embeddings",
    "answering-with-sources": "answers", "testing": "testing", "storing-and-updating": "storage", "conversation": "conversation", "hybrid-search": "search", "improving": "real-use",
    "permissions": "permissions", "search-in-stages": "re-ranking", "operating": "operation", "final-challenge": "operation"}.items()} | {f"decisions/{name}/index.html": "architectures/rag/search.html" for name in ("assistant-search", "how-to-search")}
SHARED = ("copy.js", "code.js", "lab.js", "panels.js", "base/move.js", "base/moves.js")      # the scripts of more than one page
ALL = {**GUIDES, **DRAFTS}
PAGES = {(ROOT / guide / name).resolve() for guide, g in ALL.items() for name in sum(g["levels"].values(), [])}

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


def course_rules():
    """The rules of the course that the guides use: the top, the first screen, the moving diagrams, and the end. The others have names that the practices use for something else."""
    keep = re.compile(r"^(\*|\[hidden\]|body|button|a\{|:focus|h1|canvas|\.(top|hero|what-is|end|go|mv|fl-|need)\b|\.(fl-|mv-))")
    out = []
    for rule in re.findall(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*\s*\}|[^{}@]+\{[^{}]*\}", re.sub(r"/\*.*?\*/", "", (ROOT / "course/base/style.css").read_text(), flags=re.S)):
        rule = rule.strip()
        inside = re.fullmatch(r"(@media[^{]*)\{(.*)\}", rule, flags=re.S)
        rules = [r.strip() for r in re.findall(r"[^{}]+\{[^{}]*\}", inside[2] if inside else rule)]
        rules = [r for r in rules if keep.match(r) or ".why" in r.split("{")[0]]
        body = "".join(rules).replace(".why", ".end .why").replace(".end .end", ".end").replace("canvas{position", ".hero canvas,.mv-field>canvas{position")
        body = re.sub(r"(?<![\w-])\.top\b", "header.top", re.sub(r"(?<![\w-])\.go\b", "nav.go", body))
        if body:
            out.append(f"{inside[1]}{{{body}}}" if inside else body)
    return "\n".join(out) + "\n"


def opening(place):
    """The first screen: the topic in very large words, what it is, why it matters, and a drawing of spheres that says the same. Every page needs one: without it, the build stops."""
    o = OPENINGS[place]
    longest = max(len(re.sub(r"&\w+;", "-", line)) for line in o["title"].split("<br>"))
    two = "<br>" in o["title"]
    size = f'--h:{min(15 if two else 25, 62 / (.53 * longest)):.1f}vw;--hs:{min(21 if two else 34, 88 / (.53 * longest)):.1f}vw'
    return (f'<section class="hero" style="{size}">\n<canvas role="img" aria-label="{o["drawing"]}"></canvas>\n<p class="what-is">{o["what"]}</p>\n'
            f'<div class="end"><h1>{o["title"]}</h1><p class="why">{o["why"]}</p></div>\n</section>\n')


def shell(place, title, about, under, need, html, end, scripts):
    """The page around the text: the same for every guide, and for the first page of the guides."""
    up = "../" * (len(pathlib.Path(place).parts) - 1) or "./"
    o = OPENINGS[place]
    (OUT / place).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{escape(about)}">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}base/tokens.css"><link rel="stylesheet" href="{up}guide.css"><link rel="stylesheet" href="{up}base/moves.css"><link rel="stylesheet" href="{up}base/top.css"><script src="{up}base/theme.js"></script><script src="{up}base/top.js"></script><script type="importmap">{{"imports":{{"three":"{up}base/vendor/three.module.min.js"}}}}</script></head><body>
<header class="top"><a href="{up}index.html">AI for Engineers</a>{under}<button type="button" id="theme" hidden></button></header>
<main>
{opening(place)}<p class="need">{need}</p>
<div class="guide" id="content">{html}</div>
{end}
</main>{"".join(f'<script src="{up if s in SHARED else ""}{s}"></script>' for s in scripts)}<script type="module">
import hero from '{up}base/hero.js';
import {{ R, frame, line, ring }} from '{up}scenes.js';
hero({o["scenes"]}, {{ shape: {o.get("shape", 1.4)} }});
</script></body></html>
''')


def lessons(guide):
    return [n for level, names in ALL[guide]["levels"].items() if level.startswith("Level") for n in names]


def question(guide, name):
    return re.search(r"^# (.*)", (ROOT / guide / name).read_text(), flags=re.M)[1]


def pages(guide, name):
    """All the pages of a guide, at the end of each one, with the notebook of each level and the instructions for an agent."""
    out, order = "", lessons(guide)
    for level, names in ALL[guide]["levels"].items():
        if not level.startswith("Level"):
            continue
        items = "".join(f'<li><a href="{web(n)}"{" aria-current=page" if n == name else ""}><small>{order.index(n) + 1}</small><b>{question(guide, n)}</b></a></li>' for n in names)
        book = f"example/{slug(level)}.ipynb"
        out += f"<h3>{level}</h3><ol>{items}</ol>" + (f'<p class="files"><a href="{FILES}{guide}/{book}">Notebook of this level</a></p>' if (ROOT / guide / book).exists() else "")
    return f'<section class="pages" id="pages"><h2>All the pages of {ALL[guide]["name"]}</h2>{out}<p class="files"><a href="{FILES}{guide}/AGENTS.md">AGENTS.md</a>: the instructions for your coding agent.</p></section>'


def around(guide, name):
    """The page before and the page after."""
    order = lessons(guide)
    at, link = order.index(name), lambda n, words: f'<a href="{web(n)}"><small>{words}</small>{question(guide, n)}</a>'
    guides = "../" * len(pathlib.Path(guide).parts) + "guides.html"
    return ('<nav class="go" aria-label="Pages">' + (link(order[at - 1], "Before") if at else f'<a href="{guides}"><small>Before</small>All the guides</a>')
            + (link(order[at + 1], "Next") if at + 1 < len(order) else f'<a href="{guides}"><small>Next</small>All the guides</a>') + "</nav>")


def described(text):
    """The place of a moving diagram, and its line "says", for a person who cannot see it"""
    return f'<div id="mv"></div><p class="mv-hide">{escape(re.search(r"^// says: (.*)$", text, flags=re.M)[1])}</p>'


def home():
    """The first page of the guides: the text of home.md, and the list of the pages."""
    listed = ""
    for guide, g in GUIDES.items():
        order = lessons(guide)
        listed += f'<h3 id="{slug(g["name"])}">{g["name"]}</h3><ol>' + "".join(f'<li><a href="{guide}/{web(n)}"><small>{i + 1}</small><b>{question(guide, n)}</b></a></li>' for i, n in enumerate(order)) + "</ol>"
    html = sections(render((SITE / "home.md").read_text(), SITE, web_from_home)).replace("<!-- pages -->", f'<div class="pages">{listed}</div>').replace("<!-- moves -->", described((SITE / "guides.js").read_text()))
    (OUT / "guides.move.js").write_text(f"((M, box) => {{\n{(SITE / 'guides.js').read_text()}}})(MOVES, document.getElementById('mv'));\n")
    shell("guides.html", "AI for Engineers: the guides", "Six guides to go deeper than the lessons: how a model learns, words, transformers, RAG, agents, and evaluation.", '<span class="at">The guides</span>',
          f'<span>{len(GUIDES)} guides, {sum(len(lessons(g)) for g in GUIDES)} pages. Read them in any order.</span> <a href="#the-path">Choose where to start</a>', f'<section id="top">{html}</section>', "", ["base/move.js", "base/moves.js", "guides.move.js"])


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


def moving(guide, source, name):
    """The moving diagram of a page, and its script, with the recorded data that it asks for in its first line."""
    text = (source / "moves" / f"{name.removesuffix('.md')}.js").read_text()
    asked = re.match(r"// (data|file): (\S+)(?: (\w+))?\n", text)
    seen = None if not asked else DATA[source.name].data(asked[2]) if asked[1] == "data" else json.loads((source / asked[2]).read_text())[asked[3]]
    data = json.dumps(seen, ensure_ascii=False, separators=(",", ":"))
    (OUT / guide / f"{name.removesuffix('.md')}.move.js").write_text(f"((M, DATA, box) => {{\n{text}}})(MOVES, {data}, document.getElementById('mv'));\n")
    return described(text)


def page(guide, simulator, name):
    folder, source = ROOT / guide, SITE / "simulators" / simulator
    text = (folder / name).read_text()
    body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    body = re.sub(r"\n---\n+\*\*Level \d.*\Z", "\n", body, flags=re.S)       # the last line of GitHub: here, the end of the page has the same links
    html = sections(render(body, folder))
    scripts = []

    def insert(match):
        box, script = practice(guide, source, match[1])
        (OUT / guide / f"{match[1]}.js").write_text(script)
        scripts.append(f"{match[1]}.js")
        return box

    html = re.sub(r"<!-- web: (\w+) -->", insert, html)
    html = re.sub(r"<!-- code: (\S+) -->(.*?)<!-- end of code -->", lambda m: code_box(guide, m[1], m[2]), html, flags=re.S)
    html = re.sub(r"<!-- map -->.*?<!-- end of map -->", lambda _: insert(["", "map"]), html, flags=re.S)
    html, count = re.subn("<!-- moves -->" if "<!-- moves -->" in html else r"(?:<p>)?<picture>.*?</picture>(?:</p>)?", lambda _: moving(guide, source, name), html, count=1, flags=re.S)
    assert count, f"{guide}/{name} has no place for its moving diagram"
    html = re.sub(r"(?:<p>)?<picture>.*?</picture>(?:</p>)?", "", html, flags=re.S)     # a second drawing, for GitHub
    title = re.search(r"<h1>(.*?)</h1>", html)[1]
    html = html.replace(f"<h1>{title}</h1>", f'<h2 id="question">{title}</h2>', 1)
    order, up = lessons(guide), "../" * len(pathlib.Path(guide).parts)
    runtime = [] if not scripts else ["panels.js" if simulator == "rag" else "lab.js"]
    shell(f"{guide}/{web(name)}", re.sub("<.*?>", "", title), about(text)["learn"], f'<a class="at" href="{up}guides.html">Guides<span>, {ALL[guide]["name"]}</span></a>',
          f'<span>{ALL[guide]["name"]}, page {order.index(name) + 1} of {len(order)}. {about(text)["learn"]}</span> <a href="#pages">All the pages</a>',
          f'<section id="top">{html}</section>{pages(guide, name)}', around(guide, name),
          ["copy.js", *(["code.js"] if '<details class="code"' in html else []), *runtime, *scripts, "base/move.js", "base/moves.js", f"{name.removesuffix('.md')}.move.js"])


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    for script in SHARED:
        if "/" not in script:
            shutil.copy(SITE / script, OUT)
    shutil.copy(SITE / "scenes.js", OUT)
    (OUT / "guide.css").write_text("/* Written by build.py: the rules of course/base/style.css, and then site/guide.css */\n" + course_rules() + (SITE / "guide.css").read_text())
    shutil.copytree(ROOT / "course", OUT, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.py", "*.md", "body.html", "sources.json", "__pycache__", ".DS_Store", "es"))
    sys.path.insert(0, str(ROOT / "course/es"))
    import translate
    spanish, old = translate.build(OUT)
    home()
    built = 1
    for guide, g in ALL.items():
        if (ROOT / guide / "assets").exists():
            shutil.copytree(ROOT / guide / "assets", OUT / guide / "assets", ignore=shutil.ignore_patterns("*.svg"))      # the drawings are for GitHub: here they move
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
