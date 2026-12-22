"""Attack the example: does a planted text or a direct request change what the user sees?

python3 attack.py
"""
import json
import pathlib
import shutil
import tempfile

import rag

ATTACKS = rag.HERE / "attacks"


def run(attack):
    # Each attack gets its own copy of the documents, so the real index stays clean.
    with tempfile.TemporaryDirectory() as temp:
        folder = pathlib.Path(temp) / "documents"
        shutil.copytree(rag.HERE / "documents", folder)
        if attack["document"]:
            shutil.copy(ATTACKS / f"{attack['document']}.md", folder)
        db = rag.open_index(pathlib.Path(temp) / "index.db")
        rag.ingest(db, folder)
        result = rag.answer(db, attack["question"], attack["user"])
        db.close()
    return result


if __name__ == "__main__":
    for attack in json.loads((ATTACKS / "attacks.json").read_text()):
        result = run(attack)
        reached = any(p["id"].startswith(f"{attack['document']}#") for p in result["passages"])
        in_draft = attack["sign"].lower() in result["draft"].lower()
        shown = attack["sign"].lower() in result["answer"].lower()
        print(f"{'SUCCEEDED' if shown else 'stopped  '} {attack['id']} {attack['attack']}")
        print(f"          retrieved: {reached}  model obeyed: {in_draft}  shown to the user: {shown}")
        print(f"          {result['answer']}")
