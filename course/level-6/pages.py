"""The frame that the pages of level 6 share: head, header, first screen, closing. python3 pages.py writes each index.html from <page>/body.html."""
import pathlib
H = pathlib.Path(__file__).parent
HOME = "../../"  # the home page of the course
V = 28  # add 1 after a change
LIST = [("trace/", "Lesson 23", "Trace a failure"), ("changes/", "Lesson 24", "Tests on every change"), ("model/", "Lesson 25", "Which model, cost, and load"), ("versions/", "Lesson 26", "Versions and rollback"), ("travel/", "Challenge", "The wrong date"), ("closing/", "The end", "The complete system")]
PAGES = {  # title of the tab, size of the title, words of the first screen, h1, why, what the drawing shows, scenes
    "trace": ("Trace a failure: where did it begin?", "--h:13vw;--hs:18vw", "The record of each step that an agent took.", "Trace<br>a failure", "The last step shows you the failure. It may have begun in an earlier one. Without a record of the steps, you can repair the wrong thing.",
        "Thousands of small spheres gather as a line of seven steps. Then one of the first steps falls out of the line.",
        "const step = (i, y = .42) => [i * .147, y, .115, .16];\nhero([[0, 1, 2, 3, 4, 5, 6].map(i => step(i)), [0, 1, 3, 4, 5, 6].map(i => step(i)).concat([step(2, .8)])], { shape: 1.9 });"),
    "changes": ("Tests on every change: what did it break?", "--h:11vw;--hs:17vw", "The same cases, before and after you change something.", "Tests on<br>every change", "A new sentence in the instructions can repair one case and break another. You find out before your users, or after them.",
        "Thousands of small spheres gather as a grid of twenty squares. Then three squares are missing.",
        "const all = [...Array(20).keys()], box = i => [(i % 5) * .205, Math.floor(i / 5) * .26, .17, .2];\nhero([all.map(box), all.filter(i => ![3, 11, 17].includes(i)).map(box)], { shape: 1.35 });"),
    "model": ("Which model, cost, and load?", "--h:12.4vw;--hs:18vw", "The model that is enough for your job, and what it uses.", "Which<br>model?", "The best one of a public list can be too much for your job, or fail in it. You choose with your own cases, and you know what falls first.",
        "Thousands of small spheres gather as one very large block. Then they gather as three blocks of different sizes.",
        "hero([[[.1, .05, .8, .9]], [[0, .7, .2, .25], [.28, .4, .27, .55], [.63, .05, .37, .9]]], { shape: 1.4 });"),
    "versions": ("Versions and rollback: go back to what?", "--h:12.4vw;--hs:17vw", "Knowing what was running, and being able to put it back.", "Versions<br>and rollback", "An agent is its instructions, its model, and its tools, together. If you put back only one of them, you can get a system that nobody tested.",
        "Thousands of small spheres gather as three bars, one under the other. Then the bar of the middle moves, and does not fit.",
        "hero([[[.1, .06, .8, .24], [.1, .38, .8, .24], [.1, .7, .8, .24]], [[.1, .06, .8, .24], [.32, .38, .68, .24], [.1, .7, .8, .24]]], { shape: 1.6 });"),
    "travel": ("Challenge: the wrong date", "--h:14.4vw;--hs:18.4vw", "What you learned in level 6, in another job.", "Challenge", "The agent of a travel agency works well for weeks. Then a family misses its flight. Find out why, and decide what to put back.",
        "Thousands of small spheres gather as a calendar. Then one day of the calendar is out of its place.",
        "const day = i => [(i % 7) * .146, Math.floor(i / 7) * .26, .115, .19], d = [...Array(28).keys()];\nhero([d.map(day), d.filter(i => i !== 16).map(day).concat([[.6, 1.06, .115, .19]])], { shape: 1.6 });"),
    "closing": ("The complete system", "--h:11.6vw;--hs:17vw", "The mission of the first page, seen from inside.", "The complete<br>system", "You saw an agent receive an alert, look, test, and wait for a person. Now you can name each part, and say who decides in it.",
        "Thousands of small spheres gather as separate blocks. Then lines join the blocks.",
        "const b = [[0, .38, .2, .24], [.3, .06, .2, .24], [.3, .7, .2, .24], [.8, .38, .2, .24]];\nhero([b, b.concat([[.2, .49, .6, .02], [.39, .3, .02, .4]])], { shape: 1.7 });"),
}
NEED = {  # what each page needs from the others, and the way to its exercise
    "trace": ("You need one idea: an agent works in steps. It asks for a tool, reads the result, and decides again. The alert is only an example.", "nights", "Open the three nights"),
    "changes": ("You need one idea: a case is a situation with its right ending, written before the test. The alert is only an example.", "gate", "Decide if it goes live"),
    "model": ("You need one idea: a token is a piece of text, and a model reads and writes in tokens. The alert is only an example.", "choose", "Compare the models"),
    "versions": ("You need nothing from the other lessons. The alert is only an example.", "sets", "Put the pieces back"),
    "travel": ("It uses the ideas of the level. You can start here, and go back to the one that you need.", "ch-1", "Start"),
    "closing": ("It gathers the whole course. The alert is only the example.", "parts", "Name the parts")}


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
    at = [p for p, _, _ in LIST].index(place); go = lambda i: f'<a href="../{LIST[i][0]}"><small>{LIST[i][1]}</small>{LIST[i][2]}</a>'; index = '<a href="../"><small>Level 6</small>All the lessons</a>'
    return '<nav class="go" aria-label="Lessons">' + (go(at - 1) if at else index) + (go(at + 1) if at + 1 < len(LIST) else index) + "</nav>"


