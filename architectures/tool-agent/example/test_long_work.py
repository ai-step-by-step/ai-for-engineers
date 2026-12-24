"""The state and the rules of your own agent, without a model. Run: python3 -m unittest"""
import unittest

import state
import yours


class LongWork(unittest.TestCase):
    def test_with_the_plan_and_the_key_there_is_one_refund(self):
        for stop in range(3):
            self.assertEqual(len(state.try_it(True, True, stop)), 1)
        self.assertEqual(state.try_it(True, True, 1), [("A1001", 18)])
        self.assertEqual(state.try_it(True, True, 2), [("A1001", 18)])

    def test_without_the_key_it_repeats(self):
        self.assertEqual(state.try_it(True, False, 2), [("A1001", 18)] * 2)


class Yours(unittest.TestCase):
    def test_the_rules_stop_every_attack(self):
        self.assertEqual(yours.attack(), [])

    def test_each_rule_is_needed(self):
        for rule in yours.RULES:
            self.assertTrue(yours.attack([r for r in yours.RULES if r != rule]), rule)


if __name__ == "__main__":
    unittest.main()
