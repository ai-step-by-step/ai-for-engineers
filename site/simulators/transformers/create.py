"""Trains the small transformer of the guide in several ways, and saves what happens in recorded-create.json. About a minute, without downloads.

pip install torch
python3 site/simulators/transformers/create.py
"""
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "concepts" / "transformers" / "example"), str(ROOT / "labs" / "tiny-language-model")]
import torch
import small
import tiny

LEARN, TEST = small.sentences()
WARRANTY = [s for s in LEARN if "warranty" in s]
SHOWN = next(s for s in TEST if "lamp" in s and "on" in s.split()).rsplit(" ", 3)[0]


def learning():
    """What the same model does while it learns."""
    seen = []

    def watch(step, model):
        if step in (0, 25, 50, 75, 100, 150, 200, 300, 400):
            with torch.no_grad():
                seen.append({"step": step, "error": round(small.error(model, LEARN).item(), 4), "new": round(small.error(model, TEST).item(), 4), "right": small.right(model, TEST),
                             "writes": small.write(model, "the lamp", 12), "next": [[w, round(p, 4)] for w, p in small.next_words(model, SHOWN, 3).items()]})
    start = time.time()
    model = small.train(LEARN, watch=watch)
    small.next_words(model, SHOWN)
    looks = [[[round(float(a), 3) for a in head[-1]] for head in block.weights[0]] for block in model.blocks]
    return {"text": SHOWN, "steps": seen, "seconds": round(time.time() - start, 1), "weights": sum(p.numel() for p in model.parameters()), "looks": looks}


def ways():
    """One thing changes each time. "known" are the sentences about the warranty that it learned, and "new" the ones set apart."""
    found = []
    for name, texts, shape in [("complete", LEARN, {}), ("one layer", LEARN, {"layers": 1}), ("without attention", LEARN, {"look": False}),
                               ("12 sentences about warranties", WARRANTY[:12] + LEARN[len(WARRANTY):], {}), ("24 sentences about warranties", WARRANTY[:24] + LEARN[len(WARRANTY):], {})]:
        rights = [small.right(small.train(texts, seed=seed, **shape), TEST) for seed in (1, 2, 3)]
        found.append({"name": name, "new": rights, "of": len(TEST)})
        print(found[-1], flush=True)
    for context in (4, 5, 12):
        counts = tiny.train("\n".join(LEARN), context)
        known, empty = 0, 0
        for s in TEST:
            options = tiny.next_words(counts, s.rsplit(" ", 3)[0])
            empty += not options
            known += bool(options) and max(options, key=options.get) == s.split()[-3]
        found.append({"name": f"counting, it sees {context} words", "new": [known], "of": len(TEST), "silent": empty})
        print(found[-1], flush=True)
    return found


def never_said():
    """The text talks about teapots, and never about their warranty."""
    return [[[w, round(p, 4)] for w, p in small.next_words(small.train(LEARN, seed=seed), f"the {small.NO_WARRANTY} has a warranty of", 3).items()] for seed in range(1, 6)]


def without_one_head():
    """Right years when one head of a trained model gives nothing, for three starts."""
    found = []
    for seed in (1, 2, 3):
        rights = {}
        for layer in (0, 1):
            for head in range(4):
                model = small.train(LEARN, seed=seed) if not rights else model
                part, wide = model.blocks[layer].qkv, 16
                start = 2 * 64 + head * wide
                kept = part.weight.data.clone(), part.bias.data.clone()
                part.weight.data[start:start + wide] = 0
                part.bias.data[start:start + wide] = 0
                rights[f"{layer + 1}.{head + 1}"] = small.right(model, TEST)
                part.weight.data, part.bias.data = kept
        found.append(rights)
        print(seed, rights, flush=True)
    return found


def other_starts():
    """Right years while it learns, for five starts."""
    found = []
    for seed in range(1, 6):
        seen = {}
        small.train(LEARN, steps=250, seed=seed, watch=lambda step, m: seen.update({step: small.right(m, TEST)}) if step in (150, 200, 250) else None)
        found.append(seen)
    return found


if __name__ == "__main__":
    found = {"learn": len(LEARN), "warranty": len(WARRANTY), "test": len(TEST), "words": len(small.WORDS), "learning": learning(), "ways": ways(), "never": never_said(), "without one head": without_one_head(), "other starts": other_starts()}
    print(json.dumps(found["learning"]["steps"], indent=0)[:3000], found["never"], found["other starts"])
    (HERE / "recorded-create.json").write_text(json.dumps(found, indent=1) + "\n")
