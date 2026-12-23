"""The practices say the same as the code of the example. Run: python3 -m unittest discover site

It calls no model: it reads what the models wrote before, and computes the data of each practice again.
"""
import json
import pathlib
import random
import re
import sys
import unittest

SITE = pathlib.Path(__file__).resolve().parent
RAG = SITE / "simulators" / "basic-rag"
sys.path.insert(0, str(RAG))

import labs
import rag
import record


class BasicRag(unittest.TestCase):
    def test_each_practice_has_its_box_and_its_code(self):
        guide = SITE.parent / "architectures" / "basic-rag"
        used = [name for page in guide.glob("*.md") for name in re.findall(r"<!-- web: (\w+) -->", page.read_text())]
        self.assertEqual(sorted(used), sorted(p.stem for p in (RAG / "labs").glob("*.html")))
        for name in used:
            id = re.search(r'id="(\w+)"', (RAG / "labs" / f"{name}.html").read_text())[1]
            self.assertIn(f"lab('{id}'", (RAG / "labs" / f"{name}.js").read_text())
            json.dumps(labs.data(name))

    def test_the_right_chunk_of_each_question_exists(self):
        for q in labs.VECTORS["questions"]:
            self.assertTrue(q["right"] is None or q["right"] in labs.CHUNKS, q["id"])

    def test_the_order_of_the_questions_does_not_change_a_practice(self):
        before = {q["id"]: q for q in labs.search_()["questions"]}
        questions = labs.VECTORS["questions"][:]
        random.Random(1).shuffle(questions)
        labs.ASKED = {q["id"]: q for q in questions}
        self.assertEqual({q["id"]: q for q in labs.search_()["questions"]}, before)

    def test_every_answer_shown_passed_the_checks_of_the_example(self):
        for key, r in labs.challenge()["runs"].items():
            if r["answer"] != rag.NOT_FOUND:
                passages = [labs.RUNS["passages"][n] for n, _ in r["passages"]]
                self.assertTrue(all(rag.validate("", passages, r["draft"]).values()), key)

    def test_the_challenge_can_be_won_and_a_private_chunk_never_wins(self):
        runs, wins = labs.challenge()["runs"], []
        for name in {key.split("/", 1)[1] for key in runs}:
            found = [runs[f"{q['id']}/{name}"] for q in record.QUESTIONS]
            if not any(r["fault"] or r["exposed"] for r in found):
                wins.append(name)
        self.assertEqual(sorted(wins), ["section/3/public/official", "section/6/public/official"])
        for key, r in runs.items():
            self.assertEqual("/public/" in key, not r["exposed"] and "/public/" in key)
            self.assertIn(r["fault"], ["", "writers", "cut", "private", "amount"])

    def test_each_diagnosis_has_a_reason_for_each_option(self):
        found = labs.diagnose()
        self.assertEqual({c["start"] for c in found["cases"]}, set(found["stages"]))
        for c in found["cases"]:
            self.assertEqual({c["start"], *c["said"]}, set(found["stages"]), c["id"])
            self.assertEqual(c["start"] == "none", c["run"]["right"] and not c["run"]["exposed"], c["id"])
            self.assertEqual(c["start"] == "permissions", bool(c["run"]["exposed"]), c["id"])

    def test_the_updates_say_what_ingest_does(self):
        found = {e["id"]: e for e in labs.updating()}
        self.assertEqual({id: e["counts"]["Chunks embedded again"] for id, e in found.items()}, {"change": 4, "add": 2, "delete": 0, "permission": 2, "model": 22, "cut": 22, "nothing": 0})
        self.assertTrue(found["permission"]["before"]["customer"] and not found["permission"]["after"]["customer"])
        self.assertIsNone(found["delete"]["after"])

    def test_the_points_of_the_fusion_are_the_ones_of_the_example(self):
        for q in labs.fusion():
            for r in q["rows"]:
                self.assertAlmostEqual(r["total"], sum(1 / (60 + place) for place in r["places"] if place), places=4)
            self.assertEqual([r["total"] for r in q["rows"]], sorted((r["total"] for r in q["rows"]), reverse=True))

    def test_each_step_of_the_search_is_what_its_text_says(self):
        for c in labs.stages()["cases"]:
            before, after = c["places"]["hybrid"], c["places"]["reranked"]
            self.assertEqual("no" not in c["fix"], before > 3, c["id"])  # it can help only if the chunk is a candidate, and is not already among the 3
            self.assertEqual(bool(before), bool(after), c["id"])  # a reranker does not add chunks

    def test_a_version_that_reads_private_chunks_is_never_a_good_decision(self):
        for v in labs.improving():
            if v["changes"]["permissions"][1]:
                self.assertNotIn("yes", v["good"], v["words"])

    def test_every_part_of_the_architecture_can_appear(self):
        found = labs.building()
        used = {id for c in found["constraints"] for o in c["options"] for id in o.get("adds", {})}
        self.assertEqual(used, {p["id"] for p in found["parts"] if "base" not in p})
        self.assertTrue(all("price" in p for p in found["parts"] if p["id"] in used))
        sizes = {c["id"]: len(c["options"]) for c in found["constraints"]}
        self.assertTrue(all(n < sizes[id] for x in found["conflicts"] for id, options in x["when"].items() for n in options))

    def test_a_right_answer_with_a_private_chunk_is_detected(self):
        r = labs.run("error/section/3/all/official")
        self.assertFalse(r["fault"])
        self.assertEqual(r["exposed"], [2])
        self.assertEqual(labs.run("error/section/3/all/official", "staff")["exposed"], [])

    def test_the_drafts_show_each_kind_of_result(self):
        results = [(d["good"], all(d["checks"].values())) for d in labs.checks()]
        for kind in [(True, True), (False, False), (False, True)]:  # the last one is what no check sees
            self.assertIn(kind, results)


if __name__ == "__main__":
    unittest.main()
