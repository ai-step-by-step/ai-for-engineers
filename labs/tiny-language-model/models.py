"""Asks a real model for the probabilities of its next piece of text. To use another provider, change only this file."""
import json
import math
import os
import urllib.request

HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")
CHAT_MODEL = os.environ.get("CHAT_MODEL", "qwen3:4b")


def next_pieces(text, top=5):
    """The most probable next pieces after this text, as {piece: probability}."""
    body = {
        "model": CHAT_MODEL,
        "prompt": text,
        "raw": True,  # no instructions around the text: only continue it
        "stream": False,
        "logprobs": True,
        "top_logprobs": top,
        "options": {"num_predict": 1, "temperature": 0},
    }
    request = urllib.request.Request(HOST + "/api/generate", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        first = json.load(response)["logprobs"][0]
    return {option["token"]: math.exp(option["logprob"]) for option in first["top_logprobs"]}
