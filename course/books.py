"""Shows the notebook and the guide for agents of each level as pages, to read them on a phone: python3 course/books.py. It needs the package Markdown.
The sources are in levels/: change them there, and not here. The code of each cell is folded. After a question 🤔, the result is folded too, so that the reader decides first."""
import html, json, pathlib, re
import markdown
COURSE = pathlib.Path(__file__).parent; HOME = "../../"
# level: its folder in levels/, the start of the names of its two pages, and what it is about
LEVELS = {
    1: ("the-model", "model", "the model"),
    2: ("your-first-agent", "first-agent", "your first agent"),
    3: ("the-harness", "harness", "the harness"),
    4: ("connect-it", "connect", "connect it"),
    5: ("complex-tasks", "complex", "complex tasks"),
    6: ("production", "production", "production"),
}
CSS = """.bk{max-width:900px;margin:auto;padding:110px clamp(16px,4vw,48px) 0}.bk h1{font-size:clamp(48px,9vw,110px);line-height:.92;letter-spacing:-.035em;margin-bottom:28px}.bk h2{font-size:clamp(34px,5vw,60px);line-height:1;margin:clamp(64px,8vw,110px) 0 22px}.bk h3{font-size:clamp(26px,3vw,36px);line-height:1.1;margin:52px 0 16px}
.bk p,.bk li{margin-bottom:16px}.bk ul,.bk ol{padding-left:1.2em;margin-bottom:20px}.bk ul{list-style:disc}.bk ol{list-style:decimal}.bk blockquote{margin:22px 0;padding:20px 24px;border-radius:22px;background:var(--p)}.bk blockquote p:last-child{margin:0}
.bk pre{font:500 16px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--p);border-radius:18px;padding:20px;margin:16px 0;white-space:pre-wrap;overflow-wrap:anywhere}.bk code{font:500 .86em ui-monospace,SFMono-Regular,Menlo,monospace;overflow-wrap:anywhere}.bk pre code{font-size:16px}
.bk details{border-radius:22px;background:var(--p);margin:14px 0}.bk summary{cursor:pointer;padding:16px 22px;font-weight:600;border-radius:22px}.bk details>:not(summary){margin-inline:22px}.bk details>:last-child{margin-bottom:0;padding-bottom:20px}.bk details pre{background:var(--p2);margin-block:0 22px!important;padding-bottom:20px!important}
.bk .out{border-left:4px solid var(--t);border-radius:0 18px 18px 0}.bk .tb{overflow-x:auto;margin:20px 0}.bk table{border-collapse:collapse;font-size:18px;line-height:1.35;width:100%}.bk th,.bk td{text-align:left;vertical-align:top;padding:14px 18px 14px 0;border-top:1px solid var(--l);min-width:8.5em}.bk thead th{border:0;color:var(--t2);font-weight:500}.bk .go{margin-top:90px}.bk .where{color:var(--t2);font-size:18px}
@media(max-width:760px){.go a:last-child:not(:first-child){text-align:left}}
@media(max-width:760px){.bk pre.table{white-space:pre;overflow-x:auto}.bk .st,.bk .st tbody,.bk .st tr,.bk .st td{display:block}.bk .st thead{display:none}.bk .st tr{border-top:1px solid var(--l);padding:14px 0}.bk .st td{border:0;padding:4px 0}.bk .st td:not(:first-child):before{content:attr(data-n) ": ";color:var(--t2)}}"""
def text(t, names):
    t = re.sub(r"<details>\s*<summary>(.*?)</summary>(.*?)</details>", lambda m: f'\n<details markdown="1"><summary markdown="0">{m[1]}</summary>\n{m[2]}\n</details>\n', t, flags=re.S)
    t = markdown.markdown(t, extensions=["tables", "fenced_code", "md_in_html", "sane_lists"])
    t = re.sub(r"<table>.*?</table>", stack, t, flags=re.S)
    t = t.replace("[ ] ", "☐ ").replace("<table", '<div class="tb"><table').replace("</table>", "</table></div>")
    def link(m):
        if m[1].startswith("http"): return m[0]
        return f'<a href="{names[m[1]]}">{m[2]}</a>' if m[1] in names else m[2]   # the other files are only in the repository
    return re.sub(r'<a href="([^"]+)">(.*?)</a>', link, t, flags=re.S)
