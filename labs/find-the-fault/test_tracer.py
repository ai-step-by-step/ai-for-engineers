"""What the lab says must stay true: python3 -m unittest"""
import json
import pathlib
import tempfile
import types
import unittest

import tracer


class Traces(unittest.TestCase):
    def setUp(self):
        self.path = pathlib.Path(tempfile.mkdtemp()) / "t.jsonl"
        self.tracer = tracer.Tracer(self.path)

    def read(self):
        return [json.loads(line) for line in self.path.read_text().splitlines()]

    def test_the_steps_are_inside_their_parent(self):
        with self.tracer.step("answer"):
            with self.tracer.step("search"):
                with self.tracer.step("embed"):
                    pass
            with self.tracer.step("chat"):
                pass
        [answer] = self.read()
        self.assertEqual([step["name"] for step in answer["steps"]], ["search", "chat"])
        self.assertEqual(answer["steps"][0]["steps"][0]["name"], "embed")

    def test_a_failure_is_recorded_and_still_fails(self):
        with self.assertRaises(ValueError):
            with self.tracer.step("answer"):
                with self.tracer.step("chat"):
                    raise ValueError("no")
        [answer] = self.read()
        self.assertEqual((answer["status"], answer["steps"][0]["status"]), ("error", "error"))
        self.assertIn("no", answer["steps"][0]["details"]["error"])

    def test_wrap_records_a_function_and_does_not_change_its_result(self):
        module = types.SimpleNamespace(double=lambda n: n * 2)
        self.tracer.wrap(module, "double", lambda args, result: {"in": args[0], "out": result})
        self.assertEqual(module.double(4), 8)
        self.assertEqual(self.read()[0]["details"], {"in": 4, "out": 8})


if __name__ == "__main__":
    unittest.main()
