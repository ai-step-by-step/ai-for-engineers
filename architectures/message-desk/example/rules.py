"""The same decision with words, without a model."""
import re

WORDS = {
    "invoice": r"\binvoice\b.*\b(total|due|pay)|\bplease pay\b",
    "order": r"\b[AB]\d{4}\b|\bmy order\b|\bcancel\b|\brefund\b|\bsend (it|them) back\b",
    "question": r"\bhow long\b|\bhow much\b|\bcan i\b|\bdo you\b|\bwarranty\b|\bwhat\b",
}


def read_routes(text):
    found = [route for route, pattern in WORDS.items() if re.search(pattern, text, re.I | re.S)]
    return [{"route": route, "quote": ""} for route in found]
