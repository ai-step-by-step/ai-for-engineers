# The course

Six levels and 26 lessons about AI agents, from the model to production, with a challenge for each level. They are web pages with exercises, so GitHub shows only their code.

**To see it,** open https://ai-step-by-step.github.io/ai-for-engineers/. To see your own changes, run `python3 site/serve.py` in the folder of the repository, and open http://127.0.0.1:8000/. It needs Python 3.12 or later. The first time, run `python3 -m pip install -r site/requirements.txt` before.

## What is inside

| Place | What it has |
| --- | --- |
| `index.html`, `home/` | The first page. `home/list.py` writes its list of pages |
| `level-1/` to `level-6/` | One folder for each lesson and challenge |
| `level-1/why-it-invents/`, `level-4/extraction/` | Lesson 1, and the practice of lesson 18. Each one has its own frame |
| `level-6/closing/` | The end of the course |
| `books.py` | Writes the pages of the notebooks and the guides for agents, from [levels/](../levels/) |
| `base/` | What the pages share: colors, type, drawings, moving diagrams, and the line above with the button to go up (`top.js`). `base/vendor/` has three.js (MIT) and Gabarito (SIL Open Font License), with their licenses |
| `es/` | The Spanish of each page. `es/translate.py` writes the Spanish pages when the site is built |

In a lesson, `body.html` is the text, `page.js` the exercises, `flow.js` the moving diagram, `data.js` the recorded answers, and `style.css` its own style. `piece.py` is the small program that the page shows.

## Change a lesson

1. Change its `body.html`, or its scripts. Do not change `index.html` by hand, except in the first page and in the two lessons with their own frame.
2. Run the program of its level, such as `python3 course/level-3/pages.py`. It writes the pages. Change `V` in that file, so that browsers do not keep the old scripts. If you changed `base/`, use the same new number in the six levels, higher than all the ones before: they share the addresses of `base/`.
3. After a change in the notebook or the guide of a level, which are in [levels/](../levels/), run `python3 course/books.py`.
4. Check it: `python3 -m unittest discover site`, and in a browser, `python3 course/check.py`, which needs Playwright and Chrome.

## The Spanish pages

The pages, drawings, and exercises are written once, in English. For each page, a file in `es/`, such as `es/level-1/prompts.json`, has its texts in both languages. `site/build.py` joins them and writes the Spanish pages in `es/`. A page without its file stays only in English.

- After a change in an English text, `python3 course/es/translate.py level-1/prompts` lists the texts that have no Spanish. The site is not built until they have it.
- `text` has each English text and its Spanish. `same` lists what does not change, such as names. `code` changes a line of a script, for example a check that looks for a word.
- The words that a style writes, in `content`, are translated too. A picture with the same name next to the file of texts, such as `es/level-4/extraction/table.png`, takes the place of the English one.
- The recorded answers are translated, and each page says so. The numbers are the ones of the original answers.

## The installed app

The site can be installed on a phone or a computer: in Safari on an iPhone, with Share and Add to Home Screen; in Chrome, from its menu. It needs an `https://` address, or the local one of `site/serve.py`. The app saves the course and the guides, to read them without a connection. A normal visit saves nothing. Notebooks and the files of the repository still need a connection.

- **A new version needs no extra step.** `site/build.py` writes in `sw.js` a mark of the content of each file. When the new site is published, an open app downloads only the files that are different, and shows a message with a button to change to the new version. If the reader does nothing, it changes after they close the app.
- `site/offline.py` writes the list and the tags of each page, `site/sw.js` saves the files, `site/app.js` shows the messages, and `site/icons/make.py` draws the picture.
- To check it: `python3 course/check_app.py`, which needs Playwright and Chrome.

## The picture of a shared link

When someone shares a link, WhatsApp, LinkedIn, and others show a picture in the language of the page. `site/share.py` writes its tags in every page when the site is built. After a change in the drawing or the sentence of the first page, run `python3 site/share/make.py`, which needs Playwright and Chrome.

## The links to GitHub

`site/repository.py` puts the links to the repository and to the organization at the end of every page, and at the top of the first page, when the site is built. Their style is in `site/repository.css`. The pages in this folder do not have them.

## What is real

The companies, the people, and the systems are invented. The answers of the models and agents are recorded, and each page says which model wrote them and what was not tested. The programs that recorded them are not in this repository.
