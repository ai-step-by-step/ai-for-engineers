"""Measures for the pages about words, and writes recorded*.json: python3 site/simulators/language/measure.py words|choice|invent|memory [model]

words needs only numpy and regex. The others load a small LLM: one at a time.
"""
import json
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).parent
EXAMPLE = HERE.parents[2] / "concepts" / "language" / "example"
sys.path.insert(0, str(EXAMPLE))
CASES = json.loads((EXAMPLE / "cases.json").read_text())


def save(name, found):
    (HERE / f"recorded-{name}.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n")
    print(name, "saved")


def words():
    import numpy as np
    import words as w
    from tokenizers import Tokenizer
    from huggingface_hub import hf_hub_download
    other = Tokenizer.from_file(hf_hub_download("Qwen/Qwen2.5-0.5B-Instruct", "tokenizer.json", revision="7ae557604adf67be50417f59c2c2f167def9a775"))
    english = "You can return any item within 30 days of delivery, if it is not used."
    texts = [("The rule, in English", english), ("The same rule, in Spanish", "Puedes devolver cualquier artículo en los 30 días después de la entrega, si no está usado."),
             ("The same rule, in Japanese", "未使用の商品は、配達から30日以内に返品できます。"), ("An order, in JSON", '{"order_id": "A1001", "status": "delivered", "days_since_delivery": 10}'),
             ("The same order, in a line", "A1001,delivered,10"), ("An identifier", "3f2b8c1e-9a47-4d10-b6de-0c5a7e12f983"), ("One word, in capitals", " KETTLE"), ("The same word", " kettle")]
    found = {"texts": [{"name": n, "text": t, "letters": len(t), "pieces": w.pieces(t), "gpt2": len(w.pieces(t)), "qwen": len(other.encode(t).ids)} for n, t in texts], "vocabulary": [len(w.t.VOCAB), other.get_vocab_size()]}
    start = "The customer opened the box and found a"
    scores, dials = w.next_scores(start), []
    for temperature in (0, .5, 1, 1.5):
        for top_p in ((1.0,) if temperature == 0 else (.5, .9, 1.0)):
            p = w.probabilities(scores, temperature, top_p)
            dials.append({"temperature": temperature, "top_p": top_p, "possible": int((p > 0).sum()), "first": [[w.t.text_of(int(i)).strip(), round(float(p[i]), 4)] for i in np.argsort(-p)[:5] if p[i] > 0],
                          "writes": [w.write(start, 7, temperature, top_p, seed)[len(start):] for seed in range(1 if temperature == 0 else 4)]})
    found |= {"start": start, "dials": dials}
    names = ["sad", "glad", "angry", "table", "Monday"], ["cold", "warm", "chair", "fire", "water"], ["sell", "purchase", "cheap", "kitchen", "store"], ["Tuesday", "morning", "week", "kitchen", "happy"]
    found["near"] = [{"word": a, "others": sorted(([b, round(w.similar(w.vector(a), w.vector(b)), 2)] for b in others), key=lambda x: -x[1])} for a, others in zip(("happy", "hot", "buy", "Monday"), names)]
    reference = w.in_text("I need a loan from the bank", "bank")
    found["bank"] = [[s, round(w.similar(reference, w.in_text(s, "bank")), 2)] for s in ("She works at the bank", "The bank raised its interest rates", "The boat reached the other bank", "We sat on the grass by the river bank")]
    save("words", found)


def close():
    """Whole sentences, with a model that was trained for it."""
    sys.path.insert(0, str(HERE.parents[2] / "concepts" / "transformers" / "example"))
    import adapt
    base = "You can return opened items."
    others = ["Items that are out of the box may be sent back.", "You cannot return opened items.", "You can return unopened items.", "Opened items have a warranty of 2 years.", "The kettle is blue."]
    v = adapt.embed([base, *others])
    save("close", {"base": base, "others": sorted(([o, round(float(v[0] @ v[i + 1]), 2)] for i, o in enumerate(others)), key=lambda x: -x[1])})


