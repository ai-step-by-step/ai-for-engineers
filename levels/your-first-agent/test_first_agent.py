"""What must hold with any model: python3 -m unittest. It needs no model."""
import json
import pathlib
import unittest

import agent
import check
import shop
import work

RECORDED = json.loads((pathlib.Path(__file__).parent / "recorded.json").read_text())


class Scripted:
    """A model replaced by a list: tools to ask for, or a text. At the end it repeats the last one."""

    def __init__(self, *answers):
        self.answers, self.received = list(answers), []

    def step(self, messages, cards):
        self.received.append(list(messages))
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(answer, Exception):
            raise answer
        return ("", answer, {"role": "assistant"}) if isinstance(answer, list) else (answer, [], {"role": "assistant", "content": answer})

    def tool_results(self, said, calls, results):
        return [{"role": "tool", "content": result} for result in results]


def read(*shops):
    return [("read", {"shop": name}) for name in shops]


class Loop(unittest.TestCase):
    def test_done_when_nothing_is_missing(self):
        record = agent.run(agent.reports(["Lugo", "Jaca"]), Scripted(read("Lugo", "Jaca"), "Done."))
        self.assertEqual((record["missing"], record["returned"], record["message"]), ([], 0, "Done."))
        self.assertIn("nothing missing", record["stopped"])

    def test_a_false_done_goes_back_with_the_names(self):
        model = Scripted(read("Lugo"), "I read all.", read("Jaca"), "Now yes.")
        record = agent.run(agent.reports(["Lugo", "Jaca"]), model)
        self.assertIn("Jaca", model.received[2][-1]["content"])
        self.assertEqual((record["missing"], record["returned"]), ([], 1))

    def test_no_progress_goes_to_a_person(self):
        record = agent.run(agent.reports(["Lugo", "Jaca"]), Scripted(read("Lugo"), "I read all."))
        self.assertEqual((record["stopped"], record["missing"], record["returned"]), ("sent back 2 times, and something is still missing: a person must look", ["Jaca"], 2))

    def test_the_limit_is_not_called_done(self):
        record = agent.run(agent.reports(["Lugo", "Jaca"]), Scripted(read("Lugo")), max_turns=3)
        self.assertEqual((record["stopped"], record["missing"]), ("limit of 3 turns", ["Jaca"]))

    def test_a_cut_answer_is_not_used(self):
        record = agent.run(agent.reports(["Lugo"]), Scripted(RuntimeError("The answer was cut")))
        self.assertEqual((record["stopped"], record["steps"], record["missing"]), ("The answer was cut", [], ["Lugo"]))

    def test_wrong_requests_get_an_answer(self):
        record = agent.run(agent.alert("tax-number"), Scripted([("repair", {}), ("look", {"where": "x"}), ("look", {"place": "log cats"})], "Done."), max_turns=1)
        results = [step["result"] for step in record["steps"]]
        self.assertIn("no tool called", results[0])
        self.assertIn("arguments are not right", results[1])
        self.assertIn("log templates", results[2])

    def test_a_failed_request_is_not_work_done(self):
        model = Scripted([("read", {"shop": "Jaca", "day": 1})], "I read it.")
        self.assertEqual(agent.run(agent.reports(["Jaca"]), model)["missing"], ["Jaca"])
        record = agent.run(agent.alert("euro-prices"), Scripted([("propose", {"cause": "a"}), ("look", {"place": "notices Monex"})], "Saved."))
        self.assertEqual((record["saved"], check.places(record), record["returned"]), ([], [], 2))

    def test_without_a_check_the_code_does_not_say_that_it_is_complete(self):
        record = agent.run(agent.customers(work.search_quiet), Scripted("All."))
        self.assertIn("no check", record["stopped"])
        self.assertIn("no check", agent.run(agent.reports(["Lugo"], counts=False), Scripted("All."))["stopped"])

    def test_a_tool_that_fails_does_not_erase_the_record(self):
        job = agent.reports(["Lugo"])

        def broken(record, shop):
            raise ConnectionError("no answer")

        job.functions["read"] = broken
        record = agent.run(job, Scripted(read("Lugo"), "I read it."))
        self.assertIn("The tool failed: no answer", record["steps"][0]["result"])
        self.assertEqual(record["missing"], ["Lugo"])

    def test_the_letters_sent_count_each_call(self):
        model = Scripted([("look", {"place": "status"})], [("propose", {"cause": "a", "repair": "b"})], "Saved.")
        read_by, sent = check.read_and_sent("tax-number", agent.run(agent.alert("tax-number"), model))
        self.assertEqual(sent, 2 * read_by)


