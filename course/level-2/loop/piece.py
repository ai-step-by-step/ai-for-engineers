# The loop of an agent.
#   python3 piece.py         a list of written answers plays the model
#   python3 piece.py local   a real model, if you have Ollama with qwen3:4b-instruct
import json, sys, urllib.request

REPORTS = {"Lugo": "All normal.", "Jaca": "The safe was open.", "Leon": "All normal."}
WRITTEN = [["Lugo", "Jaca"], "I read all the reports. Jaca: the safe was open.",
           ["Leon"], "I read the 3 reports. Jaca: the safe was open."]
TOOL = {"type": "function", "function": {"name": "read", "description": "Gives the report of one shop.",
        "parameters": {"type": "object", "properties": {"shop": {"type": "string"}}, "required": ["shop"]}}}

def written(history):                 # it returns shops to read, or a text
    turn = sum(m["role"] == "assistant" for m in history)
    return WRITTEN[min(turn, len(WRITTEN) - 1)]

def local(history):                   # the same, with a real model
    body = {"model": "qwen3:4b-instruct", "messages": history, "tools": [TOOL], "stream": False}
    call = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode())
    answer = json.load(urllib.request.urlopen(call, timeout=120))["message"]
    return [c["function"]["arguments"].get("shop") for c in answer.get("tool_calls", [])] or answer["content"]

def run(model, max_turns=8, max_returns=2):
    job = f"Read the report of each shop: {', '.join(REPORTS)}. Then write one sentence: which ones need attention?"
    history, opened, returns = [{"role": "user", "content": job}], [], 0
    for turn in range(1, max_turns + 1):
        answer = model(history)       # it receives everything again
        print(turn, "model:", answer)
        history.append({"role": "assistant", "content": str(answer)})
        if isinstance(answer, list):  # it asks, and your code reads
            opened += answer
            for shop in answer:
                history.append({"role": "user", "content": f"Report of {shop}: " + REPORTS.get(shop, "there is no such shop")})
            continue
        missing = [shop for shop in REPORTS if shop not in opened]
        if not missing:
            return "done, and checked"
        if returns == max_returns:
            return f"no progress, a person must look. Missing: {missing}"
        returns += 1
        print("  code: not accepted, missing", missing)
        history.append({"role": "user", "content": f"Not accepted. You did not open: {missing}. Open them."})
    return "limit of turns"

print("Stopped:", run(local if "local" in sys.argv else written))
