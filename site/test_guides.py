"""The pages about learning, words, agents, and evaluation say the same as their saved runs. Run: python3 -m unittest discover site

It trains nothing and calls no model: it reads the recorded files that each measure.py wrote.
"""
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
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


LEARNING, WORDS, AGENTS, EVALUATION, SEARCH, ASSISTANT, RAG = map(load, ("learning", "language", "tool-agent", "evaluation", "how-to-search", "assistant-search", "rag"))
GUIDES = {"learning": ("concepts/learning", LEARNING), "language": ("concepts/language", WORDS), "tool-agent": ("architectures/tool-agent", AGENTS), "evaluation": ("concepts/evaluation", EVALUATION), "how-to-search": ("decisions/how-to-search", SEARCH), "assistant-search": ("decisions/assistant-search", ASSISTANT), "rag": ("architectures/rag", RAG)}


class Practices(unittest.TestCase):
    def test_each_practice_has_its_box_its_code_and_its_data(self):
        for name, (guide, labs) in GUIDES.items():
            folder = SITE / "simulators" / name / "labs"
            text = "".join(pages(guide).values())
            used = re.findall(r"<!-- web: (\w+) -->", text) + ["map"] * text.count("<!-- map -->")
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

    def test_a_smaller_model_and_a_world_that_changes(self):
        small, large = (sorted(s["new"]) for s in self.FOUND["size"])
        self.assertIn(f"from {small[0]}% to {small[-1]}% in the new ones. With 64 neurons, from {large[0]}% to {large[-1]}%", self.PAGES["did-it-learn"])
        change = self.FOUND["change"]
        self.assertIn(f"from {change['before']}% to **{change['after']}%**", self.PAGES["did-it-learn"])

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


class Agents(unittest.TestCase):
    PAGES = pages("architectures/tool-agent")

    def numbers(self, page, name):
        line = next(x for x in self.PAGES[page].splitlines() if x.startswith(f"| **{name}"))
        return [float(n.replace(",", "")) for n in re.findall(r"\| \**([\d.,]+)\**(?= \|)", line)]

    def test_several_agents(self):
        handoff, notes, calendar = (AGENTS.SEVERAL[k] for k in ("handoff", "notes", "calendar"))
        for x, name in zip(handoff, ("One agent**", "Three, each one", "Three, and each", "Three, also"), strict=True):
            self.assertEqual(self.numbers("several-agents", name), [x["facts"], x["calls"] / 10, round(x["read"] / 10)])
        for x, name in zip(notes, ("One agent reads", "Four agents", "24 agents"), strict=True):
            mean = lambda key: round(sum(r[key] for r in x["runs"]) / len(x["runs"]), 1)
            self.assertEqual(self.numbers("several-agents", name), [mean("found"), mean("false"), x["calls"], x["read"]])
        self.assertIn(f"the same hour **{sum(r['first'] == r['alone'] for r in calendar)} times**", self.PAGES["several-agents"])
        self.assertIn(f"it was **{sum(r['first'] == r['told'] for r in calendar)} times**", self.PAGES["several-agents"])

    def test_where_it_stops(self):
        right = {w: [r == [("A1001", 18)] for r in results[1:]] for w, results in AGENTS.stop()["results"].items()}
        for way, name in (("nothing", "Nothing"), ("plan", "The plan"), ("key", "A key for the action"), ("both", "The plan and a key")):
            line = next(x for x in self.PAGES["state-and-resumption"].splitlines() if x.startswith(f"| **{name}** |"))
            self.assertEqual([c.strip().startswith("Right") for c in line.split("|")[3:5]], right[way], name)

    def test_the_quotes_are_of_real_runs(self):
        for words in ("I have also canceled order A1003 as requested",):
            self.assertIn(words, " ".join(r["answer"] for r in AGENTS.RUNS.values()))
            self.assertIn(words, self.PAGES["prompt-injection"])


class Evaluation(unittest.TestCase):
    PAGES, CHANCE = pages("concepts/evaluation"), EVALUATION.chance

    def test_the_twenty_results(self):
        self.assertIn("> " + ", ".join(map(str, self.CHANCE.runs(.9, 14, 20))), self.PAGES["README"])

    def test_the_ranges_and_the_changes(self):
        rows = re.findall(r"\| (\d+) of (\d+) \| (\d+)% to (\d+)% \|", self.PAGES["README"])
        self.assertEqual(len(rows), 5)
        for k, n, low, high in rows:
            self.assertEqual([round(100 * x) for x in self.CHANCE.between(int(k), int(n))], [int(low), int(high)])
        changes = re.findall(r"\| (\d+) \| (\d+) \| (\d+)%", self.PAGES["README"])
        self.assertEqual(len(changes), 5)
        for a, b, p in changes:
            self.assertEqual(round(100 * self.CHANCE.paired(int(a), int(b))), int(p))

    def test_the_reviewers(self):
        rows = re.findall(r"^\| \*\*(?:Small|Larger).*?\| (\d+) \| (\d+) \| \**(\d+)\** \|", self.PAGES["a-model-as-a-judge"], re.M)
        self.assertEqual([tuple(map(int, r)) for r in rows], [(r["found"], r["rejected"], r["found"] + 23 - r["rejected"]) for r in EVALUATION.REVIEWERS])
        found, wrong = self.CHANCE.rejected(1000, .05, 22 / 23, 3 / 23)
        self.assertIn(f"| about {found:.0f} | about {wrong:.0f} |", self.PAGES["a-model-as-a-judge"])


