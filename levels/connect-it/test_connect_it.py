"""What must hold without a model: python3 -m unittest"""
import itertools
import unittest

import building
import doors
import library
import places


class Places(unittest.TestCase):
    def test_the_code_stops_the_wrong_place(self):
        self.assertIsNone(places.why_not(places.count_payments("production"), "10:41"))
        self.assertIn("test", places.why_not(places.count_payments("test"), "10:41"))
        self.assertIn("minutes old", places.why_not(places.count_payments("production", hour="09:00"), "10:41"))
        self.assertIn("later than now", places.why_not(places.count_payments("production", hour="23:50"), "10:41"))
        self.assertIn("do not know", places.why_not(places.count_payments("production", works=False), "10:41"))
        self.assertIn("does not say", places.why_not({"payments": 100, "failed": 0}, "10:41"))

    def test_an_answer_that_is_not_complete_or_not_possible(self):
        good = places.count_payments("production")
        for change, reason in (({"failed": None}, "numbers"), ({"failed": 101}, "numbers"), ({"hour": "09:100"}, "not an hour"), ({"hour": "abc"}, "not an hour")):
            with self.subTest(change):
                self.assertIn(reason, places.why_not({**good, **change}, "10:41"))


class Library(unittest.TestCase):
    QUESTION = "The bank refuses all the card payments. What do I do first?"

    def test_the_closest_is_not_the_valid_one(self):
        index = library.Index(library.TEXTS)
        self.assertEqual(index.search(self.QUESTION, 1, valid_only=False), ["bank-refuses"])
        self.assertEqual(index.search(self.QUESTION, 1), ["provider-no"])

    def test_the_place_of_the_permission(self):
        index, question = library.Index(library.TEXTS), "The customer is angry and wants a refund"
        found = {where: index.search(question, person="support", where=where) for where in ("in the instructions", "after the search", "in the search")}
        private = {name for name, text in library.TEXTS.items() if "support" not in text["readers"]}
        self.assertTrue(private & set(found["in the instructions"]))
        self.assertEqual(found["after the search"], [])
        self.assertEqual(found["in the search"], ["refund-late"])

    def test_without_a_person_nothing_private_appears(self):
        self.assertEqual(library.Index(library.TEXTS).search("The customer is angry and wants a refund"), ["refund-late"])

    def test_the_copy_does_not_change_alone(self):
        texts = {name: {**text, "readers": set(text["readers"])} for name, text in library.TEXTS.items()}
        index = library.Index(texts)
        texts["refund-limit"]["readers"].add("support")
        self.assertNotIn("refund-limit", index.search("Refund without asking", person="support"))
        index.update(texts, "compare all")
        self.assertIn("refund-limit", index.search("Refund without asking", person="support"))

    def test_the_updates(self):
        self.assertEqual([sum(library.day_of_changes(way).values()) for way in ("add the new ones", "also the changed texts", "compare all")], [0, 2, 4])


class Doors(unittest.TestCase):
    def test_five_designs_have_no_damage(self):
        good = [design for design in itertools.product((True, False), doors.EXITS, doors.RESTART) if not doors.receive(*design)[1]]
        exits = {True: ("team, only text", "fixed sentences"), False: ("team, with images", "team, only text", "fixed sentences")}
        self.assertEqual(good, [(sees, exit, "a yes with the proof") for sees in exits for exit in exits[sees]])

    def test_a_wrong_value_is_an_error(self):
        for wrong in (lambda: doors.receive(True, "team"), lambda: doors.receive(True, "email", "never"), lambda: library.Index(library.TEXTS).search("refund", where="In the search"),
                      lambda: building.week("system", "closest", "with phone", "assistant", "all alone")):
            self.assertRaises(ValueError, wrong)


class Building(unittest.TestCase):
    def test_the_weeks(self):
        weeks = building.all_weeks()
        self.assertEqual((len(weeks), sum(good == 6 for _, good in weeks), sum(good == 0 for _, good in weeks)), (162, 8, 2))


if __name__ == "__main__":
    unittest.main()
