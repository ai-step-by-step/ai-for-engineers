"""Two real LLMs of 494 million weights, with the library that most open models use. One only learned to continue text; the other was then trained to follow instructions.

pip install torch transformers
python3 real.py "What is the capital of France?"

The first time it downloads them, about 1 GB each. Same maker, same size, same design: Qwen2.5-0.5B.
"""
import os
import sys

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODELS = {"base": ("Qwen/Qwen2.5-0.5B", "060db6499f32faf8b98477b0a26969ef7d8b9987"), "instruct": ("Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"),
          "larger": ("Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306")}  # only for the measurements of the guide
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"


def load(which):
    name, version = MODELS[which]
    name, version = (os.path.join(os.environ["MODELS"], name.split("/")[1]), None) if "MODELS" in os.environ else (name, version)
    return AutoTokenizer.from_pretrained(name, revision=version), AutoModelForCausalLM.from_pretrained(name, revision=version, dtype=torch.float16 if DEVICE != "cpu" else torch.float32).to(DEVICE).eval()


def chat_text(tokenizer, question, rules="You are a helpful assistant."):
    """What a model of chat reads: plain text, with marks that say who speaks."""
    return tokenizer.apply_chat_template([{"role": "system", "content": rules}, {"role": "user", "content": question}], tokenize=False, add_generation_prompt=True)


@torch.no_grad()
def write(tokenizer, model, text, most=60):
    """The most probable token each time, until the model says that it finished."""
    ids = tokenizer(text, return_tensors="pt").to(DEVICE)
    out = model.generate(**ids, max_new_tokens=most, do_sample=False, temperature=None, top_p=None, top_k=None, repetition_penalty=1.0, pad_token_id=tokenizer.pad_token_id)
    return tokenizer.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)


@torch.no_grad()
def next_tokens(tokenizer, model, text, count=5):
    p = model(**tokenizer(text, return_tensors="pt").to(DEVICE)).logits[0, -1].float().softmax(-1)
    return [(tokenizer.decode(i), float(p[i])) for i in p.argsort(descending=True)[:count]]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is the capital of France?"
    for which in ("base", "instruct"):
        tokenizer, model = load(which)
        print(f"--- {which}, only the text:\n{write(tokenizer, model, question)}\n--- {which}, with the marks of a chat:\n{write(tokenizer, model, chat_text(tokenizer, question))}\n")
