"""The frame that all the pages of level 4 share: head, header, first screen, small program, closing. python3 pages.py writes each index.html from <lesson>/body.html.
It runs each small program in an empty folder, with the Python that comes with a Mac, and puts what it printed on the page."""
import html, pathlib, shutil, subprocess, sys, tempfile
H = pathlib.Path(__file__).parent; V = "27"
HOME, L3, PDF = "../../", "../../level-3/", "extraction/"   # the home page of the course, level 3, and the approved practice of lesson 18
LIST = [("connect/", "Lesson 17", "APIs and MCP"), ("documents/", "Lesson 18", "RAG"), ("outside/", "Lesson 19", "Security"), ("building/", "Challenge", "The building")]
SAYS = {"Lesson 17": "How an agent reaches other systems, and how to choose which ones to connect.", "Lesson 18": "Answers from your documents: when you need them, and how to search them.", "Lesson 19": "The agent reads what strangers write. How to limit what a lie or an order in a text can do.", "Challenge": "The three ideas together. You prepare an assistant for a building of 60 homes, and then its week begins."}
PAGES = {  # title of the tab, size of the title, words of the first screen, what the drawing shows, scenes, need line, link
    "connect": ("APIs and MCP: connect an agent", "--h:15vw;--hs:21vw", "How an agent reaches the systems around it.", "APIs<br>and MCP", "An agent alone cannot see your sales, your logs, or your calendar. A connection lets it ask them, and sometimes change them. Learn which ones to make.", "Thousands of small spheres gather as a plug and a socket, apart. Then they join.",
        "const plug = [[0, .24, .3, .52], [.3, .34, .12, .08], [.3, .58, .12, .08]], socket = x => [[x, .24, .1, .1], [x, .42, .1, .16], [x, .66, .1, .1], [x + .1, .24, .24, .52]];\nhero([[...plug, ...socket(.62)], [...plug, ...socket(.32)]], { shape: 1.7 });",
        "From lesson 7, one idea: the model asks for a tool, and your code runs it.", "alarm", "Read its message"),
    "documents": ("RAG: answers from your documents", "--h:27vw;--hs:36vw", "Find the right text first. Then let the model answer.", "RAG", "A model has not read your guides, your contracts, or your rules. RAG, retrieval-augmented generation, looks for the pages that fit a question and gives them to the model.", "Thousands of small spheres gather as a shelf of papers. Then one of them comes out.",
        "const shelf = n => Array.from({ length: 9 }, (_, i) => i === n ? [i * .112, 0, .085, .56] : [i * .112, .36, .085, .6]);\nhero([shelf(-1), shelf(5)], { shape: 1.5 });",
        "From lesson 3, one idea: the model answers with what it has in front of it.", "guide", "Ask the first question"),
    "outside": ("Security: when an agent reads what strangers write", "--h:15vw;--hs:22vw", "Your agent reads what strangers write.", "Security", "A message, a web page, or a file can carry an order or a lie. You cannot stop people from writing them. You can decide how much damage they can do.", "Thousands of small spheres gather as a written message. Then a frame closes around it.",
        "const lines = [.9, .7, .82, .5].map((w, i) => [.18, .24 + i * .15, w * .64, .07]);\nhero([lines, [...lines, [0, 0, 1, .07], [0, .93, 1, .07], [0, .07, .05, .86], [.95, .07, .05, .86]]], { shape: 1.45 });",
        "From lesson 7, one idea: a tool that does not exist is a limit.", "ticket", "Read the message"),
    "building": ("Challenge: the building", "--h:14vw;--hs:18vw", "Everything of level&nbsp;4, in another job.", "The<br>building", "Sixty homes, one administrator, and too many messages. You decide what the assistant can see, believe, and do. Then its week begins, and you see what happens.", "Thousands of small spheres gather as a building with many windows. Then only some windows stay.",
        "const win = f => [0, 1, 2, 3, 4].flatMap(r => [0, 1, 2, 3, 4].filter(c => f(r, c)).map(c => [.06 + c * .19, r * .17, .12, .1])), base = [[0, .88, .42, .12], [.58, .88, .42, .12]];\nhero([[...win(() => 1), ...base], [...win((r, c) => (r * 3 + c * 5) % 7 < 3), ...base]], { shape: 1 });",
        "It uses the three lessons. You can start here, and go back to the one that you need.", "plan", "Prepare it"),
}


def moving(name):
    """The scripts of the moving diagrams of one lesson: base/move.js, and then its own files"""
    own = [f for f in ("flow-data.js", "fill.js", "flow.js") if (H / name / f).exists()]
    return "".join(f'<script src="{f}?v={V}"></script>' for f in (["../../base/move.js"] + own if own else []))


