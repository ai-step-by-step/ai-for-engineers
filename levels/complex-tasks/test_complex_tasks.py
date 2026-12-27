"""What must hold without a model: python3 -m unittest"""
import unittest

import fund
import lessons
import plan
import relay
import resend


class Review(unittest.TestCase):
    def test_the_tests_are_green_and_the_program_is_wrong(self):
        self.assertTrue(all(resend.tests_of_the_agent().values()))
        self.assertEqual(resend.charge(costs=100), [80])
        bank, orders = resend.the_29(lessons.recorded("review"))
        self.assertEqual([charge["order"] for charge in bank if charge["amount"] != orders[charge["order"]]["total"]], [2070, 2099, 2117])


class Plan(unittest.TestCase):
    def end(self, waits):
        return max(end for _, end in plan.times(waits).values())

    def test_the_times(self):
        self.assertEqual((self.end(plan.IN_A_LINE), self.end(plan.NEEDS)), (22, 17))
        self.assertEqual(plan.does_not_wait(plan.IN_A_LINE) + plan.does_not_wait(plan.NEEDS), [])

    def test_each_need_is_missed(self):
        for step, needs in plan.NEEDS.items():
            for need in needs:
                without = {**plan.NEEDS, step: [other for other in needs if other != need]}
                self.assertIn((step, need), plan.does_not_wait(without))

    def test_a_circle_is_an_error(self):
        with self.assertRaises(ValueError):
            plan.times({"test": ["list"], "list": ["test"]})

    def test_a_misspelled_step_is_named(self):
        for wrong in ({"lok": ["list"]}, {"look": ["lists"]}, {"look": "list"}):
            with self.assertRaisesRegex(ValueError, "lok|lists|Write a list"):
                plan.times(wrong)


class Fund(unittest.TestCase):
    def setUp(self):
        self.data = lessons.recorded("fund")
        self.letters, self.notes = self.data["letters"], fund.read(self.data["letters"])

    def test_one_place_decides_like_our_list(self):
        result = fund.decide(self.notes)
        self.assertEqual([result[letter[0]] for letter in self.letters], [letter[3] for letter in self.letters])
        self.assertEqual(fund.euros(result, self.letters), 9420)
        self.assertEqual((fund.must_wait(self.notes), fund.paid_twice(result, self.notes)), ([2, 9], []))

    def test_three_places_do_what_the_three_agents_did(self):
        result = {}
        for start in (0, 8, 16):
            result |= fund.decide(fund.read(self.letters[start:start + 8]))
        self.assertEqual(fund.paid_twice(result, self.notes), ["Ivo Petrov", "Marta Gil", "Rosa Blum"])
        self.assertEqual({str(letter): what for letter, what in result.items()}, self.data["ways"]["code"]["d"])


class Relay(unittest.TestCase):
    def test_each_message_has_its_six_facts(self):
        for message, facts in relay.MESSAGES:
            self.assertEqual(sum(relay.arrive(message, facts).values()), 6)

    def test_an_added_hour_is_found(self):
        self.assertEqual(relay.added_hours("On Friday at 4:00 PM", "On Friday, please"), ["4:00 pm"])
        self.assertEqual(relay.added_hours("Order 48213, on Friday at 4 pm", "Friday, 4 pm"), [])


if __name__ == "__main__":
    unittest.main()
