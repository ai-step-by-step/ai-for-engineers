"""Four ways to get the text of the same PDF, and which facts survive. Read it from top to bottom.

python3 extract.py          the comparison, with the saved texts in extracted.json. It needs no packages
python3 extract.py --again  reads the PDF again. pip install pypdf pdfplumber, and install tesseract
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unicodedata

HERE = pathlib.Path(__file__).parent
PDF, SAVED = HERE / "documents" / "service-limits.pdf", HERE / "extracted.json"

# 1. The text that the file has inside, in the order of the file


def text_of_file():
    import pypdf
    return [page.extract_text() for page in pypdf.PdfReader(PDF).pages]


# 2. By position: the words that are at the same height make a line


def by_position():
    import pdfplumber
    with pdfplumber.open(PDF) as pdf:
        return [page.extract_text() for page in pdf.pages]


# 3. An image of each page, and a program that recognizes the letters (OCR)


def recognize():
    import pdfplumber
    pages = []
    with pdfplumber.open(PDF) as pdf, tempfile.TemporaryDirectory() as folder:
        for page in pdf.pages:
            image = pathlib.Path(folder) / "page.png"
            page.to_image(resolution=200).original.save(image)  # “save” of pdfplumber reduces the colors, and it cost us a line
            pages.append(subprocess.run(["tesseract", image, "-"], capture_output=True, text=True, check=True).stdout.strip())
    return pages


# 4. A way for each thing: the text of the file, each table as rows with their names, and OCR only for a page without text


def for_each_thing():
    import pdfplumber
    pages, scanned = [], None
    with pdfplumber.open(PDF) as pdf:
        for number, (page, text) in enumerate(zip(pdf.pages, text_of_file())):
            if not text.strip():
                scanned = scanned or recognize()
                text = scanned[number]
            text = unicodedata.normalize("NFKC", text)  # “ﬁle” has one letter for f and i, and a search does not find it
            for names, *rows in page.extract_tables():
                for row in rows:
                    text += "\n" + ". ".join(f"{name}: {value}" for name, value in zip(names, row)) + "."
            pages.append(text)
    return pages


WAYS = {"file": text_of_file, "position": by_position, "ocr": recognize, "each": for_each_thing}

# What a search needs to find in one piece: the words of the fact, without a cut
FACTS = {
    "A row of the table on one line": "Regulated 3,000 25 MB 400 days 1 hour",
    "A value next to the name of its column": "Logs are kept: 400 days",
    "A sentence of the first column": "each request over the limit is refused until the next minute",
    "A sentence of the second column": "To keep it longer, the customer exports it before",
    "A sentence with the word “files”": "It accepts files of up to 5 GB in all the plans",
    "A sentence of the scanned page": "Customer 204 has the plan Start and keeps its logs for 60 days",
}


def flat(text):
    return re.sub(r"\s+", " ", text)


def survives(fact, pages):
    """A row must be on one line. A sentence can continue on the next one."""
    text = "\n".join(pages)
    return any(FACTS[fact] in line for line in text.splitlines()) if "row" in fact else FACTS[fact] in flat(text)


if __name__ == "__main__":
    if "--again" in sys.argv:
        SAVED.write_text(json.dumps({name: way() for name, way in WAYS.items()}, indent=1, ensure_ascii=False) + "\n")
    saved = json.loads(SAVED.read_text())
    print(f"{'':<42}" + "".join(f"{name:>10}" for name in WAYS))
    for fact in FACTS:
        print(f"{fact:<42}" + "".join(f"{'yes' if survives(fact, saved[name]) else '-':>10}" for name in WAYS))
