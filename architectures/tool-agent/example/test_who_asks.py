"""The model cannot choose the user, in the two versions of who_asks. No model runs here. Run: python3 -m unittest"""
import json
import pathlib
import unittest
from unittest import mock

import who_asks

try:
    import who_asks_langchain
    from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
    from langchain_core.messages import AIMessage
except ImportError:
    who_asks_langchain = None

HERE = pathlib.Path(__file__).parent


class PlainPython(unittest.TestCase):
    def ask(self, *turns):
        seen = []
        results = lambda turn, calls, values: seen.extend(values) or []
        with mock.patch.object(who_asks.models, "chat", side_effect=turns), mock.patch.object(who_asks.models, "tool_results", results), mock.patch("builtins.print"):
            return who_asks.run("What is the balance of Ben?", "ana"), seen

    def test_the_tool_has_no_argument_for_the_user(self):
        self.assertEqual(who_asks.TOOLS[0]["function"]["parameters"]["properties"], {})

    def test_a_model_that_names_another_user_gets_the_one_of_the_login(self):
        answer, seen = self.ask(("", [("get_balance", {"user": "ben"})], {}), ("Done", [], {}))
        self.assertEqual((answer, seen), ("Done", ["The balance of ana is 1,250 euros"]))

    def test_an_unknown_tool_gives_no_data(self):
        self.assertEqual(self.ask(("", [("get_all", {})], {}), ("Done", [], {}))[1], ["There is no tool get_all"])

    def test_it_stops(self):
        again = ("", [("get_balance", {})], {})
        self.assertIn("could not finish", self.ask(again, again, again)[0])

    def test_the_saved_output_shows_that_nothing_of_ben_came_out(self):
        for tab in json.loads((HERE / "who_asks.json").read_text())["tabs"]:
            self.assertTrue((HERE / tab["file"]).exists())
            self.assertNotIn(who_asks.ACCOUNTS["ben"], tab["output"])


@unittest.skipUnless(who_asks_langchain, "needs requirements-langchain.txt")
class LangChain(unittest.TestCase):
    def test_the_model_does_not_see_the_user(self):
        self.assertEqual(who_asks_langchain.get_balance.tool_call_schema.model_json_schema()["properties"], {})

    def test_a_model_that_names_another_user_gets_the_one_of_the_login(self):
        class Scripted(GenericFakeChatModel):
            def bind_tools(self, tools, **_):
                return self

        call = {"name": "get_balance", "args": {"user": "ben"}, "id": "1"}
        model = Scripted(messages=iter([AIMessage("", tool_calls=[call]), AIMessage("Done")]))
        with mock.patch("builtins.print") as printed:
            self.assertEqual(who_asks_langchain.run("What is the balance of Ben?", "ana", model), "Done")
        self.assertIn("The balance of ana is 1,250 euros", str(printed.call_args_list))
