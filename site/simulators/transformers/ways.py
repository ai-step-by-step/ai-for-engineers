"""Does one task in several ways, from using a model to training one from zero, and saves it in recorded-ways.json. About three minutes, after the downloads.

pip install torch transformers
python3 site/simulators/transformers/ways.py
python3 site/simulators/transformers/ways.py more     other examples, 12 rounds, and the time of the embeddings: run it after the first
"""
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "concepts" / "transformers" / "example"))
import adapt
import real

MESSAGES, RIGHT = [m for m, _ in adapt.TEST], [t for _, t in adapt.TEST]
FEW = adapt.LEARN[::4]     # 25 messages, 5 of each team
FACT = "What is the capital of France?"
found = []


def save(name, got, **more):
    row = {"name": name, "right": sum(a == b for a, b in zip(got, RIGHT)), "of": len(RIGHT), "by team": {team: sum(a == b == team for a, b in zip(got, RIGHT)) for team in adapt.TEAMS}, "answers": got, **more}
    found.append(row)
    print(f"{name:40} {row['right']} of {row['of']}", more, row["by team"], flush=True)
    (HERE / "recorded-ways.json").write_text(json.dumps(found, indent=1) + "\n")


def use(which):
    tokenizer, model = real.load(which)
    for name, rules, examples in (("names", adapt.SHORT, ()), ("rules", adapt.RULES, ()), ("rules and 10 examples", adapt.RULES, adapt.two_of_each())):
        got, each = timed(lambda: adapt.answers(tokenizer, model, MESSAGES, rules, examples))
        save(f"{which}, {name}", got, seconds=each)


def timed(work):
    start = time.time()
    got = work()
    return got, round((time.time() - start) / len(MESSAGES), 3)


if __name__ == "__main__":
    if sys.argv[1:] == ["more"]:        # what changes with the 10 examples and with the training. Keeps the rest
        found += [row for row in json.loads((HERE / "recorded-ways.json").read_text()) if not row["name"].startswith(("more", "time"))]
        for which in ("instruct", "larger"):
            tokenizer, model = real.load(which)
            for first in (4, 9):
                save(f"more: {which}, rules and 10 examples, others {first}", adapt.answers(tokenizer, model, MESSAGES, adapt.RULES, adapt.two_of_each(first)))
        for seed in (1, 2, 3):
            tokenizer, model = real.load("instruct")
            adapt.adapt(tokenizer, model, FEW, rounds=12, seed=seed)
            got, each = timed(lambda: adapt.answers(tokenizer, model, MESSAGES, adapt.SHORT))
            save(f"more: adapted, 25, 12 rounds, start {seed}", got, seconds=each)
        from transformers import AutoModel, AutoTokenizer
        name = "BAAI/bge-small-en-v1.5"
        tokenizer, model = AutoTokenizer.from_pretrained(name), AutoModel.from_pretrained(name).eval()
        def one_by_one():
            with real.torch.no_grad():
                return [model(**tokenizer(m, return_tensors="pt")).last_hidden_state[0, 0] for m in MESSAGES]
        one_by_one()
        next(row for row in found if row["name"] == "embeddings, 100")["seconds"] = timed(one_by_one)[1]
        (HERE / "recorded-ways.json").write_text(json.dumps(found, indent=1) + "\n")
        sys.exit()
    if sys.argv[1:] == ["larger"]:      # only the larger model, and keep the rest
        found += [row for row in json.loads((HERE / "recorded-ways.json").read_text()) if not row["name"].startswith("larger")]
        use("larger")
        sys.exit()
    assert not {m for m, _ in adapt.LEARN} & set(MESSAGES)
    for seed in (1, 2, 3):
        save(f"zero, start {seed}", adapt.from_zero(MESSAGES, seed=seed))
    save("embeddings, 100", adapt.by_meaning(MESSAGES))
    save("embeddings, 25", adapt.by_meaning(MESSAGES, FEW))
    use("instruct")
    for name, examples, seed in (("100", adapt.LEARN, 1), ("100", adapt.LEARN, 2), ("100", adapt.LEARN, 3), ("25", FEW, 1)):
        tokenizer, model = real.load("instruct")
        start = time.time()
        weights = adapt.adapt(tokenizer, model, examples, seed=seed)
        took = round(time.time() - start)
        save(f"adapted, {name}, start {seed}", adapt.answers(tokenizer, model, MESSAGES, adapt.SHORT), weights=weights, training=took,
             all=sum(p.numel() for p in model.parameters()) - weights, after=real.write(tokenizer, model, real.chat_text(tokenizer, FACT), 20))
    use("larger")
