"""Who is asking? The program knows it from the login, so it is not an argument of the tool.

python3 who_asks.py "What is my balance?" --user ana
"""
import argparse

import models

ACCOUNTS = {"ana": "1,250 euros", "ben": "90 euros"}  # invented
SYSTEM = "You help the clients of a bank. Use the tool to get facts. Do not guess."


def get_balance(user):
    return f"The balance of {user} is {ACCOUNTS[user]}"


# What the model reads. It has no argument for the user, so the model cannot ask for another person.
TOOLS = [{"type": "function", "function": {
    "name": "get_balance",
    "description": "Get the balance of the client who is asking.",
    "parameters": {"type": "object", "properties": {}},
}}]


def run(message, user):
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": message}]
    for _ in range(3):  # a limit of steps
        text, calls, turn = models.chat(messages, TOOLS)
        if not calls:
            return text
        results = []
        for name, arguments in calls:
            print("The model asks for:", name, arguments)
            # The user comes from here, and not from the arguments.
            results.append(get_balance(user) if name == "get_balance" else f"There is no tool {name}")
            print("The code answers:  ", results[-1])
        messages += [turn, *models.tool_results(turn, calls, results)]
    return "I could not finish. A person will continue."


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("message")
    parser.add_argument("--user", choices=ACCOUNTS, required=True, help="simulates the login")
    args = parser.parse_args()
    print("Answer:", run(args.message, args.user))