def stack(t):
    """On a phone, a table with four columns or more shows each row as a block: each cell carries the name of its column."""
    names = re.findall(r"<th[^>]*>(.*?)</th>", t[0], flags=re.S)
    if len(names) < 4: return t[0]
    n = iter(range(10**6)); return re.sub(r"<td[^>]*>", lambda m: f'<td data-n="{html.escape(re.sub("<.*?>", "", names[next(n) % len(names)]), True)}">', t[0]).replace("<table>", '<table class="st">')
def page(level, v, name, title, where, body, other):
    folder = COURSE / f"level-{level}" / name
    folder.mkdir(exist_ok=True); (folder / "index.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="../../base/tokens.css?v={v}"><link rel="stylesheet" href="../../base/style.css?v={v}"><style>{CSS}</style><script src="../../base/theme.js?v={v}"></script></head><body>
<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level {level}</a><button type="button" id="theme" hidden></button></header>
<main class="bk"><p class="where">{where}</p>
{body}
<nav class="go" aria-label="More of the level"><a href="../"><small>Level {level}</small>All the lessons</a>{other}</nav></main></body></html>
''')


def is_table(result):
    """A result with columns: on a phone it moves to the side, and does not break its lines."""
    lines = [line for line in result.split("\n") if line.strip()]
    return len(lines) > 3 and sum(bool(re.search(r"\S {3,}\S", line)) for line in lines) > len(lines) * .7


for level, (source, name, about) in LEVELS.items():
    src = COURSE.parent / "levels" / source; book, guide = f"{name}-notebook", f"{name}-guide"
    v = re.search(r'^(?:.*; )?V = "?(\d+)', (COURSE / f"level-{level}/pages.py").read_text(), flags=re.M)[1]
    # the links between these pages, seen from a page of any level
    names = {}
    for n, (folder, start, _) in LEVELS.items():
        up = "" if n == level else f"../level-{n}/"
        names |= {f"../{folder}/{file}": f"../{up}{start}-{page}/" for file, page in (("AGENTS.md", "guide"), ("README.md", "notebook"))}
        if n == level:
            names |= {"AGENTS.md": f"../{guide}/", f"{folder}.ipynb": f"../{book}/"}
    out, asks = [], False
    for c in json.loads((src / f"{source}.ipynb").read_text())["cells"]:
        code = "".join(c["source"])
        if c["cell_type"] == "markdown": out.append(text(code, names)); asks = "🤔" in code; continue
        result = "".join("".join(o.get("text", [])) for o in c["outputs"]).rstrip()
        out.append(f'<details><summary>The code</summary><pre tabindex="0">{html.escape(code)}</pre></details>')
        if result:
            shown = f'<pre class="out{" table" if is_table(result) else ""}" tabindex="0">{html.escape(result)}</pre>'
            out.append(f'<details class="see"><summary>See the result</summary>{shown}</details>' if asks else shown)
    page(level, v, book, f"Notebook: {about}", f"The notebook of level {level}, with its saved results. To run it, open levels/{source}/{source}.ipynb.", "\n".join(out), f'<a href="../{guide}/"><small>For your agent</small>Build yours</a>')
    page(level, v, guide, f"Guide for your agent: {about.replace('your first', 'a first')}", f"The file that your coding agent reads when you want to build yours: levels/{source}/AGENTS.md. You can read it too.", text((src / "AGENTS.md").read_text(), names), f'<a href="../{book}/"><small>Notebook</small>See it work</a>')
print("written")
