"""Run: python3 -m unittest"""
import unittest

import chance


class Chance(unittest.TestCase):
    def test_all_the_results_together_are_certain(self):
        self.assertAlmostEqual(chance.at_least(14, 0, .9), 1)
        self.assertAlmostEqual(chance.same_system(14, .9, 0), 1)

    def test_more_tests_give_a_smaller_range(self):
        size = lambda k, n: chance.between(k, n)[1] - chance.between(k, n)[0]
        self.assertGreater(size(9, 10), size(90, 100))
        self.assertGreater(size(90, 100), size(900, 1000))

    def test_the_range_contains_the_real_value_about_95_of_100_times(self):
        ranges = [chance.between(k, 50) for k in chance.runs(.9, 50, 4000)]
        inside = sum(low <= .9 <= high for low, high in ranges) / len(ranges)
        self.assertTrue(.92 < inside < .98, inside)

    def test_no_change_is_no_proof(self):
        self.assertEqual(chance.paired(0, 0), 1)
        self.assertEqual(chance.paired(3, 3), 1)
        self.assertAlmostEqual(chance.paired(6, 0), 2 * .5**6)


if __name__ == "__main__":
    unittest.main()
