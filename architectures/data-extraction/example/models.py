"""The call to a model. To use another provider, change only this file."""
import json
import os
import urllib.request

HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")
CHAT_MODEL = os.environ.get("CHAT_MODEL", "qwen3:4b")


def fill(messages, schema=None):
    """Return the text of the model. With a schema, the text is JSON with that shape."""
    body = {
        "model": CHAT_MODEL,
        "stream": False,
        "think": True,  # this model reasons first; the schema applies only to the answer
        # A context that is too small cuts the text without an error.
        "options": {"temperature": 0, "seed": 1, "num_ctx": 8192},
        "messages": messages,
    }
    if schema:
        body["format"] = schema
    request = urllib.request.Request(HOST + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        reply = json.load(response)
    if reply.get("done_reason") == "length":
        raise RuntimeError("The answer was cut: the context is full")
    return reply["message"]["content"].strip()
