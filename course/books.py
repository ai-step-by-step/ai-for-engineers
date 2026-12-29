"""Shows the notebook and the guide for agents of each level as pages, to read them on a phone: python3 course/books.py. It needs the package Markdown.
The sources are in levels/: change them there, and not here. Each page opens like the lessons, and its moving diagram is in the file flow.js of its folder. The code of each cell is folded. After a question 🤔, the result is folded too, so that the reader decides first."""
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
# the first screen of each page: size of the title on a computer and on a phone, title, what it is, why it matters, what the drawing shows, its scenes and its shape, and the title of the moving diagram
OPENINGS = {
    "model-notebook": ("--h:14vw;--hs:20vw", "Read the<br>answers", "Real answers of a model, before you use one.", "They can all sound right. You decide which ones you would use, and then you look at what happened.", "Thousands of small spheres gather as a page of text. Then only one line of the page stays large.", "hero([[0, 1, 2, 3, 4].map(i => [0, i * .2, [1, .84, .94, .7, .9][i], .11]), [0, 1, 2, 3, 4].map(i => i === 2 ? [0, .34, 1, .32] : [0, i < 2 ? i * .14 : .58 + i * .1, .5, .05])], { shape: 1.5 });", "One question, three readings"),
    "model-guide": ("--h:16vw;--hs:22vw", "Give it<br>one task", "Your agent builds it with you. You decide what is right.", "A task for a model starts with one real example and its right answer. Without them, it is hard to say if it works.", "Thousands of small spheres gather as one block. Then the block opens in ten equal ones.", "hero([[[.28, .12, .44, .76]], Array.from({ length: 10 }, (_, i) => [i % 5 * .205, i < 5 ? .08 : .56, .15, .36])], { shape: 1.6 });", "Who does what"),
    "first-agent-notebook": ("--h:14vw;--hs:20vw", "Follow<br>the agent", "What an agent opened, in what order, and what it said.", "Its last message looks finished. Its record says what it never opened.", "Thousands of small spheres gather as many small places. Then some of them join in one way.", "hero([Array.from({ length: 24 }, (_, i) => [i % 6 * .17, Math.floor(i / 6) * .26, .08, .11]), [[0, .26, .42, .11], [.34, .26, .08, .37], [.34, .52, .42, .11], [.68, .52, .08, .37], [.68, .78, .32, .11]]], { shape: 1.5 });", "Where does it look?"),
    "first-agent-guide": ("--h:15vw;--hs:21vw", "Do you<br>need one?", "Your agent looks at your job, and says if it needs an agent.", "Many jobs end as fixed steps, with a small agent inside or with none. That is less work, and less that can fail.", "Thousands of small spheres gather as five steps. Then one of the five grows, and the others stay small.", "hero([[0, 1, 2, 3, 4].map(i => [i * .21, .3, .15, .4]), [[0, .4, .13, .2], [.17, .4, .13, .2], [.34, .08, .32, .84], [.7, .4, .13, .2], [.87, .4, .13, .2]]], { shape: 1.9 });", "Each step, alone"),
    "harness-notebook": ("--h:17vw;--hs:25vw", "Turn<br>it off", "Six parts around a model, and a switch for each one.", "You know what a part is for when you see what happens without it.", "Thousands of small spheres gather as six blocks around a center. Then one of the six is not there.", "const six = [[.02, 0], [.38, 0], [.74, 0], [.02, .72], [.38, .72], [.74, .72]].map(([x, y]) => [x, y, .24, .28]), core = [.34, .37, .32, .26];\nhero([[core, ...six], [core, ...six.filter((_, i) => i !== 2)]], { shape: 1.5 });", "The six parts"),
    "harness-guide": ("--h:15vw;--hs:21vw", "Leave it<br>alone", "What must be true before nobody looks.", "Your coding agent looks at what the other one can really do today. You choose what is closed, and what waits for you.", "Thousands of small spheres gather as a large open square. Then the square closes, with one door.", "hero([[[0, 0, .1, 1], [0, 0, 1, .12], [0, .88, 1, .12]], [[0, 0, .1, 1], [0, 0, 1, .12], [0, .88, 1, .12], [.9, 0, .1, .36], [.9, .64, .1, .36], [.38, .38, .24, .24]]], { shape: 1.3 });", "One answer for each action"),
    "connect-notebook": ("--h:14vw;--hs:20vw", "What may<br>come in?", "Systems, documents, and the words of strangers.", "A model can believe what it reads. So your code looks at each thing before the model does.", "Thousands of small spheres gather as four long lines. Then a wall stands in front of them.", "hero([[0, 1, 2, 3].map(i => [0, i * .26 + .04, .6, .13]), [[.5, 0, .07, .3], [.5, .5, .07, .5], [0, .3, .34, .13], [0, .04, .34, .13], [0, .56, .34, .13], [0, .82, .34, .13]]], { shape: 1.6 });", "Four answers at 10:41"),
    "connect-guide": ("--h:16vw;--hs:22vw", "Draw it<br>first", "What comes in, what goes out, and who reads it.", "A new connection can open a way that you did not see. A small drawing shows it before anything is connected.", "Thousands of small spheres gather as a block with two ways in and two ways out. Then one of the ways out closes.", "const c = [.36, .22, .28, .56], io = [[0, .28, .34, .1], [0, .62, .34, .1], [.66, .28, .34, .1], [.66, .62, .34, .1]];\nhero([[c, ...io], [c, ...io.slice(0, 2), io[3], [.72, .12, .05, .42]]], { shape: 1.6 });", "What comes in, and what goes out"),
    "complex-notebook": ("--h:14vw;--hs:20vw", "Say what<br>is good", "Work that is too long to read line by line.", "The tests are green and the report is sure. You need your own way to look.", "Thousands of small spheres gather as many equal bars. Then some of them come out of the line.", "const bars = f => Array.from({ length: 14 }, (_, i) => [i * .073, .2 + f(i), .045, .6]);\nhero([bars(() => 0), bars(i => [2, 5, 6, 10, 12].includes(i) ? -.2 : 0)], { shape: 1.7 });", "The 29 charges"),
    "complex-guide": ("--h:24vw;--hs:34vw", "Done", "Your agent writes with you what must be true at the end.", "“It works” cannot be checked. “Each order is paid once” can: it brings a proof, or says that there is none.", "Thousands of small spheres gather as four lines. Then a square appears beside each one.", "const lines = [.92, .7, .84, .6].map((w, i) => [.2, i * .27 + .03, w * .8, .1]);\nhero([lines, [...lines, ...[0, 1, 2, 3].map(i => [0, i * .27, .13, .16])]], { shape: 1.5 });", "Each sentence, and its proof"),
    "production-notebook": ("--h:15vw;--hs:21vw", "Three<br>nights", "The agent closed the alert. It should have called a person.", "The three nights end the same way. Do they have the same cause? The record says it.", "Thousands of small spheres gather as three long lines. Then each line breaks.", "hero([[0, 1, 2].map(i => [0, .1 + i * .33, 1, .14]), [.24, .5, .74].flatMap((x, i) => [[0, .1 + i * .33, x - .05, .14], [x + .05, .1 + i * .33, .95 - x, .14]])], { shape: 1.8 });", "From the end to the beginning"),
    "production-guide": ("--h:14vw;--hs:20vw", "The bad<br>night", "Five questions, answered on a calm day.", "One day somebody wakes up at three in the morning and asks them. The answers must exist before that.", "Thousands of small spheres gather as five separate steps. Then they join in one stair.", "hero([[0, 1, 2, 3, 4].map(i => [i * .21, .44, .13, .13]), [0, 1, 2, 3, 4].map(i => [i * .2, .82 - i * .19, .2, .18 + i * .19])], { shape: 1.7 });", "Five questions"),
}
CSS = """.bk{max-width:900px;margin:auto;padding:clamp(76px,9vw,130px) clamp(16px,4vw,48px) 0}.bk h2{font-size:clamp(34px,5vw,60px);line-height:1;margin:clamp(64px,8vw,110px) 0 22px}.bk h3{font-size:clamp(26px,3vw,36px);line-height:1.1;margin:52px 0 16px}
.bk p,.bk li{margin-bottom:16px}.bk ul,.bk ol{padding-left:1.2em;margin-bottom:20px}.bk ul{list-style:disc}.bk ol{list-style:decimal}.bk blockquote{margin:22px 0;padding:20px 24px;border-radius:22px;background:var(--p)}.bk blockquote p:last-child{margin:0}
.bk pre{font:500 16px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--p);border-radius:18px;padding:20px;margin:16px 0;white-space:pre-wrap;overflow-wrap:anywhere}.bk code{font:500 .86em ui-monospace,SFMono-Regular,Menlo,monospace;overflow-wrap:anywhere}.bk pre code{font-size:16px}
.bk details{border-radius:22px;background:var(--p);margin:14px 0}.bk summary{cursor:pointer;padding:16px 22px;font-weight:600;border-radius:22px}.bk details>:not(summary){margin-inline:22px}.bk details>:last-child{margin-bottom:0;padding-bottom:20px}.bk details pre{background:var(--p2);margin-block:0 22px!important;padding-bottom:20px!important}
.bk .out{border-left:4px solid var(--t);border-radius:0 18px 18px 0}.bk .tb{overflow-x:auto;margin:20px 0}.bk table{border-collapse:collapse;font-size:18px;line-height:1.35;width:100%}.bk th,.bk td{text-align:left;vertical-align:top;padding:14px 18px 14px 0;border-top:1px solid var(--l);min-width:8.5em}.bk thead th{border:0;color:var(--t2);font-weight:500}.bk .go{margin-top:90px}.bk>h2:first-child{margin-top:0}
@media(max-width:760px){.go a:last-child:not(:first-child){text-align:left}}
@media(max-width:760px){.bk pre:is(.table,.code){white-space:pre;overflow-x:auto}.bk .st,.bk .st tbody,.bk .st tr,.bk .st td{display:block}.bk .st thead{display:none}.bk .st tr{border-top:1px solid var(--l);padding:14px 0}.bk .st td{border:0;padding:4px 0}.bk .st td:not(:first-child):before{content:attr(data-n) ": ";color:var(--t2)}}"""
def text(t, names):
    t = re.sub(r"<details>\s*<summary>(.*?)</summary>(.*?)</details>", lambda m: f'\n<details markdown="1"><summary markdown="0">{m[1]}</summary>\n{m[2]}\n</details>\n', t, flags=re.S)
    t = markdown.markdown(t, extensions=["tables", "fenced_code", "md_in_html", "sane_lists"])
    t = "".join(p if p.startswith("<pre") else re.sub(r"\\\n", "<br>\n", p) for p in re.split(r"(<pre.*?</pre>)", t, flags=re.S))   # a line that ends with a backslash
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
    size, h1, what, why, drawing, scenes, moves = OPENINGS[name]
    says = re.search(r"^// says: (.*)$", (folder / "flow.js").read_text(), flags=re.M)[1]
    kind = "notebook" if name.endswith("notebook") else "for your agent"
    body = body.replace("<h1>", "<h2>").replace("</h1>", "</h2>")   # the title of the page is the one of the first screen
    (folder / "index.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="../../base/tokens.css?v={v}"><link rel="stylesheet" href="../../base/style.css?v={v}"><link rel="stylesheet" href="../../base/moves.css?v={v}"><style>{CSS}</style><link rel="stylesheet" href="../../base/top.css?v={v}"><script src="../../base/theme.js?v={v}"></script><script src="../../base/top.js?v={v}"></script><script type="importmap">{{"imports":{{"three":"../../base/vendor/three.module.min.js"}}}}</script></head><body>
<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level {level}<span>, {kind}</span></a><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="{size}">
<canvas role="img" aria-label="{drawing}"></canvas>
<p class="what-is">{what}</p>
<div class="end"><h1>{h1}</h1><p class="why">{why}</p></div>
</section>
<p class="need"><span>{where}</span> <a href="#read">Read it here</a></p>
<section class="wide" aria-labelledby="moves"><h2 id="moves">{moves}</h2><div id="mv"></div><p class="mv-hide">{html.escape(says)}</p></section>
<div class="bk" id="read">
{body}
<nav class="go" aria-label="More of the level"><a href="../"><small>Level {level}</small>All the lessons</a>{other}</nav></div>
</main><script src="../../base/move.js?v={v}"></script><script src="../../base/moves.js?v={v}"></script><script src="flow.js?v={v}"></script><script type="module">
import hero from '../../base/hero.js?v={v}';
{scenes}
</script></body></html>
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
        out.append(f'<details><summary>The code</summary><pre class="code" tabindex="0">{html.escape(code)}</pre></details>')
        if result:
            shown = f'<pre class="out{" table" if is_table(result) else ""}" tabindex="0">{html.escape(result)}</pre>'
            out.append(f'<details class="see"><summary>See the result</summary>{shown}</details>' if asks else shown)
    page(level, v, book, f"Notebook: {about}", f"The notebook of level {level}, with its saved results. To run it, open levels/{source}/{source}.ipynb.", "\n".join(out), f'<a href="../{guide}/"><small>For your agent</small>Build yours</a>')
    page(level, v, guide, f"Guide for your agent: {about.replace('your first', 'a first')}", f"The file that your coding agent reads when you want to build yours: levels/{source}/AGENTS.md. You can read it too.", text((src / "AGENTS.md").read_text(), names), f'<a href="../{book}/"><small>Notebook</small>See it work</a>')
print("written")