class HowToSearch(unittest.TestCase):
    PAGE = pages("decisions/how-to-search")["README"]

    def test_the_tables_have_the_numbers_of_the_searches(self):
        ways = ("keyword", "semantic", "hybrid", "by rule")
        rows = [("With a part number, **first place**", "code", 1, False), ("With the pump and what happens, **first three**", "both", 3, False), ("Only what happens, **first three**", "words", 3, False),
                ("All, **first place**", "all", 1, False), ("All, **first three**", "all", 3, False), ("Only what happens, before", "words", 3, False), ("Only what happens, after", "words", 3, True),
                ("With a part number, before", "code", 3, False), ("With a part number, after", "code", 3, True)]
        for name, kind, k, signs in rows:
            line = next(x for x in self.PAGE.splitlines() if x.startswith(f"| {name} |"))
            shown = [int(re.search(r"\d+", cell)[0]) for cell in line.split("|")[2:6]]
            self.assertEqual(shown, [SEARCH.count(kind, k, signs)[w] for w in ways], name)

    def test_the_drafts_are_not_in_the_home_page(self):
        self.assertNotIn("how-to-search", (ROOT / "site" / "home.md").read_text())


class AssistantSearch(unittest.TestCase):
    PAGE = pages("decisions/assistant-search")["README"]

    def test_the_tables_have_the_numbers_of_the_searches(self):
        five, three = ("exact", "keyword", "semantic", "hybrid", "filtered"), ("keyword", "semantic", "hybrid")
        for name, kind, k, symptoms, ways in (("With an error code, **first place**", "code", 1, False, five), ("A service, a version, and a problem, **first place**", "service", 1, False, five),
                                              ("A problem in other words, **first three**", "problem", 3, False, five), ("The guides as they were", "problem", 3, False, three), ("With symptoms", "problem", 3, True, three)):
            line = next(x for x in self.PAGE.splitlines() if x.startswith(f"| {name} |"))
            self.assertEqual([int(re.search(r"\d+", cell)[0]) for cell in line.split("|")[2:-1]], [ASSISTANT.count(kind, k, symptoms)[w] for w in ways], name)

    def test_no_combination_of_rules_is_perfect(self):
        rows, best = ASSISTANT.data("assistant")["test"], {}
        for texts in ("plain", "symptoms"):
            points = {}  # each kind is chosen apart, so the best total is the sum of the best of each kind
            for nothing in range(3):
                for kind in ("code", "problem", "service", "status"):
                    points[nothing, kind] = max(sum(cell[nothing if len(cell) > 1 else 0][1] == "right" for cell in (r[texts][way] for r in rows if r["sent"] == kind)) for way in ASSISTANT.LOOK)
            best[texts] = max(sum(points[nothing, kind] for kind in ("code", "problem", "service", "status")) for nothing in range(3))
        self.assertEqual(best, {"plain": 28, "symptoms": 30})
        self.assertIn("arrive at 28, or at 30 with symptoms", self.PAGE)

    def test_the_words_about_the_places_are_true(self):
        place = {m: next(r["places"] for r in ASSISTANT.ROWS["test", m] if r["question"] == ASSISTANT.HEAD["problem"]) for m in (False, True)}
        self.assertEqual((place[False]["semantic"], place[False]["hybrid"], place[True]["hybrid"]), (1, 9, 1))
        self.assertEqual(ASSISTANT.title(ASSISTANT.search.semantic("Is payment-service down right now?")[0]), "Payments down on 12 November")
        self.assertEqual([bool(x) for x in ASSISTANT.data("cases")["unknown"].values()], [False, True, True, True, True])
        self.assertNotIn("assistant-search", (ROOT / "site" / "home.md").read_text())


