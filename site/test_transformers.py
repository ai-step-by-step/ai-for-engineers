"""The page about transformers says the same as the saved run of GPT-2. Run: python3 -m unittest discover site

It calls no model: it reads recorded.json, which site/simulators/transformers/measure.py wrote.
"""
import importlib.util
import json
import pathlib
import re
import unittest

SITE = pathlib.Path(__file__).resolve().parent
HERE = SITE / "simulators" / "transformers"
GUIDE = SITE.parent / "concepts" / "transformers"
PAGES = {p.name: p.read_text() for p in GUIDE.glob("*.md") if p.name != "AGENTS.md"}
PAGE = PAGES["README.md"]
spec = importlib.util.spec_from_file_location("transformers_labs", HERE / "labs.py")
labs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(labs)
FOUND = labs.FOUND
percent = lambda p: f"{p:.0%}"


class Transformers(unittest.TestCase):
    def test_each_practice_has_its_box_and_its_code(self):
        used = re.findall(r"<!-- web: (\w+) -->", "".join(PAGES.values()))
        self.assertEqual(sorted(used), sorted(p.stem for p in (HERE / "labs").glob("*.html")))
        for name in used:
            self.assertIn(f'id="{name}"', (HERE / "labs" / f"{name}.html").read_text())
            self.assertIn(f"lab('{name}'", (HERE / "labs" / f"{name}.js").read_text())
            json.dumps(labs.data(name))

    def test_the_head_that_looks_most_at_the_name_works_against_it(self):
        most = max(FOUND["heads"]["heads"], key=lambda h: h["looks"][1])
        self.assertEqual((most["layer"], most["head"]), (11, 8))
        self.assertEqual([percent(FOUND["heads"]["before"]), percent(most["looks"][1]), percent(most["after"])], ["45%", "58%", "68%"])
        self.assertEqual(len(FOUND["others"]), 10)
        self.assertTrue(all(x["after"]["11.8"] > x["before"] for x in FOUND["others"]))

    def test_the_practice_of_the_heads_has_the_three_results_and_its_text_is_true(self):
        heads = labs.heads()["heads"]
        self.assertEqual({h["change"] for h in heads}, {"up", "same", "down"})
        top = lambda h: FOUND["heads"]["tokens"][h["looks"].index(max(h["looks"]))]
        self.assertEqual([top(h) for h in heads if h["change"] == "up"], [" Mary", " Mary"])
        self.assertEqual([top(h) for h in heads if h["change"] == "down"], [" John"])

    def test_the_favorites_of_the_page(self):
        x = labs.layers()["texts"][0]
        self.assertEqual([w for w, _ in x["steps"][8:]], [" Rome", " London", " Paris", " Paris"])
        self.assertEqual([(w, percent(p)) for w, p in x["last"][:2]], [(" Paris", "7%"), (" London", "6%")])
        self.assertTrue(all(x["since"] >= 10 for x in labs.layers()["texts"]))

    def test_the_other_numbers_of_the_page(self):
        near, size = FOUND["banks"], FOUND["size"]
        self.assertEqual([f"{near['savings and river'][n]:.2f}" for n in (0, 10)] + [f"{near['savings and loan'][10]:.2f}"], ["1.00", "0.73", "0.89"])
        self.assertEqual([f"{near[k][-1]:.2f}" for k in ("savings and river", "savings and loan")], ["0.93", "0.97"])
        self.assertIn("0.93 and 0.97", PAGE)
        shares = [f"{part / size['all']:.1%}" for part in (size["tokens"] + size["places"], size["attention"], size["network"])]
        self.assertEqual(shares, ["31.7%", "22.8%", "45.5%"])
        for share in shares:
            self.assertIn(share, PAGE)

    def test_the_page_about_creating_one(self):
        page, found = PAGES["create-a-small-one.md"], labs.CREATE
        steps = {s["step"]: s for s in found["learning"]["steps"]}
        self.assertEqual((found["learn"], found["test"], found["words"], found["learning"]["weights"]), (212, 36, 45, 104512))
        self.assertEqual((f"{steps[0]['error']:.2f}", f"{steps[150]['error']:.2f}", steps[150]["right"], steps[200]["right"]), ("3.81", "0.69", 15, 36))
        ways = {w["name"]: w["new"] for w in found["ways"]}
        for name in ways:
            if not name.startswith("counting"):
                self.assertIn(", ".join(map(str, ways[name])), page, name)
        self.assertEqual([(w["new"][0], w["silent"]) for w in found["ways"] if "silent" in w], [(10, 0), (3, 4), (0, 36)])
        starts = [[s[step] for s in found["other starts"]] for step in ("150", "250")]
        self.assertIn(f"at step 150 it had {', '.join(map(str, starts[0][:4]))}, and {starts[0][4]} right", page)
        self.assertEqual(starts[1], [36] * 5)
        self.assertEqual([min(rights.values()) for rights in found["without one head"]], [32, 17, 14])
        self.assertIn("gets 32 of 36, and without any other, 36", page)
        self.assertIn("got 17 and 14", page)
        for n, options in enumerate(found["never"], 1):
            row = re.search(rf"^\| +{n} \| (\d) years?, .*?(\d+)%", page, flags=re.M)
            self.assertEqual([row[1], row[2] + "%"], [options[0][0], percent(options[0][1])])

    def test_the_page_about_long_contexts(self):
        page = PAGES["long-contexts.md"]
        for row in labs.CONTEXT["time"]:
            self.assertIn(f"| {row['tokens']:,} | {row['read']:.2f} s | {row['write']:.3f} s | {row['memory'] / 1e6:.0f} MB |", page)
        found = {(x["lines"], x["place"]): x["right"] for x in labs.CONTEXT["find"]}
        for name, place in (("start", 0), ("25%", .25), ("middle", .5), ("75%", .75), ("end", 1)):
            row = next(line for line in page.split("\n") if line.startswith("| ") and f"{name} |" in line and line.count("|") == 5)
            self.assertEqual([int(re.search(r"\d+", cell)[0]) for cell in row.split("|")[2:5]], [found[n, place] for n in (10, 40, 120)])
        total = lambda rows: sum(x["right"] for x in rows)
        self.assertEqual([total(x for x in labs.CONTEXT["find"] if x["lines"] == n) for n in (120, 10)] + [total(labs.CONTEXT["twice"])], [42, 82, 41])
        larger = [x["right"] for x in labs.CONTEXT["larger"]]
        self.assertIn(f"found {', '.join(map(str, larger[:4]))}, and {larger[4]} of 20", page)
        self.assertIn(f"{sum(larger)} of 100", page)
        cities = [city for x in labs.CONTEXT["find"] if x["lines"] == 120 for _, city in x["wrong"]]
        self.assertIn(f"In {cities.count('Lyon')} of its {len(cities)} errors", page)

    def test_the_page_about_the_ways(self):
        page, rows = PAGES["use-adapt-or-train.md"], {x["name"]: x["right"] for x in labs.WAYS}
        three = lambda name: ", ".join(str(rows[f"{name}, start {n}"]) for n in (1, 2, 3))
        for text in (three("zero"), three("adapted, 100"), f"**{rows['embeddings, 100']}**", f"embeddings got {rows['embeddings, 25']}", f"adapted model got {rows['adapted, 25, start 1']}"):
            self.assertIn(text, page)
        self.assertEqual([rows["instruct, names"], rows["instruct, rules"], rows["instruct, rules and 10 examples"]], [10, 18, 18])
        self.assertIn("and {}, {}, and {} with 12 rounds".format(*(rows[f"more: adapted, 25, 12 rounds, start {n}"] for n in (1, 2, 3))), page)
        self.assertEqual([rows[f"more: {which}, rules and 10 examples, others {n}"] for which in ("larger", "instruct") for n in (4, 9)], [31, 32, 18, 18])
        self.assertIn("it got 31 and 32", page)
        seconds = {x["name"]: x.get("seconds") for x in labs.WAYS}
        for name in ("instruct, names", "instruct, rules", "instruct, rules and 10 examples", "larger, names", "larger, rules", "larger, rules and 10 examples"):
            self.assertIn(f"| {rows[name]} | {seconds[name]:.2f} |", page, name)
        self.assertIn(f"| **{rows['embeddings, 100']}** | {seconds['embeddings, 100']:.2f} |", page)
        for name, right in (("larger, rules", 22), ("larger, rules and 10 examples", 33)):
            self.assertEqual(rows[name], right)
        self.assertEqual(labs.WAYS[5]["by team"].get("repairs") if labs.WAYS[5]["name"] == "instruct, names" else None, 3)

    def test_the_answers_of_the_page_about_assistants(self):
        page = PAGES["from-text-to-assistant.md"]
        for x in labs.ASSISTANT["asks"]:
            row = re.search(rf"^\| {re.escape(x['ask'])} \| \"(.*?)…?\" \| \"(.*?)…?\" \|", page, flags=re.M)
            if row:
                clean = lambda text: " ".join(text.split()).replace('"', "'")
                self.assertTrue(clean(x["base, text"]["writes"]).startswith(row[1].rstrip(".")))
                self.assertTrue(clean(x["instruct, chat"]["writes"]).startswith(row[2].replace("“", "'").replace("”", "'").rstrip(".")))

    def test_the_page_about_the_types(self):
        page, found = PAGES["types-of-transformers.md"], labs.KINDS
        for value in (*(f"{x:.2f}" for x in found["search"]), *(f"{x:.2f}".replace("-", "−") for x in found["order"]), f"{found['both sides']:.3f}", f"{found['only before']:.3f}"):
            self.assertIn(value, page)


if __name__ == "__main__":
    unittest.main()