def head(title, up, css):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}../base/tokens.css?v={V}"><link rel="stylesheet" href="{up}../base/style.css?v={V}"><link rel="stylesheet" href="{up}level.css?v={V}"><link rel="stylesheet" href="{css}?v={V}"><link rel="stylesheet" href="{up}../base/top.css?v={V}"><script src="{up}../base/theme.js?v={V}"></script><script src="{up}../base/top.js?v={V}"></script><script type="importmap">{{"imports":{{"three":"{up}../base/vendor/three.module.min.js"}}}}</script></head><body>
'''


def nav(place):
    at = [p for p, _, _ in LIST].index(place); go = lambda i: f'<a href="../{LIST[i][0]}"><small>{LIST[i][1]}</small>{LIST[i][2]}</a>'
    back = go(at - 1) if at else f'<a href="{L3}"><small>Level 3</small>The harness</a>'
    return '<nav class="go" aria-label="Lessons">' + back + (go(at + 1) if at + 1 < len(LIST) else '<a href="../"><small>Level 4</small>All the lessons</a>') + "</nav>"


def piece(folder):
    source = folder / "piece.py"
    if not source.exists(): return ""
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(source, t); out = subprocess.run([sys.executable, "piece.py"], cwd=t, capture_output=True, text=True, timeout=20); assert out.returncode == 0, out.stderr
    return f'''<details class="piece"><summary>The small program</summary><div><p>Save it as piece.py, and run it with: python3 piece.py</p><pre tabindex="0" aria-label="The program">{html.escape(source.read_text().rstrip())}</pre><button type="button" class="btn">Copy the program</button><span role="status"></span><p style="margin-top:28px">What it prints:</p><pre tabindex="0" aria-label="What it prints">{html.escape(out.stdout.rstrip())}</pre></div></details>'''


for name, (title, size, what, h1, why, drawing, scenes, need, to, go) in PAGES.items():
    if not (H / name / "body.html").exists(): print("not yet:", name); continue
    place = name + "/"; label = next(x for x in LIST if x[0] == place)[1]
    (H / name / "index.html").write_text(head(title, "../", "style.css") + f'''<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level 4<span>, {label.lower()}</span></a><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="{size}">
<canvas role="img" aria-label="{drawing}"></canvas>
<p class="what-is">{what}</p>
<div class="end"><h1>{h1}</h1><p class="why">{why}</p></div>
</section>
<p class="need"><span>{need}</span> <a href="#{to}">{go}</a></p>
''' + (H / name / "body.html").read_text().replace("@@PIECE@@", piece(H / name)).rstrip().removesuffix("</div>") + nav(place) + f'''
</div>
</main><script src="../../base/parts.js?v={V}"></script><script src="data.js?v={V}"></script>{moving(name)}<script src="page.js?v={V}"></script><script type="module">
import hero from '../../base/hero.js?v={V}';
{scenes}
</script></body></html>
''')

row = lambda u, n, t, d: f'<li><a href="{u}"><small>{n}</small><b>{t}</b><span>{d}</span></a></li>'
rows = [row(u, n, t, SAYS[n]) for u, n, t in LIST]; rows.insert(2, row(PDF, "Practice of lesson 18", "Extraction", "Before you can search a PDF, you must take the text out of it. Two decisions: its tables, and where to cut."))
(H / "index.html").write_text(head("Level 4: connect it", "", "index.css") + f'''<header class="top"><a href="../">AI for Engineers</a><span>Level 4</span><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="--h:16vw;--hs:21vw">
<canvas role="img" aria-label="Thousands of small spheres gather as one block. Then lines join it to three others."></canvas>
<p class="what-is">Level 4. Give an agent your systems, your documents, and your messages.</p>
<div class="end"><h1>Connect<br>it</h1><p class="why">Three lessons, a practice, and a challenge. At the end, you can choose what to connect, find the text that is valid, and limit the damage of a lie.</p></div>
</section>
<section class="way"><div class="mv" id="mv" data-level="4"><div class="mv-field"><canvas aria-hidden="true"></canvas></div></div></section>
<nav class="ix" aria-label="Level 4"><ol>
''' + "\n".join(rows) + f'''
<li><a href="connect-notebook/"><small>Notebook</small><b>See it work</b><span>You decide what may reach the model and what may leave, and then you try with your own model.</span></a></li>
<li><a href="connect-guide/"><small>Your agent</small><b>Build yours</b><span>A guide for your coding agent. It draws what goes in and what goes out, and you decide what stays open.</span></a></li>
</ol></nav>
<p class="ix-end">The lessons follow one example, an agent that looks for the cause of an alert in an online shop. It is only the example. Each lesson ends in another job, such as a library, a school, or a company that reads job applications, and the challenge is about a building. The systems are invented, and the answers of the models are real. Each lesson has a small program that you can run without a key. If you want to see first what a tool is, start with <a href="../level-2/tools/">lesson 7</a>.</p>
</main><script src="../base/move.js?v={V}"></script><script src="../base/way.js?v={V}"></script><script type="module">
import hero from '../base/hero.js?v={V}';
const core = [0, .32, .3, .36], far = [[.72, 0, .28, .22], [.72, .39, .28, .22], [.72, .78, .28, .22]];
hero([[core, ...far], [core, ...far, [.3, .475, .42, .05], [.48, .09, .05, .82], [.53, .09, .19, .05], [.53, .86, .19, .05]]], {{ shape: 1.4 }});
</script></body></html>
''')
print("written")