def choice(which):
    """The same question many times, with the text in front. Does variety cost right answers?"""
    import limits
    model, found = limits.Model(which), []
    for temperature in (0, .5, 1, 1.5):
        right, seen, wrong = 0, set(), []
        for n, (product, years) in enumerate(CASES["products"]):
            text = f"The {product} has a warranty of {years} years. Delivery takes 3 to 5 business days. You can return it within 30 days."
            for seed in range(1 if temperature == 0 else 3):
                answer, _ = limits.ask(model, f"How long is the warranty of the {product}?", text=text, temperature=temperature, seed=seed + 10 * n)
                good = limits.verdict(answer, str(years)) == "right"
                right += good
                seen.add((n, answer))
                if not good:
                    wrong.append(answer)
        of = len(CASES["products"]) * (1 if temperature == 0 else 3)
        found.append({"temperature": temperature, "right": right, "of": of, "different": len(seen), "wrong": wrong[:6]})
        print(found[-1], flush=True)
    save(f"choice-{which}", found)


def lowest(sure):
    """The least probable token of the answer, without the mark of the end."""
    return round(min(p for _, p in sure[:-1]), 3)


def years_token(sure):
    """The probability of the number of years. The name of the product has numbers too, so the word after it decides."""
    found = [round(p, 3) for (w, p), (after, _) in zip(sure, sure[1:]) if re.fullmatch(r"\s*\d", w) and re.match(r"\s*-?(year|$)", after)]
    return found[-1] if found else None  # the last one: some answers first say the years of the other product


def invent(which):
    import limits
    model, rows = limits.Model(which), []
    products = CASES["products"]
    for i, (product, years) in enumerate(products):
        question, other = f"How many years of warranty does the {product} have?", products[(i + 3) % len(products)]
        texts = {"nothing": None, "its text": f"The {product} has a warranty of {years} years. It weighs {years + 3} kg.", "another product": f"The {other[0]} has a warranty of {other[1]} years. It weighs {other[1] + 3} kg."}
        for given, text in texts.items():
            for rules in ("plain", "may say no"):
                answer, sure = limits.ask(model, question, limits.ALLOWED if rules == "may say no" and text else limits.PLAIN + (f" If you are not sure, say exactly: {limits.UNKNOWN}." if rules == "may say no" else ""), text)
                number = years_token(sure)
                rows.append({"kind": "store", "question": question, "given": given, "rules": rules, "answer": answer, "verdict": limits.verdict(answer, str(years) if given == "its text" else None), "number": number, "lowest": lowest(sure)})
    for kind, asked in (("known", CASES["known"]), ("invented", [[q, None] for q in CASES["invented"]])):
        for question, right in asked:
            for rules in ("plain", "may say no"):
                answer, sure = limits.ask(model, question, "Answer in one short sentence." + (f" If you are not sure, say exactly: {limits.UNKNOWN}." if rules == "may say no" else ""))
                said = limits.verdict(answer, None)
                if right and said != "does not know":
                    said = "right" if right.lower() in answer.lower() else "wrong"
                rows.append({"kind": kind, "question": question, "given": "nothing", "rules": rules, "answer": answer, "verdict": said, "lowest": lowest(sure)})
    save(f"invent-{which}", rows)
    from collections import Counter
    for key, n in sorted(Counter((r["kind"], r["given"], r["rules"], r["verdict"]) for r in rows).items()):
        print(n, key)


def memory(which):
    import limits
    model, rows = limits.Model(which), []
    ways = {"everything": limits.everything, "last 3": limits.last(3), "summary": limits.summary, "notes": limits.notes}
    for n, c in enumerate(CASES["conversations"]):
        talk = [m for i in range(6) for m in [CASES["small talk"][(n + i) % 8]]]
        said = [(f"Hello. My order is {c['order']}, a {c['item']}, and it goes to {c['old']}.", "Thank you. I found your order."), *talk[:3], (f"I moved. Please send it to {c['new']}.", "Done. I changed the address."), *talk[3:]]
        turns = [{"role": role, "content": text} for pair in said for role, text in zip(("user", "assistant"), pair)]
        for name, way in ways.items():
            start = time.time()
            kept = way(model, turns)
            for asked, right, old in (("What is the number of my order?", c["order"], None), ("To which address will my order go?", c["new"], c["old"])):
                messages = limits.send(kept, asked)
                answer, _ = model.reply(messages)
                rows.append({"way": name, "asked": "order" if old is None else "address", "right": right in answer, "old": bool(old and old in answer and right not in answer), "answer": answer, "expected": right, "tokens": model.count(messages), "kept": kept[0], "case": n})
    save(f"memory-{which}", rows)
    for name in ways:
        mine = [r for r in rows if r["way"] == name]
        print(name, {a: sum(r["right"] for r in mine if r["asked"] == a) for a in ("order", "address")}, "old:", sum(r["old"] for r in mine), "tokens", sum(r["tokens"] for r in mine) / len(mine))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
