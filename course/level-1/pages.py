"""The frame that all the pages of the level share: head, header, first screen, closing. python3 pages.py writes the index.html of the lessons from <lesson>/body.html."""
import pathlib
H = pathlib.Path(__file__).parent; V = 28   # add 1 after a change
HOME = "../../"   # the home page of the course
L1 = "why-it-invents/"   # lesson 1 has its own frame
L2 = "../../level-2/"   # level 2
LIST = [(L1, "Lesson 1", "Why AI makes things up"), ("prompts/", "Lesson 2", "Prompts"), ("context/", "Lesson 3", "Context"), ("formats/", "Lesson 4", "Formatted answers"), ("failures/", "Lesson 5", "When it fails"), ("challenge/", "Challenge", "One night in a hotel")]
PAGES = {  # title of the tab, size of the title, words of the first screen, what the drawing shows, scenes
    "prompts": ("Prompts: say what a good result is", '--h:19vw;--hs:23vw', 'The instructions that you write for a model.', "Prompts", 'If you do not say what a good result is, the model chooses for you. Then a person pays for it with time, or with a mistake.', 'Thousands of small spheres gather as a long page of text. Then the same spheres gather as three short lines.',
        'const long = [.94, .99, .9, .97, .6, .98, .93, .99, .88, .96, .42].map((w, i) => [0, i * .092, w, .046]);\nhero([long, [[0, .2, .78, .13], [0, .44, .6, .13], [0, .68, .9, .13]]], { shape: 1.35 });'),
    "context": ("Context: what should a model read?", "--h:19vw;--hs:23vw", "What a model has in front of it when it answers.", "Context", "Too little, and the cause is missing. Too much, and it can follow the wrong thing. You choose what goes in.", "Thousands of small spheres gather as a long column of lines. Then only four lines of the column stay.",
        "const w = [.9, .7, .96, .6, .85, .98, .74, .9, .66, .94, .8, .7, .97, .62], line = (i, t) => [0, i * .072, w[i], .036, t];\nhero([w.map((_, i) => line(i, 1)), [8, 9, 10, 11].map(i => line(i, 1))], { shape: 1.35 });"),
    "formats": ("Formatted answers: can a program use it?", "--h:11.4vw;--hs:17.4vw", "Turning what a model writes into data.", "Formatted<br>answers", "A program cannot press a button because of a nice paragraph. With a form, it can check each part, and stop what is wrong.", "Thousands of small spheres gather as a paragraph. Then they gather as a form with three boxes.",
        "const box = y => [[0, y, .3, .13], [.36, y, .64, .03], [.36, y + .2, .64, .03], [.36, y, .02, .23], [.98, y, .02, .23]];\nhero([[.96, .88, .99, .7, .94, .5].map((w, i) => [0, .05 + i * .16, w, .075]), [0, .37, .74].flatMap(box)], { shape: 1.35 });"),
    "failures": ("When it fails: try again, look, or tell a person?", "--h:13.4vw;--hs:15.4vw", "Something will go wrong. What does your system do then?", "When it fails", "Some failures give an error. Others look like a good answer. You decide what happens with each one, before it happens.", "Thousands of small spheres gather as a line that is broken. Then the line divides into three ways.",
        "hero([[[0, .46, .4, .08], [.62, .46, .38, .08]], [[0, .46, .4, .08], [.4, .08, .05, .84], [.45, .08, .55, .08], [.45, .46, .55, .08], [.45, .84, .55, .08]]], { shape: 1.6 });"),
    "challenge": ("Challenge: one night in a hotel", "--h:14.4vw;--hs:18.4vw", "Everything of level 1, in another job.", "Challenge", "An agent answers the guests of a hotel. You choose what it reads, how you ask, what is checked, and what happens when something fails.", "Thousands of small spheres gather as four separate blocks. Then the blocks join.",
        "hero([[[0, 0, .3, .36], [.7, .06, .3, .36], [.06, .64, .3, .36], [.64, .6, .3, .36]], [[.19, .06, .3, .43], [.51, .06, .3, .43], [.19, .51, .3, .43], [.51, .51, .3, .43]]], { shape: 1.45 });"),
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
    return '<nav class="go" aria-label="Lessons">' + go(at - 1) + (go(at + 1) if at + 1 < len(LIST) else f'<a href="{L2}"><small>Level 2</small>Your first agent</a>') + "</nav>"


NEED = {  # what each lesson needs from the others, and the way to its exercise
    "prompts": ("You need nothing from the other lessons. The alert is only an example: it works for any message.", "yours", "Write your instructions"),
    "context": ("From lesson 1, one idea: a model follows what it reads. The alert is only an example.", "day", "Move the window"),
    "formats": ("From lesson 2, one idea: what you do not say, the model chooses. The alert is only an example.", "gate", "Build the gate"),
    "failures": ("From lesson 4, one idea: code can check a form before a program uses it.", "desk", "Decide the first five"),
    "challenge": ("It uses the five lessons. You can start here, and go back to the one that you need.", "ch-1", "Start")}
for name, (title, size, what, h1, why, drawing, scenes) in PAGES.items():
    place = name + "/"; _, label, _ = next(x for x in LIST if x[0] == place)
    (H / name / "index.html").write_text(head(title, "../", "style.css") + f'''<header class="top"><a href="{HOME}">AI for Engineers</a><a class="at" href="../">Level 1<span>, {label.lower()}</span></a><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="{size}">
<canvas role="img" aria-label="{drawing}"></canvas>
<p class="what-is">{what}</p>
<div class="end"><h1>{h1}</h1><p class="why">{why}</p></div>
</section>
<p class="need"><span>{NEED[name][0]}</span> <a href="#{NEED[name][1]}">{NEED[name][2]}</a></p>
''' + (H / name / "body.html").read_text().rstrip().removesuffix("</div>") + nav(place) + f'''
</div>
</main><script src="data.js?v={V}"></script>{moving(name)}<script src="page.js?v={V}"></script><script type="module">
import hero from '../../base/hero.js?v={V}';
{scenes}
</script></body></html>
''')

SAYS = {"Lesson 1": "A model writes a likely word, also when it does not have the fact.", "Lesson 2": "The instructions. If you do not say what a good result is, the model chooses for you.", "Lesson 3": "What the model reads, and how much fits. The right lines, and not all the lines.", "Lesson 4": "A form that code can check. And why a correct form is not enough.", "Lesson 5": "It is busy, it is cut, it refuses, or it says that it is done. What does your program do?", "Challenge": "The five ideas together, in another job, with nine guests."}
(H / "index.html").write_text(head("Level 1: the model", "", "index.css") + '''<header class="top"><a href="../">AI for Engineers</a><span>Level 1</span><button type="button" id="theme" hidden></button></header>
<main>
<section class="hero" style="--h:13.6vw;--hs:18vw">
<canvas role="img" aria-label="Thousands of small spheres gather as five steps, one higher than the other."></canvas>
<p class="what-is">Level 1. What an agent has inside, before it is an agent.</p>
<div class="end"><h1>The model</h1><p class="why">Five short lessons and a challenge. At the end, you can write instructions for a model, choose what it reads, check its answer, and know what to do when it fails.</p></div>
</section>
<section class="way"><div class="mv" id="mv" data-level="1"><div class="mv-field"><canvas aria-hidden="true"></canvas></div></div></section>
<nav class="ix" aria-label="Level 1"><ol>
''' + "\n".join(f'<li><a href="{u}"><small>{n}</small><b>{t}</b><span>{SAYS[n]}</span></a></li>' for u, n, t in LIST) + '''
<li><a href="model-notebook/"><small>Notebook</small><b>See it work</b><span>The same answers, in code that you can run. You decide if you would use them, and then you try with your own model.</span></a></li>
<li><a href="model-guide/"><small>Your agent</small><b>Build yours</b><span>A guide for your coding agent. It begins with one real example of your task, and you decide.</span></a></li>
</ol></nav>
<p class="ix-end">The lessons follow one example, an agent that receives an alert: “Payments are failing.” In lesson 3, on another day, it is the refunds. It is only the example. Each lesson ends in another job, such as a clinic, a shop, a school, or a hotel. You can start with any of them. The answers are real, most of them from a small model, that fails more and shows it better. Each lesson also says what a large one of today did.</p>
</main><script src="../base/move.js?v=''' + str(V) + '''"></script><script src="../base/way.js?v=''' + str(V) + '''"></script><script type="module">
import hero from '../base/hero.js?v=''' + str(V) + '''';
const steps = [0, 1, 2, 3, 4].map(i => [i * .205, .8 - i * .19, .18, .2 + i * .19]);
hero([steps.map(([x, , w]) => [x, .88, w, .12]), steps], { shape: 1.5 });
</script></body></html>
''')
print("written")
