"""What each provider receives and returns, without calling any of them. Run: python3 -m unittest

The tests of Claude use its real package against a small server on this computer.
Without the package, they are skipped.
"""
import http.server
import importlib.util
import json
import os
import threading
import unittest
from unittest import mock

import providers
import ready
import with_claude
import with_ollama

TOOL = {"type": "function", "function": {"name": "find_order", "description": "Find an order.", "parameters": {
    "type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}}}
SCHEMA = {"type": "object", "required": ["score"], "properties": {"score": {"type": "integer", "minimum": 1, "maximum": 3}}}
QUESTION = [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "Where is A1?"}]


class Ollama(unittest.TestCase):
    def ask(self, reply, **extra):
        with mock.patch.object(with_ollama, "post", return_value=reply) as post:
            result = with_ollama.ask("ollama", "a-model", QUESTION, **extra)
        self.body = post.call_args.args[1]
        return result

    def test_a_cut_answer_is_an_error(self):
        with self.assertRaises(RuntimeError):
            self.ask({"done_reason": "length", "message": {"content": ""}})

    def test_the_context_has_a_limit(self):
        self.ask({"message": {"content": "Hello"}})
        self.assertEqual(self.body["options"]["num_ctx"], 8192)

    def test_tools(self):
        reply = {"message": {"content": "", "tool_calls": [{"function": {"name": "find_order", "arguments": {"order_id": "A1"}}}]}}
        text, calls, turn = self.ask(reply, tools=[TOOL])
        self.assertEqual(calls, [("find_order", {"order_id": "A1"})])
        self.assertEqual(with_ollama.tool_results(turn, calls, [{"result": "sent"}]),
                         [{"role": "tool", "tool_name": "find_order", "content": '{"result": "sent"}'}])


class ClosedSchema(unittest.TestCase):
    def test_objects_are_closed_and_limits_become_a_list(self):
        schema = with_claude.closed({"type": "array", "items": SCHEMA})
        self.assertIs(schema["items"]["additionalProperties"], False)
        self.assertEqual(schema["items"]["properties"]["score"], {"type": "integer", "enum": [1, 2, 3]})

    def test_the_original_does_not_change(self):
        with_claude.closed(SCHEMA)
        self.assertNotIn("additionalProperties", SCHEMA)


class Server(http.server.BaseHTTPRequestHandler):
    """It keeps each request and returns the replies in order."""

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append({"path": self.path, "headers": dict(self.headers), "body": body})
        data = json.dumps(self.server.replies.pop(0)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def reply(stop_reason, *blocks):
    return {"id": "msg_1", "type": "message", "role": "assistant", "model": "a-model", "content": list(blocks),
            "stop_reason": stop_reason, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}


THINKING = {"type": "thinking", "thinking": "", "signature": "abc"}
CALL = {"type": "tool_use", "id": "toolu_1", "name": "find_order", "input": {"order_id": "A1"}}
TEXT = {"type": "text", "text": "It was sent."}


@unittest.skipUnless(importlib.util.find_spec("anthropic") and importlib.util.find_spec("boto3"), with_claude.INSTALL)
class Claude(unittest.TestCase):
    def setUp(self):
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
        self.server.requests, self.server.replies = [], []
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        url = f"http://127.0.0.1:{self.server.server_port}"
        # Invented credentials, and no file of the person: these tests cannot reach a real account.
        invented = {"HOME": "/nonexistent", "PATH": os.environ["PATH"], "ANTHROPIC_API_KEY": "invented", "ANTHROPIC_BASE_URL": url,
                    "ANTHROPIC_BEDROCK_MANTLE_BASE_URL": url, "ANTHROPIC_BEDROCK_BASE_URL": url, "AWS_REGION": "us-east-1", "AWS_ACCESS_KEY_ID": "invented",
                    "AWS_SECRET_ACCESS_KEY": "invented", "AWS_ENDPOINT_URL_BEDROCK_RUNTIME": url, "AWS_CONFIG_FILE": "/nonexistent",
                    "AWS_SHARED_CREDENTIALS_FILE": "/nonexistent", "AWS_EC2_METADATA_DISABLED": "true"}
        environment = mock.patch.dict(os.environ, invented, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        for cached in (with_claude.client, with_claude.runtime):
            cached.cache_clear()
            self.addCleanup(cached.cache_clear)

    def test_both_clients_send_the_same_request(self):
        for provider in ("anthropic", "bedrock"):
            self.server.replies.append(reply("end_turn", THINKING, TEXT))
            self.assertEqual(with_claude.ask(provider, "anthropic.a-model", QUESTION, schema=SCHEMA)[0], "It was sent.")
        direct, bedrock = self.server.requests
        self.assertEqual(direct["body"], bedrock["body"])
        self.assertEqual(direct["body"]["system"], "Be brief.")
        self.assertEqual([message["role"] for message in direct["body"]["messages"]], ["user"])
        self.assertEqual(direct["body"]["output_config"]["format"]["schema"], with_claude.closed(SCHEMA))
        self.assertIn("AWS4-HMAC-SHA256", bedrock["headers"]["Authorization"])

    def test_the_other_address_of_bedrock(self):
        self.server.replies.append(reply("end_turn", TEXT))
        self.assertEqual(with_claude.ask("bedrock", "global.anthropic.a-model", QUESTION, schema=SCHEMA)[0], "It was sent.")
        self.assertIn("/model/global.anthropic.a-model/invoke", self.server.requests[0]["path"])
        self.assertIn("output_config", self.server.requests[0]["body"])

    def test_a_tool_and_its_result(self):
        self.server.replies += [reply("tool_use", THINKING, CALL), reply("end_turn", TEXT)]
        text, calls, turn = with_claude.ask("anthropic", "a-model", QUESTION, tools=[TOOL])
        self.assertEqual(calls, [("find_order", {"order_id": "A1"})])
        messages = QUESTION + [turn] + with_claude.tool_results(turn, calls, [{"result": "sent"}])
        self.assertEqual(with_claude.ask("anthropic", "a-model", messages, tools=[TOOL])[0], "It was sent.")
        _, assistant, results = self.server.requests[1]["body"]["messages"]
        self.assertEqual(assistant["content"], [THINKING, CALL])  # the reasoning goes back too
        self.assertEqual(results["content"], [{"type": "tool_result", "tool_use_id": "toolu_1", "content": '{"result": "sent"}'}])

    def test_an_answer_that_did_not_finish_is_an_error(self):
        for reason in ("max_tokens", "refusal"):
            self.server.replies.append(reply(reason, TEXT))
            with self.assertRaises(RuntimeError):
                with_claude.ask("anthropic", "a-model", QUESTION)

    def test_vectors_with_titan(self):
        self.server.replies += [{"embedding": [1, 0]}, {"embedding": [0, 1]}]
        self.assertEqual(with_claude.titan_embed("amazon.titan-embed-text-v2:0", ["one", "two"]), [[1, 0], [0, 1]])
        self.assertEqual([request["body"] for request in self.server.requests], [{"inputText": "one"}, {"inputText": "two"}])


class Choice(unittest.TestCase):
    def names(self, **variables):
        with mock.patch.dict(os.environ, variables, clear=True):
            return [providers.chat_model(), providers.embed_provider(), providers.embed_model()]

    def test_without_a_choice_the_code_asks_for_it(self):
        with self.assertRaises(SystemExit) as stop:
            self.names()
        for name in ("ollama", "anthropic", "bedrock"):
            self.assertIn(name, str(stop.exception))

    def test_an_unknown_name_is_not_replaced_by_another(self):
        with self.assertRaises(SystemExit):
            self.names(PROVIDER="other")

    def test_each_choice(self):
        self.assertEqual(self.names(PROVIDER="ollama"), ["qwen3:4b-instruct", "ollama", "nomic-embed-text"])
        self.assertEqual(self.names(PROVIDER="anthropic"), ["claude-haiku-5-5", "ollama", "nomic-embed-text"])
        self.assertEqual(self.names(PROVIDER="bedrock"), ["anthropic.claude-haiku-5-5", "bedrock", "amazon.titan-embed-text-v2:0"])

    def test_the_choice_can_change_without_starting_again(self):
        self.assertNotEqual(self.names(PROVIDER="ollama"), self.names(PROVIDER="bedrock"))


@unittest.skipUnless(importlib.util.find_spec("anthropic"), with_claude.INSTALL)
class Key(unittest.TestCase):
    def check(self, *results):
        client = mock.Mock()
        client.models.retrieve.side_effect = results
        fake = mock.Mock(return_value=client)
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(with_claude, "client", fake), \
                mock.patch.object(ready.getpass, "getpass", return_value="invented") as question:
            try:
                ready.check_anthropic("a-model")
            finally:
                self.asked, self.kept = question.call_count, "ANTHROPIC_API_KEY" in os.environ

    def test_a_sign_in_that_works_needs_no_key(self):
        self.check(None)
        self.assertEqual((self.asked, self.kept), (0, False))

    def test_the_key_is_asked_in_a_hidden_field(self):
        self.check(ValueError("no sign-in"), None)
        self.assertEqual((self.asked, self.kept), (1, True))

    def test_a_wrong_key_is_forgotten(self):
        with self.assertRaises(SystemExit):
            self.check(ValueError("no sign-in"), ValueError("wrong key"))
        self.assertFalse(self.kept)

if __name__ == "__main__":
    unittest.main()
