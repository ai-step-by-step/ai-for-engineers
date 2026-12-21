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

Add an `AGENTS.md` next to a page only when there is something to build or run, as in [basic RAG](architectures/basic-rag/AGENTS.md). It holds the steps and checks, and links to the page for the explanation.

Use lowercase file names with hyphens, without numbers. Keep images in an `assets/` folder next to the page that uses them.

## Quality criteria

- **Visual first:** open with one visual that tells the main idea, with a version without animation and a text description.
- **Short by default:** keep the visible text under about 300 words. Put the detail in the folded "Go deeper" sections of the same page, so there is one source for people and agents.
- **Measured claims:** avoid absolutes such as "always" or "nobody", and do not promise more than the page covers.
- **Technology independence:** explain the concept before the tool.
- **Explicit trade-offs:** include when NOT to use something.
- **Verifiable:** cite sources and set `last_reviewed`.
- **Runnable examples** with clear instructions and no secrets.
- Clear, concise text that does not copy copyrighted material.
