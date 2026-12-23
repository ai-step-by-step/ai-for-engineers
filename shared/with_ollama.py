"""Calls to a model that runs on your computer, with Ollama. It needs no extra packages."""
import json
import os
import urllib.request

HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")
# Temperature 0 and a fixed seed: almost always the same answer, to compare changes.
# A context that is too small cuts the text without an error.
OPTIONS = {"temperature": 0, "seed": 1, "num_ctx": 8192}


def post(path, body):
    request = urllib.request.Request(HOST + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)


def ask(provider, model, messages, schema=None, tools=None):
    body = {
        "model": model,
        "stream": False,
        "options": OPTIONS,
        "messages": messages,
    }
    if schema:
        body["format"] = schema
    if tools:
        body["tools"] = tools
    reply = post("/api/chat", body)
    if reply.get("done_reason") == "length":
        raise RuntimeError("The answer was cut: the context is full")  # an error, not an empty answer
    text = reply["message"]["content"].strip()
    calls = [(call["function"]["name"], call["function"]["arguments"]) for call in reply["message"].get("tool_calls", [])]
    turn = {"role": "assistant", "content": text}
    if calls:
        turn["tool_calls"] = [{"function": {"name": name, "arguments": arguments}} for name, arguments in calls]
    return text, calls, turn


def tool_results(turn, calls, results):
    return [{"role": "tool", "tool_name": name, "content": json.dumps(result)} for (name, _), result in zip(calls, results)]


# Some models expect each text to say what it is. The words are in the page of each model; the others need none.
PREFIX = {
    "nomic-embed-text": {"document": "search_document: ", "query": "search_query: "},
    "embeddinggemma": {"document": "title: none | text: ", "query": "task: search result | query: "},
}


def embed(model, texts, kind):
    prefix = PREFIX.get(model.split(":")[0], {}).get(kind, "")
    inputs = [prefix + text for text in texts]
    return post("/api/embed", {"model": model, "input": inputs})["embeddings"]
