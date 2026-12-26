# The course

Six levels and 26 lessons about AI agents, from the model to production, with a challenge for each level. They are web pages with exercises, so GitHub shows only their code.

**To see it,** run `python3 site/serve.py` in the folder of the repository, and open http://127.0.0.1:8000/. It needs Python 3.12 or later. The first time, run `python3 -m pip install -r site/requirements.txt` before.

## What is inside

| Place | What it has |
| --- | --- |
| `index.html`, `home/` | The first page. `home/list.py` writes its list of pages |
| `level-1/` to `level-6/` | One folder for each lesson and challenge |
| `level-1/why-it-invents/`, `level-4/extraction/` | Lesson 1, and the practice of lesson 18. Each one has its own frame |
| `level-6/closing/` | The end of the course |
| `base/` | What the pages share: colors, type, drawings, and moving diagrams. `base/vendor/` has three.js (MIT) and Gabarito (SIL Open Font License), with their licenses |

In a lesson, `body.html` is the text, `page.js` the exercises, `flow.js` the moving diagram, `data.js` the recorded answers, and `style.css` its own style. `piece.py` is the small program that the page shows.

## Change a lesson

1. Change its `body.html`, or its scripts. Do not change `index.html` by hand, except in the first page and in the two lessons with their own frame.
2. Run the program of its level, such as `python3 course/level-3/pages.py`. It writes the pages. Add 1 to `V` in that file, so that browsers do not keep the old scripts.
3. After a change in [the notebook or the guide of level 2](../levels/your-first-agent/README.md), run `python3 course/level-2/books.py`.
4. Check it: `python3 -m unittest discover site`, and in a browser, `python3 course/check.py`, which needs Playwright and Chrome.

## What is real

The companies, the people, and the systems are invented. The answers of the models and agents are recorded, and each page says which model wrote them and what was not tested. The programs that recorded them are not in this repository.
