"""The frame that all the pages of level 3 share: head, header, first screen, closing. python3 pages.py writes the index.html of each lesson from <lesson>/body.html."""
import html, pathlib
H = pathlib.Path(__file__).parent; V = "27"
HOME = "../../"   # the home page of the course
LIST = [("harness/", "Lesson 10", "Anatomy of a harness"), ("permissions/", "Lesson 11", "Permissions and sandboxes"), ("memory/", "Lesson 12", "Long context and memory"), ("instructions/", "Lesson 13", "Instructions and skills"), ("recovery/", "Lesson 14", "Long tasks and recovery"), ("person/", "Lesson 15", "Person and agent"), ("own/", "Lesson 16", "Ready-made, or your own?"), ("scholarship/", "Challenge", "Before nine")]
box = lambda x, y, w=.16, h=.2: [x, y, w, h]
PAGES = {  # title of the tab, size of the title, words of the first screen, title, why it matters, what the drawing shows, scenes
    "harness": ("Anatomy of a harness: who did what?", "--h:15vw;--hs:21vw", "Everything around the model that lets it work.", "The harness", "A model only writes. Something else runs its requests, stops them, saves them, and checks the end. If you cannot name that part, you cannot repair it.", "Thousands of small spheres gather as one block. Then six smaller blocks appear around it.",
        "hero([[[.36, .34, .28, .32]], [[.4, .38, .2, .24], [0, 0, .24, .2], [.38, 0, .24, .2], [.76, 0, .24, .2], [0, .8, .24, .2], [.38, .8, .24, .2], [.76, .8, .24, .2]]], { shape: 1.4 });"),
    "permissions": ("Permissions and sandboxes: what can it do on its worst day?", "--h:12.2vw;--hs:14vw", "What an agent can do, whatever it was told.", "Permissions", "One day the model will be wrong. What stops the action then is not a sentence. It is a wall, or a key that does not open the door.", "Thousands of small spheres gather as a wall with a hole. Then the hole closes, and a small door stays in another place.",
        "hero([[[.44, 0, .12, .34], [.44, .62, .12, .38], [0, .42, .8, .1, .5]], [[.44, 0, .12, 1], [0, .42, .36, .1, .5]]], { shape: 1.3 });"),
    "memory": ("Long context and memory: what does an agent keep?", "--h:18vw;--hs:22vw", "What an agent still knows after hours of work, or another day.", "Memory", "It cannot read everything at one time, so something is left out. It does not notice what is missing. You have to decide what must stay.", "Thousands of small spheres gather as a long column of lines, and one of them is thick. Then a few lines stay, and the thick one is not there.",
        "const w = [.9, .7, .96, .6, .85, .98, .74, .9, .66, .94, .8];\nhero([w.map((k, i) => [0, i * .092, k, i === 2 ? .07 : .034]), [[0, .3, .9, .06], [0, .44, .7, .06], [0, .58, .8, .06]]], { shape: 1.35 });"),
    "instructions": ("Instructions and skills: write it once, and keep it true", "--h:12.4vw;--hs:14.4vw", "How your team works, written once for the agent.", "Instructions", "The agent reads the file again in each task. Also the line that stopped being true a month ago. It can follow that one too.", "Thousands of small spheres gather as a page of text. Then one line leaves the page.",
        "const page = [.9, .7, .95, .6, .85, .75];\nhero([page.map((k, i) => [0, i * .16, k * .7, .07]), [...page.map((k, i) => [0, i * .16, i === 3 ? .02 : k * .7, .07]), [.6, .44, .4, .12]]], { shape: 1.4 });"),
    "recovery": ("Long tasks and recovery: what runs again?", "--h:14vw;--hs:18vw", "A job that takes hours will stop in the middle some day.", "Recovery", "When it starts again, it does not continue from the same line. Something can run a second time. You decide what.", "Thousands of small spheres gather as a line that is cut. Then a second line starts further back than the cut.",
        "hero([[[0, .3, .56, .12], [.7, .3, .3, .12, .3]], [[0, .3, .56, .12], [.34, .6, .66, .12]]], { shape: 1.7 });"),
    "person": ("Person and agent: what is a yes worth?", "--h:10.4vw;--hs:14vw", "When an agent asks, stops, listens, and gives the work back.", "Person<br>and agent", "A person says yes to a request that looks right. A yes is worth only what that person could see, and could still change.", "Thousands of small spheres gather as two blocks with a space between them. Then a bridge joins them.",
        "hero([[[0, .2, .28, .6], [.72, .2, .28, .6]], [[0, .2, .28, .6], [.72, .2, .28, .6], [.28, .42, .44, .14]]], { shape: 1.6 });"),
    "own": ("Use a ready-made harness, or build your own?", "--h:11vw;--hs:15vw", "Who looks after everything that is around the model?", "Ready-made,<br>or your own?", "Claude Code, Codex, Kiro, LangGraph, Strands, or from zero: with each one, other people look after the permissions, the saved work, and the errors of next year.", "Thousands of small spheres gather as one large block. Then the block opens in many small ones.",
        "const g = [];\nfor (let y = 0; y < 3; y++) for (let x = 0; x < 4; x++) g.push([x * .26, y * .36, .2, .26]);\nhero([[[.1, .06, .8, .88]], g], { shape: 1.4 });"),
    "scholarship": ("Challenge: before nine", "--h:12vw;--hs:16vw", "Everything of level 3, in one night of work.", "Before nine", "An agent reviews 24 applications for a scholarship while everybody sleeps. You design what surrounds it. In the morning, one person has time for six decisions.", "Thousands of small spheres gather as 24 small blocks. Then six of them stay apart.",
        "const all = [];\nfor (let y = 0; y < 4; y++) for (let x = 0; x < 6; x++) all.push([x * .17, y * .26, .12, .17]);\nhero([all, all.map(([x, y, w, h], i) => i % 6 === 5 && i < 24 ? [x + .06, y, w, h] : [x * .92, y, w, h])], { shape: 1.45 });"),
}
NEED = {  # what each lesson needs from the others, and the way to its exercise
    "harness": ("You need one idea: a model asks for a tool, the code runs it, and the model reads the result. The alert is only an example.", "off", "Turn off one part"),
    "permissions": ("You need nothing from the other lessons. The alert is only an example: it works for any agent that acts.", "walls", "Choose a wall"),
    "memory": ("You need one idea: a model knows only what it reads in that moment. The investigation is only an example.", "case", "See the diagram"),
    "instructions": ("You need nothing from the other lessons. The payments are only an example.", "place", "Put eight sentences in their place"),
    "recovery": ("You need one idea: a request that is sent twice can act twice. The alert is only an example.", "plug", "See the diagram"),
    "person": ("You need nothing from the other lessons. The alert is only an example: it works wherever a person approves.", "quick", "Approve twelve requests"),
    "own": ("It is easier after the other lessons of the level, because each one is a part that somebody must look after.", "five", "Answer five questions"),
    "scholarship": ("It uses the ideas of the level. You can start here, and go back to the lesson that you need.", "night", "Start the night")}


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
    at = [p for p, _, _ in LIST].index(place); go = lambda i: f'<a href="../{LIST[i][0]}"><small>{LIST[i][1]}</small>{LIST[i][2]}</a>'; level = '<a href="../"><small>Level 3</small>All the lessons</a>'
    return '<nav class="go" aria-label="Lessons">' + (go(at - 1) if at else level) + (go(at + 1) if at + 1 < len(LIST) else level) + "</nav>"


