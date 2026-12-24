"""One task, six ways: use a model, adapt it, or train one from zero. Which team should read each message?

It is tied to this store: for another task, take the parts that you need, and change RULES, SHORT, and messages.json.

pip install torch transformers
python3 adapt.py                 all the ways, about a minute after the downloads
python3 adapt.py "My mug came broken"

messages.json has 100 messages to learn and 40 to test. The teams follow a rule of the store that the names do not say:
an item that arrives broken goes to returns, and one that breaks after some use goes to repairs.
"""
import json
import pathlib
import random
import sys

import torch
from torch import nn
from torch.nn import functional as F
from transformers import AutoModel, AutoTokenizer

import real

DATA = json.loads((pathlib.Path(__file__).parent / "messages.json").read_text())
TEAMS = list(DATA["learn"])
LEARN, TEST = ([(m, team) for team, texts in DATA[part].items() for m in texts] for part in ("learn", "test"))
RULES = """Choose the team that must read the message of a customer.
delivery: where an order is, changes of address, parcels or parts that did not come
returns: the customer does not want it, it is the wrong item, or it arrived broken
repairs: it worked and then it broke
billing: payments, invoices, refunds that did not arrive, discounts
sales: questions before buying
Answer with one word: delivery, returns, repairs, billing, or sales."""
SHORT = "Choose the team: delivery, returns, repairs, billing, or sales."


# --- Use it: with rules, or with rules and examples ---

def prompt(tokenizer, message, rules, examples=()):
    turns = [{"role": "system", "content": rules}]
    for text, team in examples:
        turns += [{"role": "user", "content": text}, {"role": "assistant", "content": team}]
    return tokenizer.apply_chat_template(turns + [{"role": "user", "content": message}], tokenize=False, add_generation_prompt=True)


def team_scores(tokenizer, model, text):
    """The scores of the five names, and nothing else: the model cannot answer another thing."""
    first = [tokenizer(team)["input_ids"][0] for team in TEAMS]
    assert len(set(first)) == len(TEAMS)
    return model(**tokenizer(text, return_tensors="pt").to(real.DEVICE)).logits[0, -1, first].float()


# --- Adapt it, with LoRA: the weights stay as they are, and each chosen layer gets a small correction that learns ---

class Lora(nn.Module):
    def __init__(self, layer, rank=8):
        super().__init__()
        self.layer = layer
        self.down = nn.Parameter(torch.randn(layer.in_features, rank, device=real.DEVICE) * .02)
        self.up = nn.Parameter(torch.zeros(rank, layer.out_features, device=real.DEVICE))     # zeros: at the start, it changes nothing

    def forward(self, x):
        return self.layer(x) + (x.float() @ self.down @ self.up * 2).to(x.dtype)


def adapt(tokenizer, model, examples=LEARN, rounds=3, seed=1, rules=SHORT, watch=None):
    """It changes the model that it receives: load it again for each random start. A round is one pass over the examples.
    To keep the result, save the parameters that learn, and the exact version of the model."""
    torch.manual_seed(seed)
    model.requires_grad_(False)
    for block in model.model.layers:
        block.self_attn.q_proj, block.self_attn.v_proj = Lora(block.self_attn.q_proj), Lora(block.self_attn.v_proj)
    learns = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(learns, lr=1e-3)
    order = random.Random(seed)
    for turn in range(rounds):
        rows = order.sample(examples, len(examples))
        for start in range(0, len(rows), 5):
            for message, team in rows[start:start + 5]:
                loss = F.cross_entropy(team_scores(tokenizer, model, prompt(tokenizer, message, rules))[None], torch.tensor([TEAMS.index(team)], device=real.DEVICE)) / 5
                loss.backward()
            optimizer.step()
            optimizer.zero_grad()
        if watch:
            watch(turn + 1)
    return sum(p.numel() for p in learns)


# --- Another type: a model for embeddings, and the mean of the examples of each team ---

def embed(texts, name="BAAI/bge-small-en-v1.5", version="5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"):
    tokenizer, model = AutoTokenizer.from_pretrained(name, revision=version), AutoModel.from_pretrained(name, revision=version).eval()
    with torch.no_grad():
        return F.normalize(model(**tokenizer(texts, padding=True, truncation=True, return_tensors="pt")).last_hidden_state[:, 0], dim=-1)


def by_meaning(messages, examples=LEARN):
    known, asked = embed([m for m, _ in examples]), embed(messages)
    centers = F.normalize(torch.stack([known[[i for i, (_, t) in enumerate(examples) if t == team]].mean(0) for team in TEAMS]), dim=-1)
    return [TEAMS[i] for i in (asked @ centers.T).argmax(-1)]


# --- From zero: the small transformer of small.py, with only these 100 messages ---

def from_zero(messages, examples=LEARN, steps=300, seed=1):
    import re
    import small
    cut = lambda text: re.findall(r"[a-z]+|\d", text.lower())
    before = small.WORDS, small.ID
    small.WORDS = ["<start>", "<new>", "<team>", *TEAMS] + sorted({w for m, _ in examples for w in cut(m)} - set(TEAMS))
    small.ID = {w: i for i, w in enumerate(small.WORDS)}
    text = lambda m: " ".join([w if w in small.ID else "<new>" for w in cut(m)] + ["<team>"])
    model = small.train([f"{text(m)} {team}" for m, team in examples], steps=steps, seed=seed, context=40)
    def choose(m):
        scores = small.next_words(model, text(m), len(small.WORDS))
        return max(TEAMS, key=scores.get)
    chosen = [choose(m) for m in messages]
    small.WORDS, small.ID = before     # the words of the store sentences again
    return chosen


@torch.no_grad()
def answers(tokenizer, model, messages, rules, examples=()):
    return [TEAMS[int(team_scores(tokenizer, model, prompt(tokenizer, m, rules, examples)).argmax())] for m in messages]


def two_of_each(first=1):
    """Two examples of each team. Another `first` gives other examples."""
    return [(DATA["learn"][team][i], team) for i in (first, first + 7) for team in TEAMS]


if __name__ == "__main__":
    import time
    one = " ".join(sys.argv[1:])
    messages, right = ([one], None) if one else ([m for m, _ in TEST], [t for _, t in TEST])
    found = {}

    def show(way, work):
        start = time.time()
        got = work()
        found[way] = got
        print(f"{way:34}", got[0] if one else f"{sum(a == b for a, b in zip(got, right))} of {len(right)}", f"   {time.time() - start:.0f} s", flush=True)

    tokenizer, model = real.load("instruct")
    show("Use it, only the names", lambda: answers(tokenizer, model, messages, SHORT))
    show("Use it, with rules", lambda: answers(tokenizer, model, messages, RULES))
    show("Use it, rules and 10 examples", lambda: answers(tokenizer, model, messages, RULES, two_of_each()))
    show("Embeddings and 100 examples", lambda: by_meaning(messages))
    show("From zero, with 100 examples", lambda: from_zero(messages))
    show("Adapt it, with 100 examples", lambda: (adapt(tokenizer, model), answers(tokenizer, model, messages, SHORT))[1])
