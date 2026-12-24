---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To see what a search really receives from a file, and to choose how to get the text out of it."
---

# What text is really in our files?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: extract -->

## A bad extraction gives no error

A person sees a table with columns. A PDF has letters with a position, and a scanned page has only an image. The program that reads the file gives you something in all the cases, also when it is empty. Later the search does not find the answer, and it looks like a problem of the search.

| What is in the file | What gets lost | What to do |
|---------------------|----------------|------------|
| **Tables** | Which column each number belongs to | Write each row as text, with the name of each column |
| **Two columns** | The order of the sentences | Compare the text with the page, with your eyes |
| **Scanned pages, photos** | Everything | Recognize the letters (OCR), and check names and numbers |
| **Headers and footers** | Nothing, but they repeat on each page | Remove them, or they enter in many chunks |
| **Web pages, wikis** | The structure, among menus | Keep the headings, and remove what repeats |
| **Diagrams** | What the picture says | Describe it in text, and keep a link to the picture |

## What we measured

One PDF of two pages, from our invented company: a table of limits, a text in two columns, and an annex that is only an image. Six facts, and four ways to extract them. A fact counts when its words come out together:

| The fact | Text of the file | By position | OCR | A way for each thing |
|----------|:----------------:|:-----------:|:---:|:--------------------:|
| A row of the table on one line | Yes | Yes | Yes | Yes |
| A value next to the name of its column | No | No | No | **Yes** |
| A sentence of the first column | Yes | No | Yes | Yes |
| A sentence of the second column | Yes | No | Yes | Yes |
| A sentence with the word “files” | No | No | Yes | Yes |
| A sentence of the scanned page | No | No | Yes | Yes |

- **The table came out as numbers without a name.** “Regulated 3,000 25 MB 400 days 1 hour” is complete, and a person needs the header to understand it. If a cut leaves the header in another chunk, nobody can.
- **One letter hid a word.** The PDF joins f and i in “ﬁles”. It looks the same on the screen, and an exact search for “files” does not find it. One line of code repairs it.
- **OCR won here, because the page is clean.** It reads letters that it sees, so it can be wrong in a number and give no warning. With a photo, a stamp, or handwriting, expect less.
- **Our first try with OCR lost a line, and it was our fault.** We saved the image with fewer colors. The text said “60 cays”. We saw it because we looked.

**Try it:** in [extraction.ipynb](example/extraction.ipynb), look for the same facts in each text, and add yours.

<!-- code: extract-code.json -->

The four ways, over the same PDF.

- **The last one has a rule for each problem.** Tables become rows with names, joined letters are separated, and OCR runs only for a page without text.
- **The check is six sentences.** It is a small test, and it fails when you change the program that reads the file.
- **Change it:** write six facts of your worst file, and look at which ones survive.

<!-- end of code -->

## Decide what must not enter

The best extraction does not help if the content is wrong. Before you build the index:

- **Remove drafts, copies, and old versions.** Two versions of one rule are a contradiction, and the model cannot know which one is valid.
- **Save the date and the source of each file.** You need them to cite it, to replace it, and to delete it.
- **Save who may read it.** If a file does not say it, stop with an error. A document that nobody classified must not be public by accident.

## How to choose yours

1. **Take your ten worst files**, and not the ten cleanest ones.
2. **Read what comes out**, next to the page.
3. **Write some facts for each one**: a number of a table, a sentence that goes from one line to the next, a name of a scanned page.
4. **Start with the text of the file**, and add a rule only for a failure that you saw.
5. **Count the pages with no text.** The number says if you need OCR, and for how many pages.

**A starting point, not a rule:** the text of the file for most pages, tables as rows with names, and OCR for the pages without text. A service that reads documents can replace the three. Compare it with the same facts, and ask where your files go.

## Check that you understood

Decide, and say why, before you open the answers.

1. The assistant says that it does not know the limit of the plan Regulated, and the PDF is in the index. What do you look at first?
2. Your agent proposes OCR for the 4,000 files, “to be safe”. What do you say?
3. A person asks for the total of a column of a table. Does a better extraction solve it?

<details>
<summary><b>Answers</b></summary>

1. The text that came out of that page. If the number has no name of a column, or the page is empty, the search cannot repair it.
2. Ask how many pages have no text. For the others, the text of the file is exact, and OCR can change a letter.
3. No. A total is a calculation. Put the table in a database, and let the model write a query.

</details>

## Your mission: direct your agent

Give your agent three files that you use, and one that you know is bad.

| Instead of | A person who directs says |
|------------|---------------------------|
| “Index these PDF files” | “Extract these four, and show me the text of the worst page before you build anything” |
| “Fix the tables” | “Write each row with the names of its columns, and show me three rows next to the page” |
| “Is the extraction good?” | “Here are six facts. Which ones survive? Which pages have no text?” |

**You finish when** you can say which files lose something, what you do with each one, and which ones do not enter.

*Measured with our [example](example/extract.py): pypdf 6.0.0, pdfplumber 0.11.7, and tesseract 5.5.0. It is one short PDF that we made, so it shows what can fail, and not how often. The recommendations without a source are ours.*
