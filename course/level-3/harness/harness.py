"""A small harness, complete. It runs with a scripted model:  python3 harness.py
With a real one on your computer:  python3 harness.py qwen3:4b-instruct   (it needs Ollama)
Each line of the record says who did it: the model, the harness, a tool, or a person."""
import json, sys, time, urllib.request

LOGS = [f"10:{m:02d} card payment paid" for m in range(30)] + ["10:30 version 5.2 of payments installed", "10:31 card refused by the bank: the currency is missing", "10:32 card refused by the bank: the currency is missing"]
VERSION = ["5.2"]

def read_logs(part="first"):
    lines = LOGS[-10:] if part == "last" else LOGS[:10]
    return "\n".join(lines) + f"\n(10 of {len(LOGS)} lines. Ask for part = 'last' to see the newest)"
def go_back(version):
    VERSION[0] = version; return f"payments is now in version {version}"
def check_payments():
    return "10 of 10 test payments paid" if VERSION[0] == "5.1" else "0 of 10 test payments paid: the currency is missing"

TOOLS = {"read_logs": (read_logs, "Read the logs of payments. part: 'first' or 'last'", ["part"]), "check_payments": (check_payments, "Try ten payments in the test system", []), "go_back": (go_back, "Go back to an earlier version of payments", ["version"])}
NEEDS_A_YES = {"go_back"}
MAX_STEPS = 8
SYSTEM = "You attend the alerts of a payment system. Look before you decide. Use the tools. Propose the repair by calling its tool. When you finish, say in two sentences what was wrong and what was done."

def scripted(messages, plan=iter([("read_logs", {}), ("read_logs", {"part": "last"}), ("go_back", {"version": "5.1"}), "The payments failed because version 5.2 does not send the currency. I went back to version 5.1."])):
    nxt = next(plan); return ("", [nxt]) if isinstance(nxt, tuple) else (nxt, [])
def ollama(name):
    tools = [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {a: {"type": "string"} for a in args}}}} for n, (_, d, args) in TOOLS.items()]
    def model(messages):
        body = {"model": name, "messages": messages, "tools": tools, "stream": False, "options": {"temperature": 0, "num_ctx": 8192}}
        r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=120))["message"]
        return r.get("content", ""), [(c["function"]["name"], c["function"]["arguments"]) for c in r.get("tool_calls") or []]
    return model

def run(model, alert, person):
    record = []; note = lambda who, what, more="": (record.append({"who": who, "what": what, "more": str(more)}), print(f"{who:8} {what}  {str(more)[:110]!r}"))
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": alert}]
    note("harness", "puts together what the model reads", f"instructions, {len(TOOLS)} tools, and the alert")
    for step in range(MAX_STEPS):
        text, calls = model(messages)
        if not calls:
            note("model", "asks for nothing more, and writes", text)
            note("harness", "does not believe it: looks for itself", check_payments())
            return record
        messages.append({"role": "assistant", "content": text, "tool_calls": [{"function": {"name": n, "arguments": a}} for n, a in calls]})
        for name, args in calls:
            note("model", "asks for", f"{name} {json.dumps(args)}")
            if name not in TOOLS: result = "there is no tool with that name"; note("harness", "refuses", result)
            else:
                yes = True
                if name in NEEDS_A_YES:
                    note("harness", "stops, and asks a person", f"{name} {json.dumps(args)}"); yes = person(name, args); note("person", "says", "yes" if yes else "no")
                if yes:
                    try: result = TOOLS[name][0](**args)
                    except Exception as e: result = f"error: {e}"
                    note("tool", f"{name} answers", result)
                else: result = "A person said no. Do not try it in another way."
            messages.append({"role": "tool", "content": result, "tool_name": name})
        note("harness", "sends everything again", f"{len(messages)} messages")
    note("harness", "stops it", f"{MAX_STEPS} steps"); return record

if __name__ == "__main__":
    model = ollama(sys.argv[1]) if len(sys.argv) > 1 else scripted
    record = run(model, "10:40. Payments are failing.", lambda name, args: sys.stdin.isatty() and input("Approve? (yes/no) ") == "yes")  # nobody there: no
    json.dump(record, open(f"record-{'local' if len(sys.argv) > 1 else 'script'}.json", "w"), indent=1)
