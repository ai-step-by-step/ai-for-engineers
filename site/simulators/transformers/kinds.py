"""Asks three types of transformer what the page about types shows, and saves it in recorded-kinds.json. Less than a minute, after the downloads.

pip install torch transformers numpy regex
python3 site/simulators/transformers/kinds.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "concepts" / "transformers" / "example"))
import numpy as np
import torch
from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer
import transformer as gpt2

READS, ORDERS = "BAAI/bge-small-en-v1.5", "cross-encoder/ms-marco-MiniLM-L-6-v2"
BANKS = ["The bank of the river was covered with grass", "The bank of the city was closed on Sunday"]
QUESTION = "I opened the box. Can I still send it back?"
TEXTS = ["Opened items can be returned within 14 days of delivery if they are complete and undamaged.", "The gift box is made of blue paper and can be opened from the top.", "Express delivery takes 1 business day."]


def near(a, b):
    return round(float(a @ b / np.linalg.norm(a) / np.linalg.norm(b)), 3)


@torch.no_grad()
def main():
    tokenizer, model = AutoTokenizer.from_pretrained(READS), AutoModel.from_pretrained(READS).eval()

    def both_sides(text):
        read = tokenizer(text, return_tensors="pt")
        return model(**read).last_hidden_state[0, read["input_ids"][0].tolist().index(tokenizer.convert_tokens_to_ids("bank"))].numpy()

    def only_before(text):
        ids = gpt2.encode(text)
        return gpt2.run(ids)[0][-1][[gpt2.text_of(i) for i in ids].index(" bank")]

    whole = lambda texts: model(**tokenizer(texts, padding=True, return_tensors="pt")).last_hidden_state[:, 0].numpy()
    pair_tokenizer, pair = AutoTokenizer.from_pretrained(ORDERS), AutoModelForSequenceClassification.from_pretrained(ORDERS).eval()
    asked = whole(["Represent this sentence for searching relevant passages: " + QUESTION])[0]
    count = lambda m: sum(p.numel() for p in m.parameters())
    return {"banks": BANKS, "both sides": near(*map(both_sides, BANKS)), "only before": near(*map(only_before, BANKS)), "question": QUESTION, "texts": TEXTS,
            "search": [near(asked, v) for v in whole(TEXTS)], "order": [round(x, 2) for x in pair(**pair_tokenizer([QUESTION] * 3, TEXTS, padding=True, return_tensors="pt")).logits.flatten().tolist()],
            "weights": {"search": count(model), "order": count(pair)}}


if __name__ == "__main__":
    found = main()
    print(found)
    (HERE / "recorded-kinds.json").write_text(json.dumps(found, indent=1) + "\n")