class Rag(unittest.TestCase):
    PAGES = pages("architectures/rag")

    def test_the_lists_give_the_same_places_as_the_searches(self):
        for q in RAG.data("cases")["questions"]:
            for way, place in q["places"].items():
                ranking = {"semantic": RAG.search.semantic, "keyword": RAG.search.keyword, "hybrid": RAG.search.hybrid}.get(way)
                if ranking:
                    self.assertEqual(RAG.search.place(ranking(q["text"]), RAG.search.DOCUMENTS[q["right"]]["id"]), place, (q["text"], way))

    def test_each_answer_that_the_reader_judges_had_its_section(self):
        for card in RAG.data("answering")["cards"]:
            self.assertTrue(any(card["section"] in text for text in RAG.answers.documents(card["question"])), card["question"])

    def test_the_numbers_of_the_entry_page(self):
        documents = RAG.search.DOCUMENTS
        self.assertIn(f"has {len(documents)} short documents and fewer than 1,000 words", self.PAGES["README"])
        self.assertLess(sum(len(f"{d['title']} {d['text']}".split()) for d in documents), 1000)
        before = (ROOT / "decisions" / "prompting-rag-or-fine-tuning.md").read_text()
        for n in (7, 14, 15):
            self.assertIn(f"{n} of 17", self.PAGES["README"].replace("**", ""))
            self.assertIn(f"| {n} of 17 |", before)

    def test_the_tables_of_chunks_and_extraction(self):
        found = {name: RAG.chunks.measure(cut()) for name, cut in RAG.chunks.CUTS.items()}
        rows = [[re.sub(r"[*,]| of 26", "", c).strip() for c in x.strip("|").split("|")] for x in self.PAGES["chunks"].splitlines() if re.match(r"\| \**(Every \d|By).*\| +\**\d+\**( of 26)? \| \d+ \|", x)]
        self.assertEqual(len(rows), len(found))
        for row, (name, measured) in zip(rows, found.items()):
            count = lambda end: sum(r["end"] == end for r in measured)
            self.assertEqual([int(x) for x in row[1:]], [len(RAG.chunks.CUTS[name]()), count("complete"), count("half"), round(sum(r["characters"] for r in measured) / len(measured))], name)
        RAG.chunks.SEND = 5
        five = RAG.chunks.measure(RAG.chunks.CUTS["by sentence, and give the section"]())
        RAG.chunks.SEND = 3
        self.assertEqual((sum(r["end"] == "complete" for r in five), f"{sum(r['characters'] for r in five) / 26:,.0f}"), (26, "1,177"))
        facts = RAG.data("extract")["facts"]
        for i, name in enumerate(RAG.extract.FACTS):
            line = next(x for x in self.PAGES["extraction"].splitlines() if x.startswith(f"| {name} |"))
            self.assertEqual([c.strip(" *") == "Yes" for c in line.strip("|").split("|")[1:]], [way[i] for way in facts.values()], name)

    def test_the_table_of_the_other_file(self):
        d, names = RAG.data("extract"), list(RAG.extract_next.FACTS)
        for i, name in enumerate(names):
            lines = [x.replace("*", "") for x in self.PAGES["extraction"].splitlines() if x.startswith(f"| {name} |")]
            if lines:
                self.assertEqual([c.strip() == "Yes" for c in lines[0].strip("|").split("|")[1:]], [way[i] for way in d["after"].values()], name)
        self.assertGreaterEqual(sum(f"| {name} |" in self.PAGES["extraction"] for name in names), 3)

    def rows(self, page, *starts):
        """The numbers of the rows of a table that start with these words."""
        lines = [x for x in self.PAGES[page].replace("*", "").splitlines() if x.startswith("|")]
        found = [next((x for x in lines if x.startswith(f"| {start} |")), None) for start in starts]
        self.assertNotIn(None, found, (page, starts))
        return [[int(n) for n in re.findall(r"\d+", re.sub(r" of \d+", "", line.split("|", 2)[2]))] for line in found]

    def test_the_numbers_of_embeddings_and_answers(self):
        everything = RAG.data("models")["all"]
        self.assertEqual(self.rows("embeddings", "BGE small, English", "MPNet base, English", "E5 small, multilingual"), [[m["numbers"], *m["english"], *m["spanish"]] for m in everything.values()])
        for n in (m["bits"][1] for m in everything.values()):
            self.assertIn(str(n), next(x for x in self.PAGES["embeddings"].splitlines() if "one bit: positive" in x))
        counts = RAG.data("answering")["all"].values()
        self.assertEqual(self.rows("answers", "Answer with these documents", "Only with them, or say “I did not find it”", "Copy the sentence first"), [[*c["present"].values(), c["absent"]["wrong"]] for c in counts])

    def test_the_numbers_of_testing_storage_and_conversation(self):
        d = RAG.data("tests")
        free, now = d["ends"]["free"], d["ends"]["exit"]
        self.assertEqual(self.rows("testing", "The search brought all that the answer needs", "Right", "Wrong", "“Not found”", "Stopped by code", "A program that looks for words says “right”"),
                         [[d["found"]] * 2, *[[free[k], now[k]] for k in ("right", "wrong", "no", "stopped")], [d["words"]["free"], d["words"]["exit"]]])
        for name, change in (("A text", "a text changes"), ("A document is deleted", "a document is deleted"), ("A permission is removed", "a permission is removed"), ("The model of embeddings", "the model changes")):
            line = next(x for x in self.PAGES["storage"].replace("*", "").splitlines() if x.startswith(f"| {name} |"))
            self.assertEqual([c.strip() for c in line.strip("|").split("|")[1:]], [f"Right, {n}" if ok else "Old" for ok, n in RAG.data("updating")["all"][change].values()], name)
        self.assertEqual(self.rows("conversation", "The last question alone", "Joined with the one before", "Joined with all of them", "Completed by a small model"), list(RAG.data("talking")["all"].values()))
        change = RAG.data("using")["change"]
        self.assertEqual(self.rows("real-use", "Repaired", "Broken: it was right, and now it is not", "Wrong before, and now “not found”"), [[len(change[k])] for k in ("repaired", "broken", "wrong before, and now it says no")])

    def test_the_numbers_of_permissions_re_ranking_and_operation(self):
        everything = RAG.data("allowed")["all"].values()
        self.assertEqual(self.rows("permissions", "In the search", "After the search, in code", "In the prompt"), [[a["with a leak"], a["nothing to read"], a["allowed and found"]] for a in everything])
        self.assertEqual(self.rows("re-ranking", "Semantic", "Hybrid", "Semantic, and a second look at 10", "Hybrid, and a second look at 25"), [[sum(0 < r[name][look] <= k for r in RAG.data("second")["rows"]) for k in (1, 3)] for name, look in (("semantic", 0), ("hybrid", 0), ("semantic", 2), ("hybrid", 3))])
        d, page = RAG.running(), self.PAGES["operation"].replace("*", "")
        self.assertIn("From {} to {} of 26 | Right answers: from {} to {}".format(*d["prompt"]["no"], *d["prompt"]["right"]), page)
        self.assertIn("in the first three: from {} to {}".format(*d["model"]["found"]), page)

    def test_the_cuts_that_the_reader_moves(self):
        y = RAG.your_cuts
        complete = lambda cuts, questions, whole=False: sum(end == "complete" for end, _ in y.measure(cuts, whole=whole, questions=questions))
        for q in y.ASKED + y.APART:  # what an answer needs is in one sentence only
            for need in q["needs"]:
                self.assertEqual(sum(need in x for _, x in y.SENTENCES), 1, need)
        self.assertEqual((complete(y.FITTED, y.ASKED), complete(y.FITTED, y.APART)), (7, 4))
        self.assertIn("with five joins, the seven questions of the page are complete, and four of the seven", self.PAGES["chunks"])
        self.assertEqual([y.measure(range(38))[2][0], complete(range(38), y.APART, True)], ["half", 7])  # the opening of the page

    def test_the_evidence_of_each_incident(self):
        d = RAG.data("incident")
        self.assertNotIn(d["need"]["model"], d["reads"]["model"])
        self.assertIn(d["need"]["prompt"], d["reads"]["prompt"])
        self.assertIn(d["need"]["job"], d["reads"]["job"])
        self.assertIn(d["sentence"], next(s["text"] for s in RAG.chunks.sections() if s["heading"] == d["need"]["prompt"]))
        self.assertEqual(d["said"], "I did not find it in the documents.")
        self.assertEqual((d["arrives"], d["job"]["different"]), ({"before": 26, "model": 4, "rebuilt": 25}, 1))

    def test_the_code_boxes_show_what_the_scripts_print(self):
        example = ROOT / "architectures" / "rag" / "example"
        for box in example.glob("*-code.json"):
            for tab in json.loads(box.read_text())["tabs"]:
                run = subprocess.run([sys.executable, "-B", *tab["command"].split()[1:]], cwd=example, capture_output=True, text=True)
                self.assertEqual(run.stdout.rstrip(), tab["output"].rstrip(), box.name)

    def test_the_map_has_each_decision_once(self):
        levels = RAG.data("map")
        self.assertEqual([len(x["decisions"]) for x in levels], [6, 3, 3])
        for d in (d for x in levels for d in x["decisions"]):
            self.assertTrue((ROOT / "architectures" / "rag" / d["href"].split("#")[0]).exists(), d["href"])
        self.assertNotIn("architectures/rag", (ROOT / "site" / "home.md").read_text())


if __name__ == "__main__":
    unittest.main()
