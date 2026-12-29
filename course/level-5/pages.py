"""The frame that all the pages of the level share: head, header, first screen, closing. python3 pages.py writes the index.html of the lessons from <lesson>/body.html."""
import json, pathlib
H = pathlib.Path(__file__).parent; V = 27   # add 1 after a change
HOME = "../../"   # the home page of the course
LIST = [("review/", "Lesson 20", "Guide and review an agent"), ("plan/", "Lesson 21", "Plan the work"), ("several/", "Lesson 22", "Several agents"), ("fund/", "Challenge", "The money of the neighbours")]
PAGES = {  # title of the tab, size of the title, words of the first screen, what the drawing shows, scenes
    "review": ("Review: do you accept the work of an agent?", "--h:17vw;--hs:23vw", "An agent does a long job. You say if it is good.", "Review", "Its report sounds sure, and its tests are green. That is not enough to touch real money. You can find what is wrong without reading each line.", "Thousands of small spheres gather as a list of equal lines. Then one of the lines moves out of its place.",
        "const row = (i, x = 0) => [x, i * .17, .82, .09];\nhero([[0, 1, 2, 3, 4, 5].map(i => row(i)), [0, 1, 2, 3, 4, 5].map(i => row(i, i === 3 ? .18 : 0))], { shape: 1.5 });"),
    "plan": ("Plan: what goes first, and what can wait?", "--h:21vw;--hs:30vw", "A long job has parts, and an order.", "Plan", "In the wrong order, a good step does harm. A plan shows the order to a person, before something that you cannot undo.", "Thousands of small spheres gather as bars, one after another. Then some of the bars start at the same time.",
        "const bar = ([x, w], i) => [x, i * .2, w, .13];\nhero([[[0, .16], [.16, .22], [.38, .2], [.58, .26], [.84, .16]].map(bar), [[0, .16], [0, .22], [.22, .2], [.22, .26], [.48, .16]].map(bar)], { shape: 1.7 });"),
    "several": ("Several agents: what does the second one bring?", "--h:12.4vw;--hs:17.4vw", "Sometimes one agent is enough. Sometimes not.", "Several<br>agents", "Each agent more has a cost, and it knows only what you give it. Before you add one, say what it brings.", "Thousands of small spheres gather as one large square. Then the square divides into three.",
        "hero([[[.2, .08, .6, .84]], [[.34, 0, .32, .4], [0, .58, .32, .4], [.68, .58, .32, .4]]], { shape: 1.45 });"),
    "fund": ("Challenge: the money of the neighbours", "--h:14.4vw;--hs:18.4vw", "Everything of level 5, in another job.", "Challenge", "24 letters ask for money, and there is not enough for all. You divide the work, review what comes back, and decide what waits.", "Thousands of small spheres gather as many small letters. Then some of them gather in one block.",
        "const small = Array.from({ length: 24 }, (_, i) => [(i % 6) * .172, Math.floor(i / 6) * .26, .13, .16]);\nhero([small, [[.2, .1, .6, .34], ...small.slice(12)]], { shape: 1.6 });"),
}


def moving(name):
    """The scripts of the moving diagrams of one lesson: base/move.js, and then its own files"""
    own = [f for f in ("flow-data.js", "fill.js", "flow.js") if (H / name / f).exists()]
    return "".join(f'<script src="{f}?v={V}"></script>' for f in (["../../base/move.js"] + own if own else []))


def head(title, up, css):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><link rel="stylesheet" href="{up}../base/tokens.css?v={V}"><link rel="stylesheet" href="{up}../base/style.css?v={V}"><link rel="stylesheet" href="{css}?v={V}"><link rel="stylesheet" href="{up}../base/top.css?v={V}"><script src="{up}../base/theme.js?v={V}"></script><script src="{up}../base/top.js?v={V}"></script><script type="importmap">{{"imports":{{"three":"{up}../base/vendor/three.module.min.js"}}}}</script></head><body>
'''


def nav(place):
    at = [p for p, _, _ in LIST].index(place); go = lambda i: f'<a href="{LIST[i][0] if LIST[i][0].startswith("http") else "../" + LIST[i][0]}"><small>{LIST[i][1]}</small>{LIST[i][2]}</a>'
    return '<nav class="go" aria-label="Lessons">' + (go(at - 1) if at else '<a href="../"><small>Level 5</small>All the lessons</a>') + (go(at + 1) if at + 1 < len(LIST) else '<a href="../"><small>Level 5</small>All the lessons</a>') + "</nav>"


NEED = {  # what each lesson needs from the others, and the way to its exercise
    "review": ("You need nothing from the other lessons, and you do not have to program. The shop is only an example.", "yours", "Decide in a clinic"),
    "plan": ("It uses the shop of lesson 20: a bank refused some cards, and they have to be charged again.", "trip", "Repair the plan of a school"),
    "several": ("You need nothing from the other lessons. The five jobs are examples.", "jobs", "Decide in four jobs"),
    "fund": ("It uses the three lessons. You can start here, and go back to the one that you need.", "ch-1", "Start")}
SOURCES = json.loads((H / "sources.json").read_text())   # the sentences with published numbers, and their sources
for name, (title, size, what, h1, why, drawing, scenes) in PAGES.items():
    place = name + "/"; _, label, _ = next(x for x in LIST if x[0] == place)
    (H / name / "index.html").write_text(head(title, "../", "style.css") + f'''<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level 5<span>, {label.lower()}</span></a><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="{size}">
