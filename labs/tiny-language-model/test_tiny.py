"""What the lab says must stay true: python3 -m unittest"""
import unittest

import tiny

TEXT = (tiny.HERE / "text.txt").read_text()


class Tiny(unittest.TestCase):
    def test_the_probabilities_add_up_to_one(self):
        for context in range(1, 6):
            self.assertAlmostEqual(sum(tiny.next_words(tiny.train(TEXT, context), "the kettle").values()), 1)

    def test_with_a_short_context_it_forgets_the_product(self):
        model = tiny.train(TEXT, 4)
        self.assertEqual(tiny.next_words(model, "the kettle has a warranty of"), tiny.next_words(model, "the lamp has a warranty of"))

    def test_with_a_longer_context_it_is_right(self):
        model = tiny.train(TEXT, 5)
        self.assertEqual(tiny.next_words(model, "the kettle has a warranty of"), {"3": 1})
        self.assertEqual(tiny.next_words(model, "the lamp has a warranty of"), {"2": 1})

    def test_what_it_never_saw_has_no_continuation(self):
        self.assertEqual(tiny.next_words(tiny.train(TEXT, 5), "the teapot has a warranty of"), {})

    def test_it_writes_false_sentences_that_are_not_in_the_text(self):
        model = tiny.train(TEXT, 4)
        written = {tiny.write(model, "the lamp has a warranty", temperature=1, seed=seed) for seed in range(20)}
        self.assertIn("the lamp has a warranty of 3 years .", written)
        self.assertNotIn("the lamp has a warranty of 3 years .", TEXT.splitlines())

    def test_temperature_zero_always_writes_the_same(self):
        model = tiny.train(TEXT)
        self.assertEqual(len({tiny.write(model, "the kettle", 0, seed) for seed in range(10)}), 1)

    def test_the_pieces_of_a_word_make_the_word(self):
        joins = tiny.learn_pieces(TEXT, 120)
        for word in ["kettle", "kettles", "teapot", "xyz"]:
            self.assertEqual("".join(tiny.cut(word, joins)), word + "_")
        self.assertLess(len(tiny.cut("kettle", joins)), len(tiny.cut("teapot", joins)))


if __name__ == "__main__":
    unittest.main()
