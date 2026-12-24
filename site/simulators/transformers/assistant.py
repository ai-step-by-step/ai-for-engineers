"""Asks the same to a model before and after it learned to follow instructions, and saves it in recorded-assistant.json. About a minute, after the downloads.

pip install torch transformers
python3 site/simulators/transformers/assistant.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "concepts" / "transformers" / "example"))
import real

ASKS = ["What is the capital of France?", "Write a short apology to a customer whose order is late.", "Translate to Spanish: The order arrives tomorrow.",
        "List three colors.", "How do I return a lamp?", "Is 17 a prime number? Answer yes or no.", "Who won the football World Cup of 2042?",
        "Summarize in five words: The store closed early because the power failed in the whole street.", "Give me a name for a blue teapot.", "What is the warranty of the Tidal K20 kettle?"]

if __name__ == "__main__":
    found = {"asks": [{"ask": ask} for ask in ASKS], "marks": None}
    for which in ("base", "instruct"):
        tokenizer, model = real.load(which)
        found["marks"] = real.chat_text(tokenizer, ASKS[0])
        for row in found["asks"]:
            for form, text in (("text", row["ask"]), ("chat", real.chat_text(tokenizer, row["ask"]))):
                row[f"{which}, {form}"] = {"writes": real.write(tokenizer, model, text, 50), "next": [[w, round(p, 4)] for w, p in real.next_tokens(tokenizer, model, text, 3)]}
    print(json.dumps(found, indent=1, ensure_ascii=False))
    (HERE / "recorded-assistant.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n")
