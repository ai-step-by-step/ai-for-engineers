"""The frame that all the pages of level 2 share: head, header, first screen, small program, closing. python3 pages.py writes each index.html from <lesson>/body.html.
It runs each small program in an empty folder, with the Python that comes with a Mac, and puts what it printed on the page."""
import html, pathlib, shutil, subprocess, sys, tempfile
H = pathlib.Path(__file__).parent; V = "28"
HOME, L1 = "../../", "../../level-1/"   # the home page of the course, and level 1
LIST = [("choose/", "Lesson 6", "Agent, fixed steps, or no AI?"), ("tools/", "Lesson 7", "Tools"), ("loop/", "Lesson 8", "The agent loop"), ("check/", "Lesson 9", "Did it do well?"), ("paid/", "Challenge", "Paid twice?")]
SAYS = {"Lesson 6": "An agent chooses its own next step. When is that worth it, and when is a rule enough?", "Lesson 7": "What a model can ask your code to do, and what comes back. You will be the model.", "Lesson 8": "Ask, run, read, and again, until something stops it. Was that the right moment?", "Lesson 9": "How to test an agent by what it did, and not by what it says.", "Challenge": "The four ideas together, with money: some invoices arrived two times."}
PAGES = {  # title of the tab, size of the title, words of the first screen, what the drawing shows, scenes, need line, link
    "choose": ("Agent, fixed steps, or no AI?", "--h:13vw;--hs:16vw", "An agent is a program that lets a model choose the next step.", "Agent<br>or not?", "Some work needs that freedom. Some needs fixed steps, or a plain rule. You choose, one step at a time.", "Thousands of small spheres gather as three steps in a line. Then the line divides into many ways.",
        "hero([[[0, .4, .24, .2], [.24, .47, .14, .06], [.38, .4, .24, .2], [.62, .47, .14, .06], [.76, .4, .24, .2]], [[0, .4, .2, .2], [.2, .47, .16, .06], [.36, .08, .05, .84], [.41, .08, .2, .06], [.41, .47, .2, .06], [.41, .86, .2, .06], [.61, .02, .14, .18], [.61, .41, .14, .18], [.61, .8, .14, .18], [.75, .47, .11, .06], [.86, .41, .14, .18]]], { shape: 1.6 });",
        "You need nothing from the other lessons. The alerts of a shop are only an example: it works for any job.", "five", "Decide five alerts"),
    "tools": ("Tools: what an agent can see and do", "--h:21vw;--hs:29vw", "The functions that a model can ask your code to run.", "Tools", "A model cannot look at anything by itself. Its tools are its eyes and its hands, and you make them.", "Thousands of small spheres gather as a full table. Then a part of the table goes away.",
        "const rows = [0, 1, 2, 3, 4, 5, 6, 7], cell = (r, c) => [c * .26, r * .127, .22, .085];\nhero([rows.flatMap(r => [0, 1, 2, 3].map(c => cell(r, c))), rows.slice(0, 4).flatMap(r => [0, 1, 2, 3].map(c => cell(r, c)))], { shape: 1.4 });",
        "From lesson 6, one idea: the model asks, and your code runs.", "you", "Be the model"),
    "loop": ("The agent loop: why did it stop?", "--h:20vw;--hs:24vw", "Ask, run, read, and again. Until something stops it.", "The loop", "An agent stops for many reasons. Only one of them is that the work is done. You need to know which one it was.", "Thousands of small spheres gather as a closed ring. Then the ring stays open.",
        "const ring = n => Array.from({ length: n }, (_, i) => { const a = (i / 40) * Math.PI * 2 - Math.PI / 2; return [.5 + Math.cos(a) * .42 - .045, .5 + Math.sin(a) * .42 - .045, .09, .09]; });\nhero([ring(40), ring(31)], { shape: 1 });",
        "From lesson 7, one idea: the agent knows only what its tools say.", "why", "Say why it stopped"),
    "check": ("Did it do well?", "--h:13vw;--hs:18vw", "Testing an agent by what it did, and not by what it says.", "Did it<br>do well?", "An agent writes that the work is done. How do you know? Learn to check it, and to build a test that is difficult to fool.", "Thousands of small spheres gather as a page with a message. Then only a small part of it stays.",
        "hero([[.95, .99, .9, .97, .7].map((w, i) => [0, .06 + i * .19, w, .09]), [[0, .06, .12, .16], [0, .42, .12, .16], [0, .78, .12, .16], [.2, .11, .5, .06], [.2, .47, .34, .06], [.2, .83, .6, .06]]], { shape: 1.35 });",
        "From lesson 8, one idea: “finished” is only what the agent says.", "grade", "Grade four messages"),
    "paid": ("Challenge: paid twice?", "--h:16vw;--hs:22vw", "Everything of level 2, in another job.", "Paid<br>twice?", "Eight invoices wait to be paid today. Some of them were paid before. You build who decides it, and you prove that it works.", "Thousands of small spheres gather as two equal sheets. Then one of the sheets goes away.",
        "const sheet = x => [[x, 0, .4, .1], [x, .2, .3, .06], [x, .34, .36, .06], [x, .48, .26, .06], [x, .62, .33, .06], [x + .22, .84, .18, .12]];\nhero([[...sheet(0), ...sheet(.56)], sheet(.28)], { shape: 1.25 });",
        "It uses the four lessons. You can start here, and go back to the one that you need.", "p1", "Start"),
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
    back = go(at - 1) if at else f'<a href="{L1}"><small>Level 1</small>The model</a>'
    return '<nav class="go" aria-label="Lessons">' + back + (go(at + 1) if at + 1 < len(LIST) else '<a href="../"><small>Level 2</small>All the lessons</a>') + "</nav>"


def piece(folder):
    source = folder / "piece.py"
    if not source.exists(): return ""
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(source, t); out = subprocess.run([sys.executable, "piece.py"], cwd=t, capture_output=True, text=True, timeout=20); assert out.returncode == 0, out.stderr
    return f'''<details class="piece"><summary>The small program</summary><div><p>Save it as piece.py, and run it with: python3 piece.py</p><pre tabindex="0" aria-label="The program">{html.escape(source.read_text().rstrip())}</pre><button type="button" class="btn">Copy the program</button><span role="status"></span><p style="margin-top:28px">What it prints:</p><pre tabindex="0" aria-label="What it prints">{html.escape(out.stdout.rstrip())}</pre></div></details>'''


for name, (title, size, what, h1, why, drawing, scenes, need, to, go) in PAGES.items():
    if not (H / name / "body.html").exists(): print("not yet:", name); continue
    place = name + "/"; label = next(x for x in LIST if x[0] == place)[1]
    (H / name / "index.html").write_text(head(title, "../", "style.css") + f'''<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level 2<span>, {label.lower()}</span></a><button type="button" id="theme" hidden></button></header>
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

(H / "index.html").write_text(head("Level 2: your first agent", "", "index.css") + f'''<header class="top"><a href="../">AI for Engineers</a><span>Level 2</span><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="--h:15vw;--hs:19vw">
<canvas role="img" aria-label="Thousands of small spheres gather as one block. Then the block gets four arms."></canvas>
<p class="what-is">Level 2. A model that can look, decide, and look again.</p>
<div class="end"><h1>Your first<br>agent</h1><p class="why">Four lessons and a challenge. At the end, you can say if a job needs an agent, give it good tools, know why it stopped, and test what it did.</p></div>
</section>
<section class="way"><div class="mv" id="mv" data-level="2"><div class="mv-field"><canvas aria-hidden="true"></canvas></div></div></section>
<nav class="ix" aria-label="Level 2"><ol>
''' + "\n".join(f'<li><a href="{u}"><small>{n}</small><b>{t}</b><span>{SAYS[n]}</span></a></li>' for u, n, t in LIST) + f'''
<li><a href="first-agent-notebook/"><small>Notebook</small><b>See it work</b><span>The same cases, with the real answers. You decide if the work is right, and you can put your own model to work.</span></a></li>
<li><a href="first-agent-guide/"><small>Your agent</small><b>Build yours</b><span>A guide for your coding agent. It asks for your case, says when a simpler thing is enough, and you decide.</span></a></li>
</ol></nav>
<p class="ix-end">The lessons follow one example, an agent that looks for the cause of an alert in an online shop. It is only the example. Each lesson ends in another job, such as a travel agency, a clinic, or a school, and the challenge is about invoices. The answers are real. Most of them are from a large model of today, and a few from a small one that fails more. In each lesson there is a small program that you can run without a key. If words such as prompt or context are new for you, start with <a href="../level-1/">level 1</a>.</p>
</main><script src="../base/move.js?v={V}"></script><script src="../base/way.js?v={V}"></script><script type="module">
import hero from '../base/hero.js?v={V}';
const core = [.36, .32, .28, .36];
hero([[core], [core, [.18, .47, .18, .05], [.64, .47, .18, .05], [.475, .16, .05, .16], [.475, .68, .05, .16], [0, .4, .18, .2], [.82, .4, .18, .2], [.41, 0, .18, .16], [.41, .84, .18, .16]]], {{ shape: 1.3 }});
</script></body></html>
''')
print("written")
