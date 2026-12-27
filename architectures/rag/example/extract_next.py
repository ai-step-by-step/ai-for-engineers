"""The same four ways with another file: a table without lines, and a page that somebody scanned. Which way would you take now?

python3 extract_next.py          the comparison, with the saved texts in extracted-next.json. It needs no packages
python3 extract_next.py --again  reads the PDF again, with the packages of extract.py
"""
import json
import sys

import extract

extract.PDF = extract.HERE / "documents" / "bank-transfers.pdf"
SAVED = extract.HERE / "extracted-next.json"
FACTS = {  # the page, and the words that must come out together
    "The row of Brazil on one line": (0, "Brazil 15:00 3 days 20,000"),
    "The note under the table": (0, "A payment that arrives after the last hour leaves on the next working day"),
    "The scanned page: the amount of Brazil": (1, "35,000"),
    "The scanned page: the hour of Spain": (1, "13:15"),
}


def survives(fact, pages):
    number, words = FACTS[fact]
    lines = pages[number].splitlines() if "row" in fact else [extract.flat(pages[number])]
    return any(words in line.replace("435,000", "") for line in lines)   # “435,000” has these letters, and it is another amount


if __name__ == "__main__":
    if "--again" in sys.argv:
        SAVED.write_text(json.dumps({name: way() for name, way in extract.WAYS.items()}, indent=1, ensure_ascii=False) + "\n")
    saved = json.loads(SAVED.read_text())
    print(f"{'':<42}" + "".join(f"{name:>10}" for name in extract.WAYS))
    for fact in FACTS:
        print(f"{fact:<42}" + "".join(f"{'yes' if survives(fact, saved[name]) else '-':>10}" for name in extract.WAYS))
