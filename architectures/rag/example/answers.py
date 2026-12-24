"""One small model answers with three prompts. Code checks what it wrote, and we read the rest. Read it from top to bottom.

python3 answers.py          the comparison, with the saved answers in answers.json
python3 answers.py --again  the model answers again. pip install torch transformers. It downloads about 3 GB
"""
import json
import pathlib
import re
import sys

import chunks

HERE = pathlib.Path(__file__).parent
SAVED = HERE / "answers.json"
SAID = json.loads(SAVED.read_text())  # what the model wrote, for each prompt and question
READ = json.loads((HERE / "answers-read.json").read_text())  # what we found when we read each answer that the code accepts
MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"  # the exact version, so that the model does not change on another day
NOT_FOUND = "I did not find it in the documents."

# Words that a right answer must have. They were written before the model answered
FACTS = [
    r"no\b|not|wait|00:20", r"\b80\b", r"F-12|bank transfer", r"never|no\b|not", r"another key|no way back|no\b|cannot", r"10%", r"over 1%|1%", r"--hard", r"12 hours", r"security team",
    r"log in", r"--now", r"no\b|cannot|not", r"incident|person on duty", r"no\b|not|freeze|only security", r"add the new", r"30 minutes", r"flag", r"one day", r"not enough|change the secret|no\b",
    r"level 1", r"second person", r"legal", r"same incident|24 hours|new one", r"three times|yes", r"do not work|no\b|not",
]
# Questions about things that are not in the handbooks. Each one is near something that is there
ABSENT = ["What is the phone number of the bank?", "How much does our Redis server cost each month?", "What is the name of the head of team Money?", "How long does it take to restart order-service?",
          "How many connections to its database can auth-service open?", "Which program do we use for the tests of a release?", "What is the email of the legal team?", "How many days of vacation do I have?"]

SHORT = "Answer the question of an engineer in one or two sentences, with these documents."
EXIT = f"Answer the question of an engineer in one or two sentences, only with what these documents say. If the documents do not say it, write only: {NOT_FOUND}"
QUOTE = f"Copy the sentence of the documents that answers the question of an engineer, and then answer in one or two sentences. If the documents do not say it, write only: {NOT_FOUND}"

# Three solved examples, about another topic, so that a small model sees the form. The second one says no
OFFICE = "[1] Printers\nThe printer of the second floor prints in color. To print in color, use the code of your team. The code has four digits.\n\n[2] Meeting rooms\nA room is free again if nobody enters in 10 minutes."
COLOR, PAPER, LATE = "Can I print in color?", "How much paper is left?", "We come 15 minutes late. Do we still have the room?"
NO_ROOM = "No. After 10 minutes without anybody, the room is free again."
PROMPTS = {
    "free": (SHORT, []),
    "exit": (EXIT, [(COLOR, "Yes, on the printer of the second floor, with the four digits of the code of your team."), (PAPER, NOT_FOUND), (LATE, NO_ROOM)]),
    "quote": (QUOTE, [(COLOR, "Quote: To print in color, use the code of your team.\nAnswer: Yes, with the code of your team."), (PAPER, NOT_FOUND), (LATE, f"Quote: A room is free again if nobody enters in 10 minutes.\nAnswer: {NO_ROOM}")]),
}


def documents(question):
    """What the model reads: the sections of the three closest sentences."""
    return chunks.read(question, chunks.CUTS["by sentence, and give the section"]())


def messages(prompt, question):
    rules, examples = PROMPTS[prompt]
    turn = lambda documents, question: {"role": "user", "content": f"{rules}\n\nDocuments:\n{documents}\n\nQuestion: {question}"}
    solved = [m for q, a in examples for m in (turn(OFFICE, q), {"role": "assistant", "content": a})]
    return [*solved, turn("\n\n".join(f"[{i}] {text}" for i, text in enumerate(documents(question), 1)), question)]


# The checks are code: they do not ask a model


def flat(text):
    return re.sub(r"[^a-z0-9%:-]+", " ", text.lower()).strip()


def split(said):
    """The quote and the answer, when the model wrote both."""
    found = re.search(r"Quote:\s*(.*?)\s*Answer:\s*(.*)", said, re.S)
    return (found[1].strip(" \"“”"), found[2].strip()) if found else ("", said.strip())


def check(prompt, question, said):
    """accepted, or the reason to reject it."""
    if NOT_FOUND.rstrip(".").lower() in said.lower():
        return "says no"
    quote, answer = split(said)
    source = flat(" ".join(documents(question)))
    if prompt == "quote" and (not quote or flat(quote) not in source):
        return "the quote is not in the documents"
    numbers = re.findall(r"\d+(?:[:.,]\d+)*", answer)
    if any(n not in " ".join(documents(question)) + question for n in numbers):
        return "a number is not in the documents"
    return "accepted"


def has_the_words(i, said):
    """The automatic test: does the answer have the words that we expected?"""
    return bool(re.search(FACTS[i], split(said)[1], re.I))


def ends(prompt):
    """How each question ends: the code stops it, the model says no, or we read the answer and wrote if it is right."""
    out = {}
    for question, said in SAID[prompt].items():
        state = check(prompt, question, said)
        out[question] = {"accepted": READ[prompt].get(question), "says no": "no"}.get(state, "stopped")
    return out


def measure(prompt):
    end = ends(prompt)
    count = lambda questions, kinds: {kind: sum(end[q] == kind for q in questions) for kind in kinds}
    return count([q["question"] for q in chunks.QUESTIONS], ("right", "wrong", "no", "stopped")), count(ABSENT, ("no", "wrong", "stopped"))


class Model:
    def __init__(self):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch, self.device = torch, "mps" if torch.backends.mps.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
        self.network = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, dtype=torch.float16 if self.device == "mps" else torch.float32).to(self.device).eval()

    def say(self, text, tokens=130):
        ids = self.tokenizer.apply_chat_template([{"role": "user", "content": text}] if isinstance(text, str) else text, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(self.device)
        with self.torch.no_grad():
            out = self.network.generate(**ids, max_new_tokens=tokens, do_sample=False, temperature=None, top_p=None, top_k=None)
        return self.tokenizer.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()


if __name__ == "__main__":
    if "--again" in sys.argv:
        model = Model()
        SAID.update({p: {q: model.say(messages(p, q)) for q in [q["question"] for q in chunks.QUESTIONS] + ABSENT} for p in PROMPTS})
        SAVED.write_text(json.dumps(SAID, indent=1, ensure_ascii=False) + "\n")
        print("The answers can be others now. Read them, and write what you find in answers-read.json")
    for prompt in PROMPTS:
        present, absent = measure(prompt)
        print(f"{prompt:<6} 26 with an answer in the handbooks: {present}   8 without: {absent}")