<canvas role="img" aria-label="{drawing}"></canvas>
<p class="what-is">{what}</p>
<div class="end"><h1>{h1}</h1><p class="why">{why}</p></div>
</section>
<p class="need"><span>{NEED[name][0]}</span> <a href="#{NEED[name][1]}">{NEED[name][2]}</a></p>
''' + (H / name / "body.html").read_text().rstrip().removesuffix("</div>").replace("<!--published-->", SOURCES[name]["text"]).replace("<!--sources-->", SOURCES[name]["links"]) + nav(place) + f'''
</div>
</main>{'' if name == 'plan' else f'<script src="data.js?v={V}"></script>'}{f'<script src="sim.js?v={V}"></script>' if name == 'plan' else ''}{moving(name)}<script src="page.js?v={V}"></script><script type="module">
import hero from '../../base/hero.js?v={V}';
{scenes}
</script></body></html>
''')

SAYS = {"Lesson 20": "Its tests are green and its report sounds sure. What do you look at before you say yes?", "Lesson 21": "What needs what, what can go at the same time, and where a person has to look.", "Lesson 22": "When a second agent helps, when it only costs more, and when it does harm.", "Challenge": "The three ideas together: 24 letters, and one bag of money."}
(H / "index.html").write_text(head("Level 5: complex tasks", "", "index.css") + '''<header class="top"><a href="../">AI for Engineers</a><span>Level 5</span><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="--h:12.6vw;--hs:17.6vw">
<canvas role="img" aria-label="Thousands of small spheres gather as one long bar. Then the bar divides into parts that go at the same time."></canvas>
<p class="what-is">Level 5. You give an agent a long job, and not a question.</p>
<div class="end"><h1>Complex<br>tasks</h1><p class="why">Three lessons and a challenge. At the end, you can say what must be true when the work ends, put its parts in order, know if you need more than one agent, and find what is wrong before it does harm.</p></div>
</section>
<section class="way"><div class="mv" id="mv" data-level="5"><div class="mv-field"><canvas aria-hidden="true"></canvas></div></div></section>
<nav class="ix" aria-label="Level 5"><ol>
''' + "\n".join(f'<li><a href="{u}"><small>{n}</small><b>{t}</b><span>{SAYS[n]}</span></a></li>' for u, n, t in LIST) + '''
<li><a href="complex-notebook/"><small>Notebook</small><b>See it work</b><span>You say what must be true at the end, and you look for it in a program, a plan, and the work of your own model.</span></a></li>
<li><a href="complex-guide/"><small>Your agent</small><b>Build yours</b><span>A guide for your coding agent. It writes with you how the work must end, and it brings you proofs.</span></a></li>
</ol></nav>
<p class="ix-end">The lessons start with a shop that has a problem with its payments. It is only the example. Each one ends in another job: a clinic, a school, a restaurant, or a neighbourhood. You do not have to program. The answers of the agents are real, and the shop is invented. Each lesson says which model it was, and how many times we tried.</p>
</main><script src="../base/move.js?v=''' + str(V) + '''"></script><script src="../base/way.js?v=''' + str(V) + '''"></script><script type="module">
import hero from '../base/hero.js?v=''' + str(V) + '''';
hero([[[0, .42, 1, .16]], [[0, .42, .3, .16], [.38, .1, .28, .16], [.38, .42, .28, .16], [.38, .74, .28, .16], [.74, .42, .26, .16]]], { shape: 2 });
</script></body></html>
''')
print("written")
