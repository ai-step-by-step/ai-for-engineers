---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To see what a search really receives from a file, and to choose how to get the text out of it."
---

# What text is really in our files?

Before a program can search a file, another program must take the words out of it. This step is called **extraction**. When it goes wrong, there is often no error. The assistant says that it did not find the answer, or gives a wrong one, and the team looks for the problem in the search.

<!-- moves -->

This PDF of our invented company has two pages. Look for the same fact in what a person sees and in what a program gets.

<!-- web: extract -->

## Why the text comes out different

A PDF does not have tables or paragraphs. It has letters, and the place of each one on the page. A scanned page does not even have letters: it is a photo. So a program must decide what goes together, and each way decides with another rule.

| The fact | Letters of the file | By position | OCR | Our mix |
|----------|:-------------------:|:-----------:|:---:|:-------:|
| A row of the table on one line | Yes | Yes | Yes | Yes |
| A value next to the name of its column | No | No | No | **Yes** |
| A sentence of the first column | Yes | No | Yes | Yes |
| A sentence of the second column | Yes | No | Yes | Yes |
| A sentence with the word “files” | No | No | Yes | Yes |
| A sentence of the scanned page | No | No | Yes | Yes |

- **The table lost the names of its columns.** “Regulated 3,000 25 MB 400 days 1 hour” is complete, and you need the header to understand it. A search returns only a part of the document. If the header is not in that part, the numbers have no meaning.
- **By position, two columns became one.** A line about the limit continues with one about files. A model can read there a rule that nobody wrote.
- **One letter hid a word.** The PDF joins f and i in “ﬁles”. It looks the same on the screen, and an exact search for “files” does not find it.
- **OCR (optical character recognition) reads letters from an image.** It was good with this clean page. In a bad scan it can write another number, and it gives no warning.

Our mix takes the letters of the file, looks for the drawn lines of a table and writes its rows with names, separates the joined letters, and uses OCR only for a page without text. It won here because we wrote it for this file.

## The next file breaks the rule

A file of a bank has a table without lines between its rows, and a page that somebody scanned. In the practice above you can choose a way for each one. We ran the same four programs:

| The fact | Letters of the file | By position | OCR | Our mix |
|----------|:-------------------:|:-----------:|:---:|:-------:|
| The row of Brazil on one line | No | **Yes** | **Yes** | No |
| The scanned page: the amount of Brazil | No | No | No | No |
| The scanned page: the hour of Spain | No | No | No | No |

Reading by position mixed the two columns of the first file. Here it is one of the two ways that keep the rows of the table. Our mix looks for drawn lines, finds none, and says nothing. And OCR read “435,000” where the page says 35,000.

So there is no best way for all your files. **There is a way for each kind of page, and a check that tells you when it failed.**

## A check with six facts

Take the files that worry you, and not the clean ones. For each file, write some facts that a person can see: a number of a table with its name, a sentence that goes from one line to the next, a name in a scanned page. Then a program looks for them in the text, each time that somebody changes how you extract.

Where to start, before you check:

| If the page | Start with |
|-------------|------------|
| Has text in one column, or in several | The letters of the file |
| Has a table with lines | Rows with the names of the columns |
| Has a table without lines | By position, and add the names of the columns |
| Gives no text | OCR, and a person for the numbers that matter |

Count also the pages with no text. That number says if you need OCR, and for how many pages.

<!-- code: extract-code.json -->

The four ways, over the first file.

- **The last one has a rule for each problem**, and each rule is some lines.
- **The check is six sentences.** It is small, and it fails when you change the program that reads the file.
- **Change it:** write six facts of your worst file. Which ones survive?

<!-- end of code -->

To run it and change it, open [extraction.ipynb](example/extraction.ipynb). The file of the bank is in [extract_next.py](example/extract_next.py). The lesson [A table inside a PDF](https://ai-step-by-step.github.io/ai-for-engineers/level-4/extraction/) shows one table from the inside, step by step.

<details>
<summary><b>Other kinds of files, and what they lose</b></summary>

| What is in the file | What gets lost | Where to start |
|---------------------|----------------|----------------|
| **Photos, stamps, handwriting** | Letters and numbers, one here and one there | OCR, and a person who compares the numbers that matter |
| **Headers and footers** | Nothing, but they repeat on each page | Remove them, or they enter in many pieces |
| **Web pages, wikis** | The structure, among menus | Keep the headings, and remove what repeats |
| **Diagrams** | What the picture says | Describe it in text, and keep a link to the picture |

A service that reads documents can do all of this. Compare it with the same facts, and ask where your files go.

</details>

<details>
<summary><b>What must not enter, even with a good extraction</b></summary>

- **Drafts, copies, and old versions.** Two versions of one rule contradict each other, and the model cannot know which one is valid.
- **A file without a date or a source.** You need them to cite it, to replace it, and to delete it.
- **A file that nobody classified.** If it does not say who may read it, stop with an error. It must not be public by accident.

</details>

## Decide for a clinic

A clinic has 4,000 files: letters written on a computer, and some hundreds of old results that somebody scanned. The team has one week. One person proposes OCR for all of them, because some of them need it. Another one proposes the letters of the file for all of them, and to leave the scans for later. What do you do first?

<details>
<summary><b>What we would answer</b></summary>

Count the pages without text. A program does it in minutes, and it says how large the problem is.

Then the second plan is a good start, if the assistant says which files it does not have. The letters written on a computer have their exact text inside, and OCR could change a number that was right. If you leave out the scans in silence, a doctor can think that a result does not exist.

For the scans, try ten first, with facts that you write by hand. In a medical result one wrong number can do harm, so show the image next to the answer, and let a person compare the numbers.

OCR for everything can be right if most of the files are scans. The count tells you.

</details>

*Measured with our [example](example/extract.py): pypdf 6.0.0, pdfplumber 0.11.7, and tesseract 5.5.0. They are two short PDFs that we made, so they show what can fail, and not how often. The recommendations without a source are ours.*
