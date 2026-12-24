"""What a language model does with words: it cuts them, scores the next one, and chooses. With GPT-2, in NumPy.

pip install numpy regex
python3 words.py

It uses transformer.py, of the guide about transformers. The first time, it downloads GPT-2, about 550 MB.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "transformers" / "example"))
import transformer as t


# --- 1. Tokens ---

def pieces(text):
    """The tokens of a text, as text. A space before a word is part of its token."""
    ids = t.encode(text)
    raw = [bytes(t.BYTE[c] for c in t.NAMES[i]) for i in ids]
    return [r.decode("utf8", "replace") for r in raw]


# --- 2. The choice ---

def next_scores(text):
    after, _ = t.run(t.encode(text))
    return t.scores(after[-1][-1]).astype(np.float64)


def probabilities(scores, temperature=1.0, top_p=1.0):
    """Temperature divides the scores: below 1, the favorite wins more. top_p keeps the best ones that add up to that part."""
    if temperature == 0:
        p = np.zeros(len(scores))
        p[np.argmax(scores)] = 1
        return p
    p = t.softmax(scores / temperature)
    order = np.argsort(-p)
    out = order[np.cumsum(p[order]) - p[order] >= top_p]    # the ones that come after that part is complete
    p[out] = 0
    return p / p.sum()


def write(text, count=12, temperature=1.0, top_p=1.0, seed=0):
    """Choose a token, add it, and start again."""
    luck = np.random.default_rng(seed)
    for _ in range(count):
        p = probabilities(next_scores(text), temperature, top_p)
        text += t.text_of(int(luck.choice(len(p), p=p)))
    return text


# --- 3. A vector for each token ---

TABLE = t.W["wte.weight"]


def similar(a, b):
    """1 if two vectors point the same way, and about 0 if they have nothing in common."""
    return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


def vector(word):
    ids = t.encode(" " + word)
    if len(ids) != 1:
        raise ValueError(f"{word} has {len(ids)} tokens, so it has no vector of its own")
    return TABLE[ids[0]] - TABLE.mean(0)                    # without the part that all the tokens share


def in_text(text, word):
    """The vector of a word after reading its sentence, in the middle of the network."""
    after, _ = t.run(t.encode(text))
    place = pieces(text).index(" " + word)
    return after[8][place]


if __name__ == "__main__":
    for text in ("The kettle is broken.", "Tidal K20", " 12345678", "La tetera está rota."):
        print(len(pieces(text)), pieces(text))
    text = "The customer opened the box and found a"
    for temperature in (0, .7, 1.5):
        print(temperature, [write(text, 6, temperature, seed=s)[len(text):] for s in range(3)])
    for a, b in (("happy", "sad"), ("happy", "glad"), ("happy", "table")):
        print(a, b, round(similar(vector(a), vector(b)), 2))
