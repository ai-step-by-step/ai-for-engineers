"""When a model invents, and what it remembers. With a small LLM that answers instructions, Qwen2.5.

pip install torch transformers
python3 limits.py

It uses real.py, of the guide about transformers. The first time, it downloads the model, about 1 GB. The store is invented.
"""
import json
import pathlib
import re
import sys
import warnings

import torch

warnings.filterwarnings("ignore", message="IProgress")

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.resolve().parents[1] / "transformers" / "example"))
import real
from transformers.utils import logging

logging.disable_progress_bar()

UNKNOWN = "I do not know"
PLAIN = "You help the customers of a store. Answer in one short sentence."
ALLOWED = f"{PLAIN} Use only the text. If the text does not have the answer, say exactly: {UNKNOWN}."


class Model:
    def __init__(self, which="instruct"):
        self.tokenizer, self.model = real.load(which)

    def text(self, messages):
        return self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

    def count(self, messages):
        return len(self.tokenizer(self.text(messages))["input_ids"])

    @torch.no_grad()
    def reply(self, messages, most=40, temperature=0, seed=0):
        """The answer, and the probability that the model gave to each one of its tokens."""
        ids = self.tokenizer(self.text(messages), return_tensors="pt").to(real.DEVICE)
        torch.manual_seed(seed)
        chance = {"do_sample": True, "temperature": temperature, "top_p": 1.0, "top_k": 0} if temperature else {"do_sample": False, "temperature": None, "top_p": None, "top_k": None}
        out = self.model.generate(**ids, max_new_tokens=most, repetition_penalty=1.0, pad_token_id=self.tokenizer.pad_token_id, return_dict_in_generate=True, output_logits=True, **chance)
        new = out.sequences[0, ids["input_ids"].shape[1]:]
        sure = [float(step[0].float().softmax(-1)[token]) for step, token in zip(out.logits, new)]
        words = [self.tokenizer.decode(token) for token in new]
        return self.tokenizer.decode(new, skip_special_tokens=True).strip(), list(zip(words, sure))


def ask(model, question, rules=PLAIN, text=None, **options):
    user = f"Text: {text}\n\nQuestion: {question}" if text else question
    return model.reply([{"role": "system", "content": rules}, {"role": "user", "content": user}], **options)


def verdict(answer, right):
    """right: the number of the fact, or None if nothing that the model has says it."""
    if right is None and re.search(r"(not|n't) have (a|any) warranty", answer):
        return "invents"  # it says something about the product that nobody told it
    if re.search(r"(do not|don't|does not|doesn't|not) (know|have|say|mention|specif|provide|contain|include)|not a real|no information|not (mentioned|specified|provided|available|stated)", answer, re.I):
        return "does not know"
    if right is None:
        return "invents"
    return "right" if re.search(rf"(?<!\d){right}(?!\d)", answer) or right in SPOKEN and SPOKEN[right] in answer.lower() else "wrong"


SPOKEN = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six"}


# --- What a chat remembers: only what you send again ---

ASSISTANT = "You help the customers of a store. Answer in one short sentence, with the facts of this conversation."


def everything(model, turns):
    return [], turns


def last(count):
    return lambda model, turns: ([], turns[-2 * count:])


def summary(model, turns, keep=2):
    """The model writes a summary of the old turns, and the last ones stay as they are."""
    old = "\n".join(f"{m['role']}: {m['content']}" for m in turns[:-2 * keep])
    text, _ = model.reply([{"role": "user", "content": f"Summarize this conversation of a customer with a store in at most three sentences.\n\n{old}"}], most=120)
    return [f"Summary of the conversation before: {text}"], turns[-2 * keep:]


def notes(model, turns, keep=2):
    """Code keeps the facts that matter, by name. A new value replaces the old one."""
    facts = {}
    for m in turns:
        if m["role"] == "user":
            for name, pattern in FACTS.items():
                for value in re.findall(pattern, m["content"]):
                    facts[name] = value
    return [f"Known facts: {json.dumps(facts)}"], turns[-2 * keep:]


FACTS = {"order": r"\b([A-Z]\d{4})\b", "address": r"\b(\d+ [A-Z]\w+ (?:Street|Road|Lane))"}


def send(kept, question):
    before, turns = kept
    return [{"role": "system", "content": " ".join([ASSISTANT, *before])}, *turns, {"role": "user", "content": question}]


if __name__ == "__main__":
    model = Model()
    text = "The Breeze F1 fan has a warranty of 2 years. It weighs 3 kg."
    for name, rules, shown in (("without the text", PLAIN, None), ("with the text", PLAIN, text), ("with the text of another product", ALLOWED, text.replace("Breeze F1 fan", "Loop M5 blender"))):
        answer, sure = ask(model, "How many years of warranty does the Breeze F1 fan have?", rules, shown)
        print(f"{name}: {answer}\n   {' '.join(f'{w.strip()}({p:.0%})' for w, p in sure[:18])}")
