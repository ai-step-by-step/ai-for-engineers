"""Runs learn.py for the pages about learning, and writes recorded.json: python3 site/simulators/learning/measure.py

It needs numpy, and takes less than a minute.
"""
import concurrent.futures
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "concepts" / "learning" / "example"))
from learn import Network, deliveries, parcels, train_line

NEW, NEW_LATE = parcels(4000, 2)
STARTS = 5


def line():
    km, minutes = deliveries(40, 1)
    per_km, base = np.polyfit(km, minutes, 1)
    best = float(np.mean((base + per_km * km - minutes) ** 2))
    far, late = deliveries(2000, 9)
    paths = {}
    for step in (0.0005, 0.01, 0.025, 0.03):
        path = train_line(km, minutes, step, 1000)
        paths[step] = [[r, *(round(v, 2) if abs(v) < 1e6 else float(f"{v:.1e}") for v in path[r])] for r in (0, 1, 2, 5, 20, 100, 300, 1000) if step != .03 or r <= 20]
    end = train_line(km, minutes, .01, 3000)[-1]
    return {"points": [[round(float(a), 2), round(float(b), 1)] for a, b in zip(km, minutes)], "best": [round(base, 2), round(per_km, 2), round(best, 2)], "end": [round(v, 2) for v in end],
            "new": round(float(np.mean(np.abs(end[0] + end[1] * far - late))), 2), "paths": paths}


def neurons(count):
    x, late = parcels(400, 1)
    found = []
    for seed in range(STARTS):
        n = Network(count, seed=seed)
        n.train(x, late)
        found.append((n.right(x, late), n.right(NEW, NEW_LATE), seed, n))
    middle = sorted(found, key=lambda f: f[1])[STARTS // 2][3]                       # the map of the one in the middle, not of the best
    side = np.arange(.25, 10, .5)
    grid = middle.predict(np.array([[km, kg] for kg in side[::-1] for km in side]))
    return {"neurons": count, "weights": middle.size, "learned": [round(100 * f[0]) for f in found], "new": [round(100 * f[1]) for f in found], "shown": round(100 * middle.right(NEW, NEW_LATE)),
            "map": "".join(str(int(9.99 * p)) for p in grid)}


def memory(count):
    """64 neurons are more than this rule needs. What happens with few examples, and with more?"""
    x, late = parcels(count, 1)
    look = lambda r, n: {"round": r, "learned": round(100 * n.right(x, late)), "new": round(100 * n.right(NEW, NEW_LATE)), "error": round(n.error(x, late), 2), "error_new": round(n.error(NEW, NEW_LATE), 2)}
    n = Network(64)
    seen = n.train(x, late, 3000, look=look, every=50)
    keep = {0, 50, 100, 200, 500, 1000, 3000}
    best = min(seen, key=lambda s: s["error_new"])
    ends = []
    for seed in range(1, STARTS):
        other = Network(64, seed=seed)
        other.train(x, late, 3000)
        ends.append(round(100 * other.right(NEW, NEW_LATE)))
    return {"examples": count, "weights": n.size, "steps": [s for s in seen if s["round"] in keep], "best": best, "ends": [seen[-1]["new"], *ends]}


def size(neurons):
    """The same 100 parcels, with a small and a large network."""
    x, late, new = *parcels(100, 1), []
    for seed in range(STARTS):
        n = Network(neurons, seed=seed)
        n.train(x, late, 3000)
        new.append(round(100 * n.right(NEW, NEW_LATE)))
    return {"neurons": neurons, "new": new}


def leak():
    """A column that somebody writes after the delivery: the calls of an angry customer."""
    luck = np.random.default_rng(5)
    calls = lambda late: np.where(late, luck.integers(1, 4, len(late)), 0)
    x, late = parcels(400, 1)
    n = Network(8, inputs=3)
    n.train(np.column_stack([x, calls(late)]), late)
    without = Network(8)
    without.train(x, late)
    return {"table": round(100 * n.right(np.column_stack([NEW, calls(NEW_LATE)]), NEW_LATE)), "use": round(100 * n.right(np.column_stack([NEW, np.zeros(len(NEW))]), NEW_LATE)),
            "without": round(100 * without.right(NEW, NEW_LATE)), "always no": round(100 * float(np.mean(~NEW_LATE)))}


def rare():
    """One of each ten parcels is late. The same network, with other limits for its probability."""
    def few(count, seed):
        x, late = parcels(count * 6, seed, surprise=0.02)
        luck = np.random.default_rng(seed + 100)
        yes, no = np.flatnonzero(late)[:count // 10], np.flatnonzero(~late)[:count - count // 10]
        keep = luck.permutation(np.concatenate([yes, no]))
        return x[keep], late[keep]
    x, late = few(1000, 1)
    new, new_late = few(4000, 2)
    n = Network(8)
    n.train(x, late)
    p, rows = n.predict(new), []
    for limit in (.05, .1, .3, .5, .7, .9):
        said = p > limit
        rows.append({"limit": limit, "warned": int(said.sum()), "found": int((said & new_late).sum()), "false": int((said & ~new_late).sum()), "right": round(100 * float(np.mean(said == new_late)), 1)})
    return {"parcels": len(new), "late": int(new_late.sum()), "always no": round(100 * float(np.mean(~new_late)), 1), "rows": rows}


def change():
    """The store buys faster bikes: now a light parcel is late only from 7 km. The model does not know."""
    x, late = parcels(400, 1)
    n = Network(8)
    n.train(x, late)
    after, after_late = parcels(4000, 3, far=7)
    again, again_late = parcels(400, 4, far=7)
    m = Network(8)
    m.train(again, again_late)
    return {"before": round(100 * n.right(NEW, NEW_LATE)), "after": round(100 * n.right(after, after_late)), "trained again": round(100 * m.right(after, after_late))}


if __name__ == "__main__":
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        jobs = {"line": pool.submit(line), "neurons": [pool.submit(neurons, c) for c in (0, 1, 2, 3, 4, 8, 32)], "memory": [pool.submit(memory, c) for c in (30, 100, 400, 1000, 4000)],
                "size": [pool.submit(size, c) for c in (8, 64)], "leak": pool.submit(leak), "rare": pool.submit(rare), "change": pool.submit(change)}
        found = {k: [j.result() for j in v] if isinstance(v, list) else v.result() for k, v in jobs.items()}
    (HERE / "recorded.json").write_text(json.dumps(found, indent=1) + "\n")
    for k, v in found.items():
        print(k, json.dumps(v)[:1500])
