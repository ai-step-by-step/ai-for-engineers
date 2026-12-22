"""Gets a notebook ready: checks Python, Ollama, and the models, and makes a copy to work on."""
import json
import pathlib
import shutil
import sys
import tempfile
import urllib.request

import models
import rag


def installed():
    with urllib.request.urlopen(models.HOST + "/api/tags", timeout=10) as response:
        return {model["name"].removesuffix(":latest") for model in json.load(response)["models"]}


def download(model):
    print("Downloading", model)
    request = urllib.request.Request(models.HOST + "/api/pull", json.dumps({"model": model}).encode())
    shown = -1
    with urllib.request.urlopen(request) as response:
        for line in response:  # Ollama sends one line for each advance
            step = json.loads(line)
            if "error" in step:
                raise SystemExit(f"Ollama could not download {model}: {step['error']}")
            tenth = 10 * step.get("completed", 0) // step.get("total", 1)
            if step.get("total", 0) > 10_000_000 and tenth > shown:
                shown = tenth
                print(f"  {10 * tenth}%")


def check():
    if sys.version_info < (3, 10):
        raise SystemExit("Choose a kernel with Python 3.10 or later.")
    print("Python", sys.version.split()[0])
    try:
        found = installed()
    except OSError:
        raise SystemExit("Ollama does not answer. Open it, or install it from https://ollama.com, and run this cell again.")
    for model in [models.EMBED_MODEL, models.CHAT_MODEL]:
        if model not in found:
            download(model)
        print("Model", model, "ready")


def copy():
    """Copy the documents to a temporary folder, with an empty index, so you can break things."""
    work = pathlib.Path(tempfile.mkdtemp())
    shutil.copytree(rag.HERE / "documents", work / "documents")
    return work / "documents", rag.open_index(work / "index.db")
