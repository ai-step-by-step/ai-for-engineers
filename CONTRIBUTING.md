# Contributing Guide

Thank you for helping build this handbook!

## Ways to contribute

- Propose a topic, or write about one you know well.
- Propose a reference architecture or a case study.
- Improve existing content: fix errors, broken links, or outdated information.

## Workflow

1. Open an *issue* describing what you want to contribute.
2. Fork the repo and create a branch: `add-rag-chunking`.
3. For new content, use the matching template from [`templates/`](templates/).
4. Open a Pull Request.

## Where content goes

Folders follow the type of content. The topic area goes in the `area` field at the top of the page, not in the folder name.

| Folder | Holds |
| --- | --- |
| `concepts/` | Explanations of one idea |
| `decisions/` | Guides that help choose between alternatives |
| `architectures/` | Reference architectures, one folder each |
| `course/` | The lessons of the course, as web pages. [How they are made](course/README.md) |

Add an `AGENTS.md` next to a page only when there is something to build or run, as in [RAG](architectures/rag/AGENTS.md). It holds the steps and checks, and links to the page for the explanation.

Use lowercase file names with hyphens, without numbers. Keep images in an `assets/` folder next to the page that uses them.

## Web pages

`site/build.py` turns the guides listed in its `GUIDES` into web pages with the design of the course: `course/base/`. One template writes the top, the first screen, and the end of all of them, so do not add them by hand. The first page of the guides, `guides.html`, comes from `site/home.md`, and the program writes its list of pages. It names only topics that have web pages.

Each page has, in this order:

1. The first screen: a drawing of spheres that shows the idea, one sentence that says what it is, the title, and why it matters. Its words and its drawing are in `site/openings.py`.
2. The question of the page, and a **moving diagram** near the beginning. In the Markdown, `<!-- moves -->` or the first drawing says where it goes. Its file is `site/simulators/<guide>/moves/<page>.js`, and it uses the forms of `course/base/moves.js`.
3. The text, and something to try.
4. All the pages of the guide, the notebook of each level, `AGENTS.md`, and the links to the page before and the next one.

A moving diagram starts when it is in view, repeats, and can be stopped. With reduced motion, it appears finished. Color is only for its lines and key words: blue is what the reader follows, and coral, always dotted, is what is lost or wrong. Give each page the form that its idea needs, with recorded data when the page has it, and write in its line `// says:` what it shows, for a person who cannot see it. If it would give the answer of an exercise, it goes after the exercise.

GitHub shows the drawings of `assets/` in the place of the moving ones. `site/simulators/<guide>/drawing.py` writes them.

**"See the code"** is a closed box with a short, complete script. Use it where a page explains something that a reader wants to see working, and one idea for each box. In the Markdown, write `<!-- code: name.json -->`, the links to the scripts, two or three points to notice, and `<!-- end of code -->`: GitHub shows the text, and the web makes the box. The JSON file, in `example/`, names each version, its file, its command, and what it printed.

- The box shows the real files, so do not paste code into the page. Each one has a test, and runs with a model before you save what it printed.
- Plain Python goes first, to see how it works. A framework goes next to it, with a link to its documentation for the rest.
- Say which model wrote the answer, and do not correct it.

`python3 -m unittest discover site` checks the format of all the pages, and names the page that is different.

## Quality criteria

- **Visual first:** open with one visual that tells the main idea, with a version without animation and a text description.
- **Short by default:** keep the visible text under about 300 words. Put the detail in the folded "Go deeper" sections of the same page, so there is one source for people and agents.
- **Measured claims:** avoid absolutes such as "always" or "nobody", and do not promise more than the page covers.
- **Technology independence:** explain the concept before the tool.
- **Explicit trade-offs:** include when NOT to use something.
- **Verifiable:** cite sources and set `last_reviewed`.
- **Runnable examples** with clear instructions and no secrets.
- Clear, concise text that does not copy copyrighted material.
