"""Asks a real model what a longer context changes, and saves it in recorded-context.json: time, memory, and facts that it misses.

pip install torch transformers
python3 site/simulators/transformers/context.py [time] [find] [twice] [larger]
"""
import json
import pathlib
import random
import statistics
import sys
import time as clock

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "concepts" / "transformers" / "example"))
import torch
import real

CITIES = "Lisbon Porto Madrid Seville Paris Lyon Rome Milan Vienna Dublin".split()
THINGS = "blue mugs,desk lamps,tea sets,steel kettles,wall clocks,glass vases,bath towels,wooden trays".split(",")
STATES = "sent,delivered,returned,cancelled".split(",")


def orders(count, seed):
    """A list where all the lines look alike, as in a real export."""
    r = random.Random(seed)
    return [{"id": f"A{i}", "count": r.randint(1, 9), "thing": r.choice(THINGS), "city": r.choice(CITIES), "state": r.choice(STATES)} for i in r.sample(range(1000, 9999), count)]


def text(rows):
    return "\n".join(f"Order {o['id']}: {o['count']} {o['thing']}, to {o['city']}, {o['state']}." for o in rows)


def wait():
    if real.DEVICE == "mps":
        torch.mps.synchronize()


@torch.no_grad()
def time(tokenizer, model):
    """Seconds to read a prompt, and to write one token more, with the memory of what it read and without it."""
    found, ids = [], tokenizer(text(orders(900, 1)), return_tensors="pt")["input_ids"].to(real.DEVICE)
    model(ids[:, :500])
    for n in (500, 1000, 2000, 4000, 8000):
        rows = []
        for _ in range(3):
            wait(); a = clock.perf_counter()
            out = model(ids[:, :n], use_cache=True, logits_to_keep=1); wait(); b = clock.perf_counter()
            cache = out.past_key_values
            size = sum(x.numel() * x.element_size() for layer in cache.layers for x in (layer.keys, layer.values))
            for i in range(10):
                model(ids[:, n + i:n + i + 1], cache=cache, use_cache=True)
            wait(); c = clock.perf_counter()
            rows.append((b - a, (c - b) / 10))
            del out, cache
        found.append({"tokens": n, "read": round(statistics.median(r[0] for r in rows), 4), "write": round(statistics.median(r[1] for r in rows), 4), "memory": size})
        print(f"{n:5} tokens   read {found[-1]['read']:5.2f} s   write one more {found[-1]['write']:.3f} s   memory {size / 1e6:3.0f} MB", flush=True)
    return found


@torch.no_grad()
def find(tokenizer, model, lines=(10, 40, 120), places=(0, .25, .5, .75, 1), times=20, twice=False):
    """The same question about one line, in different places of the list. twice: the question is before the list too."""
    found = []
    for count in lines:
        for place in places:
            right, wrong, tokens = 0, [], 0
            for seed in range(times):
                rows = orders(count, seed)
                it = rows[round(place * (count - 1))]
                question = f"To which city does order {it['id']} go? Answer only with the city."
                prompt = real.chat_text(tokenizer, (question + "\n\n" if twice else "") + f"{text(rows)}\n\n{question}")
                got = real.write(tokenizer, model, prompt, 6).strip()
                tokens = len(tokenizer(prompt)["input_ids"])
                right += it["city"] in got
                if it["city"] not in got:
                    wrong.append([it["city"], got])
            found.append({"lines": count, "tokens": tokens, "place": place, "right": right, "of": times, "wrong": wrong})
            print(f"{count:3} orders, {tokens:5} tokens, the line at {place:4.0%}:  found {right:2} of {times}" + (f"   one error: {wrong[0][1]}, and not {wrong[0][0]}" if wrong else ""), flush=True)
    return found


if __name__ == "__main__":
    file = HERE / "recorded-context.json"
    saved = json.loads(file.read_text()) if file.exists() else {}
    jobs = {"time": lambda: time(*real.load("instruct")), "find": lambda: find(*real.load("instruct")),
            "twice": lambda: find(*real.load("instruct"), lines=(120,), twice=True), "larger": lambda: find(*real.load("larger"), lines=(120,))}
    for name in sys.argv[1:] or jobs:
        saved[name] = jobs[name]()
        file.write_text(json.dumps(saved, indent=1) + "\n")
