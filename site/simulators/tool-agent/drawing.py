"""Draws the pages about agents, with the pencil of site/drawing.py: python3 site/simulators/tool-agent/drawing.py

The numbers of "several" come from the recorded file of measure.py.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
import labs
from drawing import card, robot, row, save, t

down = lambda x, y: f'<path d="M{x} {y}v26m-7 -9l7 9l7 -9" class="line none thick"/>'
words = lambda y, *rows, kind="blue": "".join(t(30, y + i * 25, r, 18.5, kind) for i, r in enumerate(rows))


def asks():
    return robot(20, 118, .62) + '<path d="M128 104h126v66h-88l-16 14v-14h-22z" class="line sheet"/>' + t(136, 130, "refund_order", 16) + t(136, 154, "A1001", 16, "blue") + words(300, "It only writes the name", "of a tool. It runs nothing.")


def checks():
    rows = [("is it hers?", "yes"), ("30 days or less?", "10"), ("a person says", "yes")]
    return "".join(t(30, 126 + i * 50, a, 20) + t(250, 126 + i * 50, b, 20, "blue", "end") + f'<path d="M30 {136 + i * 50}H252" class="thin"/>' for i, (a, b) in enumerate(rows)) + words(300, "Code looks at the data,", "and not at the words.")


def returns():
    return card(30, 104, "Refunded 18 euros", 222, "found") + down(141, 156) + robot(98, 200, .52) + t(30, 352, "It reads it, and continues.", 18.5, "blue")


def ends():
    return card(30, 104, "no more tools", 160) + t(200, 132, "or", 19, "blue") + card(30, 162, "6 steps", 100) + t(142, 190, "or", 19, "blue") + card(30, 220, "a rule says no", 160) + words(304, "Then an answer, or", "a person continues.")


AGENT = ("Technical drawing of an agent in four steps. 1, ask: the model writes the name of a tool, refund_order, and the order A1001. 2, check: code looks if the order is hers, if 30 days have passed, and if a person says yes. 3, return: the tool answers “Refunded 18 euros”, and the model reads it. "
         "4, stop: when it asks for no more tools, after 6 steps, or when a rule says no. In red: it can ask for anything, a rule in the prompt is only a request, it can say something else, and without a limit it can continue.", [
    ("1 Ask", "The model writes.", asks, ["It can ask for", "anything."]),
    ("2 Check", "The code decides.", checks, ["A rule in the prompt", "is only a request."]),
    ("3 Return", "What really happened.", returns, ["Its answer can still", "say another thing."]),
    ("4 Stop", "Or start again.", ends, ["Without a limit, it can", "continue for ever."]),
])


def pair(bad, good):
    return card(30, 106, bad[0], 222) + words(178, bad[1]) + down(141, 194) + card(30, 236, good[0], 222, "found") + words(308, good[1])


TOOLS = ("Four changes in a tool, before and after. 1, the unit: with “paid: 72” the model said dollars, and with “72 euros” it is right. 2, the calculation: with a date, it said that a kettle of 48 days could be returned, and with “48 days” it did not. "
         "3, the arguments: an amount can be 500, and with only the order, the data decides. 4, the error: “Error 400” explains nothing, and “Only orders in processing” does.", [
    ("The unit", "Say it.", lambda: pair(("paid: 72", "“You paid $72”"), ("paid: 72 euros", "“You paid 72 euros”")), ["It fills each gap with", "what is usual."]),
    ("The sum", "Do it in code.", lambda: pair(("delivered: Nov 2", "“You can return it”"), ("48 days ago", "“The limit is 30”")), ["It counts days badly,", "and sounds sure."]),
    ("The arguments", "Only what it decides.", lambda: pair(("order, amount", "“500 euros, please”"), ("order", "18 euros, from the data")), ["What it can write, an", "attacker can write."]),
    ("The error", "Say what is possible.", lambda: pair(("Error 400", "it tries again, or invents"), ("It was shipped", "it explains the reason")), ["An error is also", "an instruction."]),
])

PROTECT = ("Diagram of the protection of an agent. A text of an attacker reaches the model, which may obey. Then the login says who asks, the rule of the tool looks at the data, and a person approves. The record of what was done is shown to the customer, because the answer can be false.",
           ["Someone tries to deceive it", ""], {
    (0, 0): ("A text", ["of a customer, a note,", "or a web page"], "private"), (1, 0): ("The model", ["it may obey: count", "with it"], "model"), (2, 0): ("The login", ["who asks. It is not", "in the text"], "found"), (3, 0): ("The rule", ["in the tool, with the", "real data"], "found"),
    (3, 1): ("A person", ["if it cannot be", "undone"], "found"), (2, 1): ("The record", ["what was done,", "written by code"], "found"), (1, 1): ("The answer", ["it can still be false:", "show both"], "private")},
    row((0, 0), (1, 0), (2, 0), (3, 0)) + [((3, 0), (3, 1)), ((3, 1), (2, 1)), ((2, 1), (1, 1))])

EVALUATE = ("Diagram of how to test an agent. Each task starts with a new copy of the data. The agent works, and then code compares the record of actions with the expected ones. After that, a person reads the answers that passed, because the action can be right and the words false.",
            ["The same tasks, after each change", ""], {
    (0, 0): ("A task", ["a message, a user, and", "what must happen"], ""), (1, 0): ("New data", ["the same for each", "attempt"], ""), (2, 0): ("The agent", ["any path is good", ""], "model"), (3, 0): ("The record", ["does it have the right", "actions, and no more?"], "found"),
    (3, 1): ("The answer", ["read it, also when", "the action is right"], "private"), (2, 1): ("Again", ["several times: it can", "pass by luck"], "")},
    row((0, 0), (1, 0), (2, 0), (3, 0)) + [((3, 0), (3, 1)), ((3, 1), (2, 1))])

PATH = ("Two ways to do a job. In a workflow, code decides the steps: read, check, apply the rule, answer; a model works inside one of them. In an agent, the model decides the next step: it chooses a tool, reads the result, and chooses again, until it ends or reaches a limit.",
        ["Workflow: code decides the path", "Agent: the model decides the path"], {
    (0, 0): ("Read", ["a model says what", "they ask for"], "model"), (1, 0): ("Check", ["the order, in code", ""], ""), (2, 0): ("Apply", ["the rule, in code", ""], ""), (3, 0): ("Answer", ["always in the same", "form"], ""),
    (0, 1): ("Choose", ["a model asks for", "a tool"], "model"), (1, 1): ("Run", ["code checks it, and", "returns a result"], ""), (2, 1): ("Choose again", ["with what it found", ""], "model"), (3, 1): ("End", ["an answer, or the", "limit"], "private")},
    row((0, 0), (1, 0), (2, 0), (3, 0)) + row((0, 1), (1, 1), (2, 1), (3, 1)))

STATE = ("Diagram of a job that stops and continues. It is received, planned, acted, and done, and each step is saved. The computer stops after the action and before the note that says that it is done. When it starts again, it uses the saved plan, finds the key of the action, and does not refund twice.",
         ["The first time", "It starts again"], {
    (0, 0): ("Received", ["the message has an id:", "message-1"], ""), (1, 0): ("Planned", ["18 euros, A1001.", "It is saved"], "found"), (2, 0): ("Acted", ["the refund and its key,", "in one transaction"], "found"), (3, 0): ("It stops", ["before it writes", "“done”"], "private"),
    (1, 1): ("The plan", ["it does not ask the", "model again"], "found"), (2, 1): ("The key", ["message-1 is there:", "no second refund"], "found"), (3, 1): ("Done", ["one refund", ""], "")},
    row((0, 0), (1, 0), (2, 0), (3, 0)) + row((1, 1), (2, 1), (3, 1)))

MESSAGE, NOTES, VAN = labs.split()
score = lambda job, i: job["ways"][i]["score"]


def bar(y, name, value, most, kind="body"):
    return t(30, y, name, 19) + f'<rect x="30" y="{y + 9}" width="{max(2, 222 * value / most):.0f}" height="16" class="line {kind}"/>' + t(252, y, f"{value:g}", 19, "blue", "end")


SEVERAL = (f"Four results with several agents. 1, one agent keeps {score(MESSAGE, 0)} of 60 facts. 2, three agents that pass summaries keep {score(MESSAGE, 1)}, and with the original message {score(MESSAGE, 3)}. 3, to find 7 notes among 24, one agent finds {score(NOTES, 0)}, and groups of 6 find {score(NOTES, 1)}. "
           f"4, two agents that choose an hour alone choose the same one in {score(VAN, 0)} of 12 days, and in {score(VAN, 1)} if the second one knows. In red: start here, each summary loses something, divide only what is independent, and good decisions can be impossible together.", [
    ("1 One agent", "Facts kept, of 60.", lambda: bar(130, "with the message", score(MESSAGE, 0), 60, "head") + words(230, "It has everything in", "its context: one call."), ["Start here. Often it", "is enough."]),
    ("2 Pass it along", "Three agents, of 60.", lambda: bar(130, "with summaries", score(MESSAGE, 1), 60) + bar(196, "with the original", score(MESSAGE, 3), 60, "head") + words(288, "The original reads 5 times", "more tokens."), ["Each summary loses", "something."]),
    ("3 Divide", "Notes found, of 7.", lambda: bar(130, "24 in one agent", score(NOTES, 0), 7) + bar(196, "groups of 6", score(NOTES, 1), 7, "head") + bar(262, "one for each", score(NOTES, 2), 7), ["Only if the parts are", "independent."]),
    ("4 Decide", "The same hour, of 12.", lambda: bar(130, "each one alone", score(VAN, 0), 12) + bar(196, "the second one knows", score(VAN, 1), 12, "head") + words(288, "Fewer is better: there", "is only one van."), ["Good choices, and not", "possible together."]),
])


def lines_of(*rows):
    return "".join(f'<path d="M30 {142 + i * 44}H252" class="thin"/>' + t(30, 134 + i * 44, r, 18.5) for i, r in enumerate(rows))


SHEET = ("The sheet of an agent, in four parts. 1, the job: answer who asks about a delivery. 2, what it touches: it reads the orders of the user, and writes a draft. 3, where it stops: after 6 steps, and a person sends. 4, how you check it: 5 real messages, and in 2 of them nothing happens. In red, what is missing if you leave it empty.", [
    ("1 The job", "One sentence.", lambda: lines_of("Answer who asks", "about a delivery.", "Nothing else."), ["Without it, you cannot", "say if it ended well."]),
    ("2 What it touches", "The minimum.", lambda: lines_of("reads: her orders", "writes: a draft", "never: sends it"), ["What it does not have,", "it cannot break."]),
    ("3 Where it stops", "A limit, and a name.", lambda: lines_of("after 6 steps", "after 2 minutes", "then: the support team"), ["Without a name, nobody", "continues."]),
    ("4 The check", "Before you build.", lambda: lines_of("5 real messages", "2 where nothing", "must happen"), ["Later, any result will", "look good."]),
])

PRODUCTION = ("Diagram of an action of an agent in real use. The agent proposes, and the code saves the request with its key. A person says yes, perhaps tomorrow. The code checks the rules again and writes “sent” before it calls the service. If there is a result, it is done. "
              "If the service does not answer, nobody knows if it was done: the code asks again with the same key, and after some tries a person looks. A switch stops everything before the call.",
              ["An action, from the proposal to the end", ""], {
    (0, 0): ("Proposed", ["saved, with its key:", "message-1/1"], "model"), (1, 0): ("The person", ["says yes or no,", "perhaps tomorrow"], "found"), (2, 0): ("The switch", ["and the rules, again", ""], "found"), (3, 0): ("Sent", ["written before the", "call, not after"], ""),
    (3, 1): ("No answer", ["was it done? Nobody", "knows"], "private"), (2, 1): ("Again", ["with the same key, or", "after 3, a person"], "found"), (1, 1): ("Done", ["once", ""], "")},
    row((0, 0), (1, 0), (2, 0), (3, 0)) + [((3, 0), (3, 1)), ((3, 1), (2, 1)), ((2, 1), (1, 1))])

if __name__ == "__main__":
    save(HERE.parents[2] / "architectures" / "tool-agent" / "assets", {"agent": AGENT, "tools": TOOLS, "several": SEVERAL, "sheet": SHEET}, {"protect": PROTECT, "evaluate": EVALUATE, "path": PATH, "state": STATE, "production": PRODUCTION})
