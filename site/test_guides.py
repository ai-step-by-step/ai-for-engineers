"""The pages about learning and about words say the same as their saved runs. Run: python3 -m unittest discover site

It trains nothing and calls no model: it reads the recorded files that each measure.py wrote.
"""
import importlib.util
import json
import pathlib
import re
import unittest

SITE = pathlib.Path(__file__).resolve().parent
ROOT = SITE.parent


def load(name):
    spec = importlib.util.spec_from_file_location(f"{name}_labs", SITE / "simulators" / name / "labs.py")
    labs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(labs)
    return labs


def pages(guide):
    return {p.stem: p.read_text() for p in (ROOT / guide).glob("*.md") if p.name != "AGENTS.md"}


LEARNING, WORDS = load("learning"), load("language")
GUIDES = {"learning": ("concepts/learning", LEARNING), "language": ("concepts/language", WORDS)}


class Practices(unittest.TestCase):
    def test_each_practice_has_its_box_its_code_and_its_data(self):
        for name, (guide, labs) in GUIDES.items():
            folder = SITE / "simulators" / name / "labs"
            used = re.findall(r"<!-- web: (\w+) -->", "".join(pages(guide).values()))
            self.assertEqual(sorted(used), sorted(p.stem for p in folder.glob("*.html")), name)
            for lab in used:
                self.assertIn(f'id="{lab}"', (folder / f"{lab}.html").read_text())
                self.assertIn(f"lab('{lab}'", (folder / f"{lab}.js").read_text())
                json.dumps(labs.data(lab))


class Learning(unittest.TestCase):
    PAGES, FOUND = pages("concepts/learning"), LEARNING.FOUND

    def test_the_rounds_of_the_line(self):
        for r, base, per_km, error in self.FOUND["line"]["paths"]["0.01"]:
            if r in (0, 1, 100, 1000):
                self.assertIn(f"| {r:,} | {base:.1f} | {per_km:.1f} | {error:,.1f} |", self.PAGES["README"])

    def test_memory(self):
        steps = {s["round"]: s for s in LEARNING.MEMORY[100]["steps"]}
        for r in (50, 100, 500, 3000):
            row = re.search(rf"\| \**{r:,}\** \| \**(\d+)%\** \| \**(\d+)%\** \|", self.PAGES["did-it-learn"])
            self.assertEqual([int(x) for x in row.groups()], [steps[r]["learned"], steps[r]["new"]])

    def test_the_limits_of_the_rare_case(self):
        rare = self.FOUND["rare"]
        for row in rare["rows"]:
            found = re.search(rf"\| \**{row['limit']:.0%}\** \| \**([\d,]+)\** \| \**(\d+)\** \| \**(\d+)\** \|", self.PAGES["did-it-learn"])
            if found:
                self.assertEqual(int(found[2]), row["found"])
        self.assertEqual(rare["late"], 400)


class Words(unittest.TestCase):
    PAGES = pages("concepts/language")

    def test_the_tokens_of_the_table(self):
        for x in WORDS.WORDS["texts"][:6]:
            self.assertRegex(self.PAGES["README"], rf"\| {x['letters']} \| {x['gpt2']} \| {x['qwen']} \|")

    def test_the_first_tokens_and_the_controls(self):
        full = next(d for d in WORDS.WORDS["dials"] if d["temperature"] == 1 and d["top_p"] == 1)
        for word, p in full["first"]:
            self.assertIn(f"| ` {word}` | {p:.1%} |", self.PAGES["how-a-language-model-writes"])
        for d in WORDS.CHOICE:
            self.assertIn(f"| {d['temperature']} | {d['right']} of {d['of']} | {d['different']} |", self.PAGES["how-a-language-model-writes"])

    def test_the_neighbors(self):
        for w in WORDS.WORDS["near"]:
            for other, s in w["others"]:
                self.assertIn(f"{other} {s:.2f}".replace(" 0.", " ."), self.PAGES["embeddings"])
        for _, s in WORDS.CLOSE["others"] + WORDS.WORDS["bank"]:
            self.assertIn(f"| .{round(100 * s):02} |", self.PAGES["embeddings"])

    def test_the_false_answers(self):
        false = {(m, r["given"], r["rules"]): r["count"]["invents"] for m in WORDS.MODELS for r in WORDS.invent(m)}
        for given, words in (("nothing", "Nothing"), ("another product", "The text of another product"), ("its text", "The right text")):
            row = [false[m, given, rules] for m in WORDS.MODELS for rules in ("plain", "may say no")]
            line = next(x for x in self.PAGES["why-it-invents"].splitlines() if x.startswith(f"| **{words}**"))
            self.assertEqual([int(n) for n in re.findall(r"\| \**(\d+)\**(?= \|)", line)], row)

    def test_what_each_way_remembers(self):
        page = self.PAGES["context-and-memory"]
        for w in WORDS.memory("instruct"):
            self.assertRegex(page, rf"\| {w['tokens']} \| {w['order']} of 8 \| {w['address']} of 8 \| \**{w['old']}\** \|")
        larger = WORDS.memory("larger")
        self.assertIn("the addresses were better: {}, {}, {}, and {} of 8".format(*(w["address"] for w in larger)), page)
        self.assertEqual([w["order"] for w in larger], [8, 0, 0, 8])


if __name__ == "__main__":
    unittest.main()
