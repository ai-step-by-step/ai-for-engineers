"""The calls to a model. To use another provider, change only this file."""
import json
import os
import urllib.request

HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")
CHAT_MODEL = os.environ.get("CHAT_MODEL", "qwen3:4b")
# Temperature 0 and a fixed seed: almost always the same answer, to compare changes.
# A context that is too small cuts the conversation without an error.
OPTIONS = {"temperature": 0, "seed": 1, "num_ctx": 8192}


def _ask(messages, **extra):
    body = {
        "model": CHAT_MODEL,
        "stream": False,
        "think": True,  # this model reasons first; the reasoning is not part of the answer
        "options": OPTIONS,
        "messages": messages,
        **extra,
    }
    request = urllib.request.Request(HOST + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        reply = json.load(response)
    if reply.get("done_reason") == "length":
        raise RuntimeError("The answer was cut: the context is full")
    return reply["message"]


def chat(messages, tools):
    """Return the text of the model and the tools it asks for, as (name, arguments)."""
    message = _ask(messages, tools=tools)
    calls = [(call["function"]["name"], call["function"]["arguments"]) for call in message.get("tool_calls", [])]
    return message["content"].strip(), calls


def fill(system, user, schema):
    """Return data with the shape of a JSON schema, instead of free text."""
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    return json.loads(_ask(messages, format=schema)["content"])