for name, (title, size, what, h1, why, drawing, scenes) in PAGES.items():
    if not (H / name / "body.html").exists(): print("not built yet:", name); continue
    place = name + "/"; _, label, _ = next(x for x in LIST if x[0] == place); extra = "".join(f'<script src="{f}?v={V}"></script>' for f in ("data.js", "night.js") if (H / name / f).exists())
    (H / name / "index.html").write_text(head(title, "../", "style.css") + f'''<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level 3<span>, {label.lower()}</span></a><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="{size}">
<canvas role="img" aria-label="{drawing}"></canvas>
<p class="what-is">{what}</p>
<div class="end"><h1>{h1}</h1><p class="why">{why}</p></div>
</section>
<p class="need"><span>{NEED[name][0]}</span> <a href="#{NEED[name][1]}">{NEED[name][2]}</a></p>
''' + (H / name / "body.html").read_text().replace("@@HARNESS@@", html.escape((H / "harness/harness.py").read_text(), quote=False).rstrip()).rstrip().removesuffix("</div>") + nav(place) + f'''
</div>
</main><script src="../../base/kit.js?v={V}"></script>{extra}{moving(name)}<script src="page.js?v={V}"></script><script type="module">
import hero from '../../base/hero.js?v={V}';
{scenes}
</script></body></html>
''')