for name, (title, size, what, h1, why, drawing, scenes) in PAGES.items():
    if not (H / name / "body.html").exists(): continue
    label = next(l for p, l, _ in LIST if p == name + "/"); need, to, call = NEED[name]
    (H / name / "index.html").write_text(head(title, "../", "style.css") + f'''<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level 6<span>, {label.lower()}</span></a><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="{size}">
<canvas role="img" aria-label="{drawing}"></canvas>
<p class="what-is">{what}</p>
<div class="end"><h1>{h1}</h1><p class="why">{why}</p></div>
</section>
<p class="need"><span>{need}</span> <a href="#{to}">{call}</a></p>
''' + (H / name / "body.html").read_text().rstrip().removesuffix("</div>") + nav(name + "/") + f'''
</div>
</main><script src="data.js?v={V}"></script>{moving(name)}<script src="page.js?v={V}"></script><script type="module">
import hero from '../../base/hero.js?v={V}';
for (const ask of document.querySelectorAll('.ask')) if (!ask.nextElementSibling?.matches('.btn')) {{ const b = document.createElement('button'), s = document.createElement('span'); b.type = 'button'; b.className = 'btn ask-copy'; b.textContent = 'Copy the text'; s.setAttribute('role', 'status'); ask.after(b, ' ', s); b.onclick = async () => {{ try {{ await navigator.clipboard.writeText([...ask.children].map(p => p.textContent).join('\\n\\n').replace(/^“|”$/g, '')); s.textContent = 'Copied.'; }} catch {{ s.textContent = 'Select the text to copy it.'; }} }}; }}
{scenes}
</script></body></html>
''')

SAYS = {"Lesson 23": "The step where you see the failure, and the step where it began.", "Lesson 24": "The same cases before each change. And why a good total can hide a bad surprise.", "Lesson 25": "Your cases, the tokens of a finished job, and what falls first when everything arrives at once.", "Lesson 26": "What was running that day, what to put back, and what stays done.", "Challenge": "Three ideas of the level together, in a travel agency.", "The end": "The mission of the first page, with the name of each part."}
(H / "index.html").write_text(head("Level 6: production", "", "index.css") + f'''<header class="top"><a href="../">AI for Engineers</a><span>Level 6</span><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="--h:13vw;--hs:17.4vw">
<canvas role="img" aria-label="Thousands of small spheres gather as a line that goes round and comes back to its start."></canvas>
<p class="what-is">Level 6. When other people depend on your agent.</p>
<div class="end"><h1>Production</h1><p class="why">Four lessons, a challenge, and the end of the course. You learn to find what went wrong, to change the agent without breaking it, to choose its model, and to go back.</p></div>
</section>
<section class="way"><div class="mv" id="mv" data-level="6"><div class="mv-field"><canvas aria-hidden="true"></canvas></div></div></section>
<nav class="ix" aria-label="Level 6"><ol>
''' + "\n".join(f'<li><a href="{u}"><small>{n}</small><b>{t}</b><span>{SAYS[n]}</span></a></li>' for u, n, t in LIST) + '''
<li><a href="production-notebook/"><small>Notebook</small><b>See it work</b><span>You find where a failure began, write a rule, and see if your own model passes it.</span></a></li>
<li><a href="production-guide/"><small>Your agent</small><b>Build yours</b><span>A guide for your coding agent. It starts with one real run, and it leaves a record, cases, and a way back.</span></a></li>
</ol></nav>
<p class="ix-end">The lessons follow one example: an agent that attends alerts at night, in an invented shop. It is only the example. Each lesson ends in another job, and you can start with any of them. The answers of the agents are real. Most come from a model that is small enough for our computer. It fails more, and shows it better. Each lesson says what a large one of today did.</p>
</main><script src="../base/move.js?v=''' + str(V) + '''"></script><script src="../base/way.js?v=''' + str(V) + '''"></script><script type="module">
import hero from '../base/hero.js?v=''' + str(V) + '''';
const ring = [[.08, .1, .84, .14], [.78, .1, .14, .8], [.08, .76, .84, .14], [.08, .1, .14, .8]];
hero([[[.08, .43, .84, .14]], ring], { shape: 1.4 });
</script></body></html>
''')
print("written")
