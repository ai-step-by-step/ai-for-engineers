"""Asks a real model for the probabilities of its next piece of text.

This lab always uses Ollama, whatever PROVIDER says, because it needs those probabilities.
"""
import math
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "shared"))

import with_ollama

CHAT_MODEL = os.environ.get("LAB_MODEL", "qwen3:4b-instruct")


def next_pieces(text, top=5):
    """The most probable next pieces after this text, as {piece: probability}."""
    first = with_ollama.post("/api/generate", {
        "model": CHAT_MODEL,
        "prompt": text,
        "raw": True,  # no instructions around the text: only continue it
        "stream": False,
        "logprobs": True,
        "top_logprobs": top,
        "options": {**with_ollama.OPTIONS, "num_predict": 1},
    })["logprobs"][0]
    return {option["token"]: math.exp(option["logprob"]) for option in first["top_logprobs"]}
