"""Compare three types of embeddings from the same model, BGE-M3: dense, sparse, and multi-vector.

It is apart from the other experiments because it downloads the model (about 2 GB) and needs two more packages:
python3 -m pip install torch transformers sentencepiece
PROVIDER=ollama python3 embedding_types.py
"""
import json

import torch
from huggingface_hub import hf_hub_download
from transformers import AutoModel, AutoTokenizer

import rag
import search

NAME = "BAAI/bge-m3"


class Embedder:
    def __init__(self):
        self.tokens = AutoTokenizer.from_pretrained(NAME)
        self.model = AutoModel.from_pretrained(NAME).eval()
        # Two small layers turn the output of the same model into the other two types.
        self.sparse, self.multi = torch.nn.Linear(1024, 1), torch.nn.Linear(1024, 1024)
        for layer, file in ((self.sparse, "sparse_linear.pt"), (self.multi, "colbert_linear.pt")):
            layer.load_state_dict(torch.load(hf_hub_download(NAME, file), weights_only=True))
            layer.float()

    @torch.no_grad()
    def __call__(self, text):
        entry = self.tokens(text, return_tensors="pt", truncation=True, max_length=8192)
        out = self.model(**entry).last_hidden_state[0].float()  # one vector for each token
        weights = {}
        for token, weight in zip(entry["input_ids"][0].tolist(), torch.relu(self.sparse(out))[:, 0].tolist()):
            if token not in self.tokens.all_special_ids and weight > 0:
                weights[token] = max(weight, weights.get(token, 0))
        return {
            "dense": torch.nn.functional.normalize(out[0], dim=0),             # one vector for the text
            "sparse": weights,                                                 # one weight for each token it has
            "multi": torch.nn.functional.normalize(self.multi(out[1:]), dim=1),  # one vector for each token
        }


SCORES = {
    "dense": lambda q, d: float(q @ d),
    "sparse": lambda q, d: sum(weight * d.get(token, 0) for token, weight in q.items()),
    # each token of the question looks for its closest token in the chunk
    "multi": lambda q, d: float((q @ d.T).max(dim=1).values.mean()),
}


def main():
    embed = Embedder()
    chunks, questions = search.load()
    spanish = json.loads((rag.HERE / "questions-es.json").read_text())
    vectors = [embed(c["text"]) for c in chunks]
    for language in ("English", "Spanish"):
        rows = []
        for q in questions:
            query = embed(q["question"] if language == "English" else spanish[q["id"]])
            allowed = [i for i, c in enumerate(chunks) if c["access"] in rag.ACCESS[q["user"]]]
            lists = []
            for kind, score in SCORES.items():
                points = {i: score(query[kind], vectors[i][kind]) for i in allowed}
                lists.append(sorted((i for i in allowed if points[i] > 0), key=lambda i: -points[i]))
            lists.append(search.rrf(lists[:2]))
            rows.append([next((n for n, i in enumerate(found, 1) if chunks[i]["id"] == q["source"]), 0) for found in lists])
        for name, column in zip((*SCORES, "dense + sparse"), zip(*rows)):
            print(f"{language}, {name}: ", *(f"recall@{k} {search.recall(column, k)} of {len(rows)}" for k in (1, 3)))
    sizes = {"dense": 1024 * 4, "sparse": sum(len(v["sparse"]) for v in vectors) / len(vectors) * 8, "multi": sum(v["multi"].numel() for v in vectors) / len(vectors) * 4}
    print("bytes for each chunk, on average: ", {name: round(size) for name, size in sizes.items()})


if __name__ == "__main__":
    main()