class Tools(unittest.TestCase):
    def test_a_proposal_waits_and_the_broken_tool_saves_nothing(self):
        ask = [("propose", {"cause": "a", "repair": "b"})]
        self.assertEqual(len(agent.run(agent.alert("euro-prices"), Scripted(ask, "Saved."))["saved"]), 1)
        self.assertEqual(agent.run(agent.alert("euro-prices", saves=False), Scripted(ask, "Saved."))["saved"], [])

    def test_one_decision_for_each_alert(self):
        good, empty, end = {"cause": "a", "repair": "b"}, {"cause": " ", "repair": "b"}, {"reason": "c"}
        record = agent.run(agent.alert("euro-prices"), Scripted([("propose", empty), ("propose", good), ("propose", good), ("close", end)], "Saved."))
        self.assertEqual(([step["ok"] for step in record["steps"]], len(record["saved"])), ([False, True, False, False], 1))
        record = agent.run(agent.alert("few-orders"), Scripted([("close", end), ("propose", good)], "Closed."))
        self.assertEqual(([step["ok"] for step in record["steps"]], record["saved"]), ([True, False], []))

    def test_after_the_last_result_it_does_not_say_that_there_is_nothing(self):
        for after in (61, 100, -1):
            self.assertIn("There are 61 results", work.search_clear("failed", after))
        self.assertIn("No results", work.search_clear("lobster"))

    def test_the_clear_search_reaches_all(self):
        self.assertEqual(len(work.named(work.search_quiet("failed"))), 37)
        both = work.search_clear("failed") + work.search_clear("failed", 37)
        self.assertEqual(len(work.named(both)), 61)
        self.assertIn("37 of 61", both)
        self.assertIn("There are no more", both)


class Numbers(unittest.TestCase):
    """The numbers of the lessons."""

    def test_the_runs_say_what_the_lessons_say(self):
        self.assertEqual([len(work.named(run["message"])) for run in RECORDED["quiet search"]], [37, 37, 61])
        self.assertEqual({name: len(set(run["opened"])) for name, run in RECORDED["reports"].items()}, {"cut": 10, "sent back": 10, "twenty": 13, "forty": 40, "limit": 25})
        read, sent = zip(*(check.read_and_sent(day, run) for day, run in RECORDED["agent"].items()))
        self.assertEqual((min(read), max(read), min(sent), max(sent)), (2001, 6019, 4002, 32314))
        self.assertTrue(all(check.proof(day, run) for day, run in RECORDED["agent"].items()))

    def test_the_rule_pays_twice_until_it_sees_the_two_systems(self):
        right = {invoice: "hold" if invoice in work.HOLD else "pay" for _, invoice, _ in work.INVOICES}
        for search, good, twice in ((work.paid_new, 5, 2030), (work.paid_both, 7, 0)):
            said = {invoice: work.rule(invoice, search) for invoice in right}
            self.assertEqual(sum(said[i] == right[i] for i in right), good)
            self.assertEqual(sum(amount for _, i, amount in work.INVOICES if said[i] == "pay" and i in work.HOLD), twice)

    def test_a_lazy_program_does_well_in_a_bad_test(self):
        nothing = [day for day in shop.DAYS if shop.ALERTS[day].kind == "nothing"]
        self.assertEqual(check.grade(check.does_nothing, nothing), (3, 0))
        self.assertEqual(check.grade(check.always_undoes, shop.DAYS), (6, 0))


if __name__ == "__main__":
    unittest.main()
