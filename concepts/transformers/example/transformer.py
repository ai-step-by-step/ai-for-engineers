"""GPT-2 small in NumPy: a complete transformer that you can read.

pip install numpy regex
python3 transformer.py "The capital of France is"

The first time it downloads the model, about 550 MB, to model/. It needs no graphics card.
"""
import hashlib
import json
import pathlib
import sys
import urllib.request

import numpy as np
import regex

MODEL = pathlib.Path(__file__).parent / "model"
SOURCE = "https://huggingface.co/openai-community/gpt2/resolve/11c5a3d5811f50298f278a704980280950aedb10/"
FILES = {  # the SHA-256 of each file shows that it is the expected one
    "model.safetensors": "248dfc3911869ec493c76e65bf2fcf7f615828b0254c12b473182f0f81d3a707",
    "vocab.json": "196139668be63f3b5d6574427317ae82f612a97c5d1cdaf36ed2256dbf636783",
    "merges.txt": "1ce1664773c50f3e0cc8842619a93edc4624525b728b188a9e0be33b7726adc5",
}
LAYERS, HEADS, SIZE = 12, 12, 768


# --- The transformer ---

def run(ids, off=()):
    """The ids of the tokens go in. Their vectors come out, at the start and after each layer, with the attention.

    off: heads to turn off, such as [(9, 8)]. Here layers and heads count from 1.
    """
    n = len(ids)
    x = W["wte.weight"][ids] + W["wpe.weight"][:n]        # one vector for each token: what it is + where it is
    attention, after = [], [x]
    for layer in range(LAYERS):
        found, weights = attend(norm(x, f"h.{layer}.ln_1"), f"h.{layer}.attn",
                                [h - 1 for l, h in off if l == layer + 1])
        x = x + found                                     # each token adds what it took from the ones before
        x = x + think(norm(x, f"h.{layer}.ln_2"), f"h.{layer}.mlp")   # and what the network makes of it, alone
        attention.append(weights)
        after.append(x)
    return after, np.array(attention)                     # vectors: [layer][token], attention: [layer, head, from, to]


def attend(x, name, off=()):
    n = len(x)
    q, k, v = (part.reshape(n, HEADS, -1).transpose(1, 0, 2) for part in np.split(linear(x, f"{name}.c_attn"), 3, axis=-1))
    match = q @ k.transpose(0, 2, 1) / np.sqrt(SIZE // HEADS)      # how well each query matches each key
    match += np.triu(np.full((n, n), -1e10, np.float32), 1)        # a token cannot see the ones after it
    weights = softmax(match)                                       # each row adds up to 1
    taken = weights @ v                                            # each head takes a mix of the values
    taken[off] = 0
    return linear(taken.transpose(1, 0, 2).reshape(n, SIZE), f"{name}.c_proj"), weights


def think(x, name):
    return linear(gelu(linear(x, f"{name}.c_fc")), f"{name}.c_proj")


def scores(x):
    """A vector becomes one score, or logit, for each token of the vocabulary."""
    return norm(x, "ln_f") @ W["wte.weight"].T


def linear(x, name):
    return x @ W[f"{name}.weight"] + W[f"{name}.bias"]


def norm(x, name):
    return (x - x.mean(-1, keepdims=True)) / np.sqrt(x.var(-1, keepdims=True) + 1e-5) * W[f"{name}.weight"] + W[f"{name}.bias"]


def softmax(x):
    e = np.exp(x - x.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def gelu(x):
    return .5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + .044715 * x ** 3)))


def next_tokens(vector, count=5):
    """The most probable next tokens for a vector, with their probability."""
    p = softmax(scores(vector).astype(np.float64))
    return [(text_of(int(i)), float(p[i])) for i in np.argsort(-p)[:count]]


# --- The tokens: GPT-2 writes each byte as one visible character, and joins the pairs of its list ---

VISIBLE = [*range(33, 127), *range(161, 173), *range(174, 256)]
CHAR = {b: chr(b) for b in VISIBLE} | {b: chr(256 + i) for i, b in enumerate(b for b in range(256) if b not in VISIBLE)}
BYTE = {c: b for b, c in CHAR.items()}


def encode(text):
    ids = []
    for word in regex.findall(r"'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+", text):
        parts = [CHAR[b] for b in word.encode()]
        while len(parts) > 1:
            best = min(range(len(parts) - 1), key=lambda i: MERGES.get((parts[i], parts[i + 1]), 1e9))
            if (parts[best], parts[best + 1]) not in MERGES:
                break
            parts[best:best + 2] = [parts[best] + parts[best + 1]]
        ids += [VOCAB[p] for p in parts]
    return ids


def text_of(id):
    return bytes(BYTE[c] for c in NAMES[id]).decode("utf8", "replace")


# --- The files ---

def download():
    MODEL.mkdir(exist_ok=True)
    for name, expected in FILES.items():
        file = MODEL / name
        if not file.exists():
            print(f"Downloading {name}...", file=sys.stderr)
            urllib.request.urlretrieve(SOURCE + name, file.with_suffix(".part"))
            file.with_suffix(".part").rename(file)
        with open(file, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise SystemExit(f"{file} is not the expected file. Delete it and run this again.")


def load():
    """A safetensors file: the length of a header, the header in JSON, and the numbers."""
    data = np.memmap(MODEL / "model.safetensors", np.uint8, "r")
    size = int(data[:8].view("<u8")[0])
    header = json.loads(bytes(data[8:8 + size]))
    return {name: data[8 + size + t["data_offsets"][0]:8 + size + t["data_offsets"][1]].view("<f4").reshape(t["shape"])
            for name, t in header.items() if name != "__metadata__" and t["dtype"] == "F32"}


download()
W = load()
VOCAB = json.loads((MODEL / "vocab.json").read_text("utf8"))
NAMES = {id: name for name, id in VOCAB.items()}
MERGES = {tuple(line.split()): i for i, line in enumerate((MODEL / "merges.txt").read_text("utf8").split("\n")[1:]) if line}

if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or "The capital of France is"
    after, _ = run(encode(text))
    print("Tokens:", [text_of(i) for i in encode(text)])
    for layer, x in enumerate(after):
        print(f"{'Start' if not layer else f'Layer {layer}':9}", "  ".join(f"{word!r} {p:.0%}" for word, p in next_tokens(x[-1], 3)))
