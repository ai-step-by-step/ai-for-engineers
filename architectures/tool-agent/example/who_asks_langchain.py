"""The same as who_asks.py, with LangChain. The user travels in the context, and the model does not see it.

pip install -r requirements-langchain.txt
MODEL=ollama:qwen3:4b-instruct python3 who_asks_langchain.py "What is my balance?" --user ana
"""
import argparse
import os
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool

ACCOUNTS = {"ana": "1,250 euros", "ben": "90 euros"}  # invented
SYSTEM = "You help the clients of a bank. Use the tool to get facts. Do not guess."


@dataclass
class Login:
    user: str


@tool
def get_balance(runtime: ToolRuntime[Login]) -> str:
    """Get the balance of the client who is asking."""
    user = runtime.context.user  # from the login. LangChain hides `runtime` from the model
    return f"The balance of {user} is {ACCOUNTS[user]}"


def run(message, user, model):
    agent = create_agent(model, tools=[get_balance], system_prompt=SYSTEM, context_schema=Login)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        context=Login(user),
        config={"recursion_limit": 8},  # a limit of steps
    )
    for step in result["messages"]:
        for call in getattr(step, "tool_calls", []):
            print("The model asks for:", call["name"], call["args"])
        if step.type == "tool":
            print("The code answers:  ", step.content)
    return result["messages"][-1].text


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("message")
    parser.add_argument("--user", choices=ACCOUNTS, required=True, help="simulates the login")
    args = parser.parse_args()
    print("Answer:", run(args.message, args.user, os.environ["MODEL"]))