SAYS = {"Lesson 10": "The model writes a request. Who did all the rest?", "Lesson 11": "Nine ways to write the same action, and the wall that stops the nine.", "Lesson 12": "You have six lines for the agent that continues. Which ones?", "Lesson 13": "What the agent reads each time, what it opens when needed, and what must not be a sentence.", "Lesson 14": "It stopped after the yes and before the repair. What happens when it starts again?", "Lesson 15": "Twelve requests against the clock. Which one would you not have approved?", "Lesson 16": "Five questions to choose, and the parts that nobody mentions.", "Challenge": "24 applications, one night, and a person with time for six decisions."}
(H / "index.html").write_text(head("Level 3: the harness", "", "index.css") + '''<header class="top"><a href="../">AI for Engineers</a><span>Level 3</span><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="--h:15vw;--hs:21vw">
<canvas role="img" aria-label="Thousands of small spheres gather as one block. Then a frame closes around it."></canvas>
<p class="what-is">Level 3. The model proposes. Something else decides what can happen.</p>
<div class="end"><h1>The harness</h1><p class="why">Seven lessons and a challenge. At the end, you can say what an agent may do, what it remembers, how it continues after a stop, and when it asks a person.</p></div>
</section>
<section class="way"><div class="mv" id="mv" data-level="3"><div class="mv-field"><canvas aria-hidden="true"></canvas></div></div></section>
<nav class="ix" aria-label="Level 3"><ol>
''' + "\n".join(f'<li><a href="{u}"><small>{n}</small><b>{t}</b><span>{SAYS[n]}</span></a></li>' for u, n, t in LIST) + '''
<li><a href="harness-notebook/"><small>Notebook</small><b>See it work</b><span>A harness with six parts. You turn them off one at a time, and see what gets through.</span></a></li>
<li><a href="harness-guide/"><small>Your agent</small><b>Build yours</b><span>A guide for your coding agent. It looks at what your agent can really do today, and you decide what changes.</span></a></li>
</ol></nav>
<p class="ix-end">The lessons follow one example, an agent that receives an alert about payments. It is only the example. Each lesson ends in another job, such as a supermarket, a magazine, or a clinic. You can start with any of them, and there are two good places to rest: after lesson 11, when you know what the agent can do, and after lesson 13, when you know what it knows. Some results come from a small program in the place of the model or the person, and the page says it.</p>
</main><script src="../base/move.js?v=''' + V + '''"></script><script src="../base/way.js?v=''' + V + '''"></script><script type="module">
import hero from '../base/hero.js?v=''' + V + '''';
const core = [.36, .34, .28, .32];
hero([[core], [core, [0, 0, 1, .09], [0, .91, 1, .09], [0, 0, .065, 1], [.935, 0, .065, 1]]], { shape: 1.4 });
</script></body></html>
''')
print("written")
