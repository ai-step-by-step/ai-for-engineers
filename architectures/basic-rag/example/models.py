"""The two calls to a model. To use another provider, change only this file."""
import json
import os
import urllib.request

HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")
CHAT_MODEL = os.environ.get("CHAT_MODEL", "qwen3:4b")


def _post(path, body):
    request = urllib.request.Request(
        HOST + path, json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)


def embed(texts, kind):
    """Turn texts into vectors. This model expects a prefix: document or query."""
    inputs = [f"search_{kind}: {text}" for text in texts]
    return _post("/api/embed", {"model": EMBED_MODEL, "input": inputs})["embeddings"]


def chat(system, user):
    body = {
        "model": CHAT_MODEL,
        "stream": False,
        "think": True,  # this model reasons first; the reasoning is not part of the answer
        # A context that is too small cuts the passages without an error.
        "options": {"temperature": 0, "seed": 1, "num_ctx": 8192},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    reply = _post("/api/chat", body)
    if reply.get("done_reason") == "length":
        raise RuntimeError("The answer was cut: the context is full")  # an error, not "I could not find it"
    return reply["message"]["content"].strip()
