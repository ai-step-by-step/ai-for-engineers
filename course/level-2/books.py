"""Shows the notebook and the guide for agents of this level as pages, to read them on a phone: python3 books.py, before one_file.py. It needs the package Markdown.
The sources are in ai-for-engineers/levels/your-first-agent/: change them there, and not here. The code of each cell is folded. After a question 🤔, the result is folded too, so that the reader decides first."""
import html, json, pathlib, re
import markdown
H = pathlib.Path(__file__).parent; SRC = H.parents[1] / "levels/your-first-agent"; V = re.search(r'V = "(\d+)"', (H / "pages.py").read_text())[1]
BOOK, GUIDE = "first-agent-notebook", "first-agent-guide"; HOME = "../../"
CSS = """.bk{max-width:900px;margin:auto;padding:110px clamp(16px,4vw,48px) 0}.bk h1{font-size:clamp(48px,9vw,110px);line-height:.92;letter-spacing:-.035em;margin-bottom:28px}.bk h2{font-size:clamp(34px,5vw,60px);line-height:1;margin:clamp(64px,8vw,110px) 0 22px}.bk h3{font-size:clamp(26px,3vw,36px);line-height:1.1;margin:52px 0 16px}
.bk p,.bk li{margin-bottom:16px}.bk ul,.bk ol{padding-left:1.2em;margin-bottom:20px}.bk ul{list-style:disc}.bk ol{list-style:decimal}.bk blockquote{margin:22px 0;padding:20px 24px;border-radius:22px;background:var(--p)}.bk blockquote p:last-child{margin:0}
.bk pre{font:500 16px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--p);border-radius:18px;padding:20px;margin:16px 0;white-space:pre-wrap;overflow-wrap:anywhere}.bk code{font:500 .86em ui-monospace,SFMono-Regular,Menlo,monospace;overflow-wrap:anywhere}.bk pre code{font-size:16px}
.bk details{border-radius:22px;background:var(--p);margin:14px 0}.bk summary{cursor:pointer;padding:16px 22px;font-weight:600;border-radius:22px}.bk details>:not(summary){margin-inline:22px}.bk details>:last-child{margin-bottom:0;padding-bottom:20px}.bk details pre{background:var(--p2);margin-block:0 22px!important;padding-bottom:20px!important}
.bk .out{border-left:4px solid var(--t);border-radius:0 18px 18px 0}.bk .tb{overflow-x:auto;margin:20px 0}.bk table{border-collapse:collapse;font-size:18px;line-height:1.35;width:100%}.bk th,.bk td{text-align:left;vertical-align:top;padding:14px 18px 14px 0;border-top:1px solid var(--l);min-width:8.5em}.bk thead th{border:0;color:var(--t2);font-weight:500}.bk .go{margin-top:90px}.bk .where{color:var(--t2);font-size:18px}
@media(max-width:760px){.bk pre.table{white-space:pre;overflow-x:auto}.bk .st,.bk .st tbody,.bk .st tr,.bk .st td{display:block}.bk .st thead{display:none}.bk .st tr{border-top:1px solid var(--l);padding:14px 0}.bk .st td{border:0;padding:4px 0}.bk .st td:not(:first-child):before{content:attr(data-n) ": ";color:var(--t2)}}"""
def text(t):
    t = re.sub(r"<details>\s*<summary>(.*?)</summary>(.*?)</details>", lambda m: f'\n<details markdown="1"><summary markdown="0">{m[1]}</summary>\n{m[2]}\n</details>\n', t, flags=re.S)
    t = markdown.markdown(t, extensions=["tables", "fenced_code", "md_in_html", "sane_lists"])
    t = re.sub(r"<table>.*?</table>", stack, t, flags=re.S)
    t = t.replace("[ ] ", "☐ ").replace("<table", '<div class="tb"><table').replace("</table>", "</table></div>")
    def link(m):
        if m[1].startswith("http"): return m[0]
        name = {"AGENTS.md": GUIDE, "your-first-agent.ipynb": BOOK}.get(m[1])
        return f'<a href="../{name}/">{m[2]}</a>' if name else m[2]   # the other files are only in the repository
    return re.sub(r'<a href="([^"]+)">(.*?)</a>', link, t, flags=re.S)
def stack(t):
    """On a phone, a table with four columns or more shows each row as a block: each cell carries the name of its column."""
    names = re.findall(r"<th[^>]*>(.*?)</th>", t[0], flags=re.S)
    if len(names) < 4: return t[0]
    n = iter(range(10**6)); return re.sub(r"<td[^>]*>", lambda m: f'<td data-n="{html.escape(re.sub("<.*?>", "", names[next(n) % len(names)]), True)}">', t[0]).replace("<table>", '<table class="st">')
def page(name, title, where, body, other):
    (H / name).mkdir(exist_ok=True); (H / name / "index.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="../../base/tokens.css?v={V}"><link rel="stylesheet" href="../../base/style.css?v={V}"><link rel="stylesheet" href="../level.css?v={V}"><style>{CSS}</style><script src="../../base/theme.js?v={V}"></script></head><body>
<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level 2</a><button type="button" id="theme" hidden></button></header>
<main class="bk"><p class="where">{where}</p>
{body}
<nav class="go" aria-label="More of the level"><a href="../"><small>Level 2</small>All the lessons</a>{other}</nav></main></body></html>
''')
cells = json.loads((SRC / "your-first-agent.ipynb").read_text())["cells"]; out, asks = [], False
for c in cells:
    source = "".join(c["source"])
    if c["cell_type"] == "markdown": out.append(text(source)); asks = "🤔" in source; continue
    result = "".join("".join(o.get("text", [])) for o in c["outputs"]).rstrip(); wide = " table" if "three places" in source and "letters" in source else ""
    out.append(f'<details><summary>The code</summary><pre tabindex="0">{html.escape(source)}</pre></details>')
    if result: shown = f'<pre class="out{wide}" tabindex="0">{html.escape(result)}</pre>'; out.append(f'<details class="see"><summary>See the result</summary>{shown}</details>' if asks else shown)
page(BOOK, "Notebook: your first agent", "The notebook of level 2, with its saved results. To run it, open levels/your-first-agent/your-first-agent.ipynb.", "\n".join(out), f'<a href="../{GUIDE}/"><small>For your agent</small>Build yours</a>')
page(GUIDE, "Guide for your agent: a first agent", "The file that your coding agent reads when you want to build yours: levels/your-first-agent/AGENTS.md. You can read it too.", text((SRC / "AGENTS.md").read_text()), f'<a href="../{BOOK}/"><small>Notebook</small>See it work</a>')
print("written")
