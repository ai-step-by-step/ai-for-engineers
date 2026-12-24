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
PAGE = (SITE.parent / "concepts" / "transformers" / "README.md").read_text()
spec = importlib.util.spec_from_file_location("transformers_labs", HERE / "labs.py")
labs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(labs)
FOUND = labs.FOUND
percent = lambda p: f"{p:.0%}"


class Transformers(unittest.TestCase):
    def test_each_practice_has_its_box_and_its_code(self):
        used = re.findall(r"<!-- web: (\w+) -->", PAGE)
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
        shares = [f"{part / size['all']:.1%}" for part in (size["tokens"] + size["places"], size["attention"], size["network"])]
        self.assertEqual(shares, ["31.7%", "22.8%", "45.5%"])
        for share in shares:
            self.assertIn(share, PAGE)


if __name__ == "__main__":
    unittest.main()
