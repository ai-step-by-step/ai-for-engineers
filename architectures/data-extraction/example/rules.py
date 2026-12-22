"""The same job without a model: patterns that know the layout of the invoices.

python3 rules.py    runs the test invoices with these patterns
"""
import json
import re

import evaluate
import extract

AMOUNT = r"(\d[\d.,]*)"


def number(text):
    return max(extract.numbers(text))


def run(text):
    supplier = next((name for name in extract.SUPPLIERS if name in text), None)
    invoice = re.search(extract.SUPPLIERS[supplier], text) if supplier else None
    date = re.search(r"\d{4}-\d{2}-\d{2}", text)
    total = re.search(rf"total:?\s+{AMOUNT}\s*([A-Z]{{3}})", text, re.I)
    lines = re.findall(rf"^(.+?)\s+(\d+) x {AMOUNT} [A-Z]{{3}}\s*$", text, re.M)
    record = {
        "is_invoice": "invoice" in text.lower(),
        "supplier": supplier,
        "number": invoice and invoice.group(),
        "date": date and date.group(),
        "currency": total and total.group(2),
        "lines": [{"item": item, "quantity": float(quantity), "unit_price": number(price)} for item, quantity, price in lines],
        "total": total and number(total.group(1)),
    }
    reasons = extract.check(record, text)
    return {"record": record, "status": "review" if reasons else "accepted", "reasons": reasons}


if __name__ == "__main__":
    for name in ["expected.json", "expected-fresh.json"]:
        evaluate.measure(json.loads((extract.HERE / name).read_text()), run)
