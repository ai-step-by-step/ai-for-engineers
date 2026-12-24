"""Asks a model with no documents, and saves what it says in direct.json. You need it only to repeat that part.

pip install torch transformers
python3 direct.py    a small model on your computer. It downloads about 3 GB, and it needs about 4 GB of free memory
"""
import json

import search

NAME = "Qwen/Qwen2.5-1.5B-Instruct"
SYSTEM = "You are the support assistant for the engineers of our company. Answer in one or two sentences."

if __name__ == "__main__":
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tokenizer, model = AutoTokenizer.from_pretrained(NAME), AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float16).to(device).eval()
    rows = [q for q in search.SETS["test"] if q["kind"] == "code"] + search.read("questions-general.json")
    for q in rows:
        messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q["question"]}]
        inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(device)
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=120, do_sample=False)
        q["said"] = tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    saved = {"model": NAME, "answers": [{k: q[k] for k in ("kind", "question", "said")} for q in rows]}
    (search.HERE / "direct.json").write_text(json.dumps(saved, indent=1) + "\n")
