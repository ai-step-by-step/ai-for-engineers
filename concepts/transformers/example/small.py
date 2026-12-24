"""A small transformer that you create and train, in PyTorch. It learns sentences about a fictional store in less than a minute.

pip install torch
python3 small.py "the lamp that arrived on monday has a warranty of"

Its text is made by code, with one rule to discover: the years of warranty depend on the product, wherever it is in the sentence.
"""
import itertools
import random
import sys

import torch
from torch import nn
from torch.nn import functional as F

# --- 1. The data: sentences, and some set apart that the model never sees ---

YEARS = {"kettle": 3, "toaster": 3, "blender": 3, "mixer": 3, "lamp": 2, "mug": 2, "vase": 2, "clock": 2, "towel": 1, "blanket": 1, "pillow": 1, "curtain": 1}
SAID = ["", "that arrived on monday", "that arrived on friday", "that the customer bought", "that the customer bought on monday", "that the store sent",
        "that the store sent on friday", "in the kitchen", "in the window of the store", "that ana returned", "that ana bought for the kitchen", "with a small mark"]
OTHER = ["the store sells a {} .", "the customer bought a {} .", "the customer returned a {} .", "the {} arrived on monday .", "the {} arrived on friday .", "ana bought a {} for the kitchen .",
         "the store sent a new {} .", "the {} is in the window of the store ."]
NO_WARRANTY = "teapot"  # the text talks about it, and never says its warranty


def sentences(seed=1):
    """(to learn, to test): the test has products and phrases that the model knows, in pairs that it never saw."""
    pairs = list(itertools.product(YEARS, SAID))
    random.Random(seed).shuffle(pairs)
    warranty = [" ".join(f"the {p} {said} has a warranty of {YEARS[p]} years .".split()) for p, said in pairs]
    rest = [s.format(p) for p in [*YEARS, NO_WARRANTY] for s in OTHER]
    return warranty[:108] + rest, warranty[108:]


# --- 2. The tokens: here, one for each word ---

WORDS = sorted({w for part in sentences() for s in part for w in s.split()} | {"<start>"})
ID = {w: i for i, w in enumerate(WORDS)}


def encode(text):
    return [ID["<start>"]] + [ID[w] for w in text.split()]


# --- 3. The transformer: the same parts as GPT-2, much smaller ---

class Block(nn.Module):
    def __init__(self, size, heads, look):
        super().__init__()
        self.heads, self.look = heads, look
        self.norm1, self.norm2 = nn.LayerNorm(size), nn.LayerNorm(size)
        self.qkv, self.out = nn.Linear(size, 3 * size), nn.Linear(size, size)
        self.network = nn.Sequential(nn.Linear(size, 4 * size), nn.GELU(), nn.Linear(4 * size, size))

    def forward(self, x):
        if self.look:
            x = x + self.attention(self.norm1(x))      # take from the tokens before
        return x + self.network(self.norm2(x))         # change each vector, alone

    def attention(self, x):
        texts, n, size = x.shape
        q, k, v = (part.view(texts, n, self.heads, -1).transpose(1, 2) for part in self.qkv(x).chunk(3, -1))
        match = q @ k.transpose(-1, -2) / (size // self.heads) ** .5
        future = torch.ones(n, n, dtype=torch.bool).triu(1)
        self.weights = match.masked_fill(future, -torch.inf).softmax(-1)     # saved, to look at it later
        return self.out((self.weights @ v).transpose(1, 2).reshape(texts, n, size))


class Transformer(nn.Module):
    def __init__(self, size=64, heads=4, layers=2, context=24, look=True):
        super().__init__()
        self.context = context                         # it cannot read more tokens than this
        self.tokens, self.places = nn.Embedding(len(WORDS), size), nn.Embedding(context, size)
        self.blocks = nn.ModuleList(Block(size, heads, look) for _ in range(layers))
        self.norm = nn.LayerNorm(size)

    def forward(self, ids):
        x = self.tokens(ids) + self.places(torch.arange(ids.shape[1]))
        for block in self.blocks:
            x = block(x)
        return self.norm(x) @ self.tokens.weight.T     # one score for each word


# --- 4. Training: predict the next word, measure the error, and move each weight a little ---

def batch(texts):
    rows = [encode(s) for s in texts]
    width = max(map(len, rows))
    ids = torch.tensor([r + [-1] * (width - len(r)) for r in rows])
    return ids[:, :-1].clamp(min=0), ids[:, 1:]        # what it reads, and what comes next. -1 is empty space


def error(model, texts):
    read, comes = batch(texts)
    return F.cross_entropy(model(read).flatten(0, 1), comes.flatten(), ignore_index=-1)


def train(texts, steps=400, seed=1, watch=None, **shape):
    torch.manual_seed(seed)
    r = random.Random(seed)
    model = Transformer(**shape)
    for weights in (model.tokens.weight, model.places.weight):
        nn.init.normal_(weights, std=.02)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
    for step in range(steps + 1):
        if watch:
            watch(step, model)
        loss = error(model, r.sample(texts, min(32, len(texts))))
        optimizer.zero_grad()
        loss.backward()                                # how much each weight added to the error
        optimizer.step()                               # move each one a little, against it
    return model


# --- 5. Use it ---

@torch.no_grad()
def next_words(model, text, count=5):
    """The most probable next words, as {word: probability}."""
    p = model(torch.tensor([encode(text)[-model.context:]]))[0, -1].softmax(-1)
    return {WORDS[i]: float(p[i]) for i in p.argsort(descending=True)[:count]}


def write(model, text, most=20):
    for _ in range(most):
        word = next(iter(next_words(model, text, 1)))
        text += " " + word
        if word == ".":
            break
    return text


def right(model, texts):
    """In how many sentences the years are right."""
    return sum(next(iter(next_words(model, s.rsplit(" ", 3)[0], 1))) == s.split()[-3] for s in texts)


if __name__ == "__main__":
    learn, test = sentences()
    model = train(learn, watch=lambda step, m: step % 100 or print(f"step {step:3}   error {error(m, learn).item():.2f}   years right, in new sentences: {right(m, test)} of {len(test)}"))
    text = " ".join(sys.argv[1:]) or "the lamp that arrived on monday has a warranty of"
    print(f"\n{sum(p.numel() for p in model.parameters()):,} weights\n{text} …", {w: f"{p:.0%}" for w, p in next_words(model, text, 3).items()})
