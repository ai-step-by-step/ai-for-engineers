---
area: ai-agents
level: intermediate
last_reviewed: 2026-12-23
learn: "What an agent is, who decides each thing, and what your code must control before it can act."
---

# An agent: a model that chooses the next step

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/agent-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/agent-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/agent-dark.svg">
  <img src="assets/agent-light.svg" width="100%" alt="Technical drawing of an agent in four steps. 1, ask: the model writes the name of a tool, refund_order, and the order A1001. 2, check: code looks if the order is hers, if 30 days have passed, and if a person says yes. 3, return: the tool answers “Refunded 18 euros”, and the model reads it. 4, stop: when it asks for no more tools, after 6 steps, or when a rule says no. In red: it can ask for anything, a rule in the prompt is only a request, it can say something else, and without a limit it can continue.">
</picture>

**Before you start:** read [How a language model writes](../../concepts/language/how-a-language-model-writes.md). For the idea without code, see [What is an agent?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-an-agent.md)

**In short:** a model only writes text. An **agent** is a loop around it: the model writes the name of a **tool**, your code decides if it runs, and the result goes back to the model, which chooses the next step. They repeat until there is an answer or a limit is reached [[1]](#references) [[2]](#references). So the model proposes, and your code decides. What the agent cannot do has to be impossible in the code, and not forbidden in the prompt.

## One message, step by step

A customer of an invented store writes: "I want to return the blue mug". This is a real run of our [example](example/README.md), with a small model on a laptop:

| Step | Who | What happens |
|---|---|---|
| 1 | Code | Gives the model the message, the orders of this customer, and the list of four tools |
| 2 | **Model** | Writes `refund_order("A1001")`. Nothing has happened yet |
| 3 | Code | Is it an order of this customer? Yes. Was it delivered in the last 30 days? 10 days ago |
| 4 | **Person** | Reads "Refund 18 euros to ana for A1001 (Blue mug), delivered 10 days ago", and says yes |
| 5 | Code | Makes the refund, writes it in the record of actions, and returns "Refunded 18 euros to the original payment method" |
| 6 | **Model** | Asks for no more tools, and writes the answer for the customer |

The model did two things: it chose the tool, and it wrote the answer. The text that the person approved was built by code, with the data of the order.

<!-- web: loop -->

## The loop is small

Without the limit of time and the **trace**, which is the record of each step, this is all of it:

```python
for _ in range(MAX_STEPS):                       # without a limit, it could continue for ever
    text, calls, turn = models.chat(messages, tools.DESCRIPTIONS)
    if not calls:
        return text                              # no more tools: this is the answer
    results = [tools.run(store, name, arguments) for name, arguments in calls]
    messages += [turn, *models.tool_results(turn, calls, results)]
return "I could not finish this. A person will continue with your request."
```

The complete version is in [agent.py](example/agent.py). There are libraries for this, and they help with saved state, retries, and long jobs. But the difficult part is not the loop. It is in `tools.run`: what exists, who may use it, and what it returns.

## What the code controls

| Part | Rule | In the example |
|---|---|---|
| **Who the user is** | It comes from the login, and never from the conversation | The store object has the user. No tool has it as an argument |
| **What exists** | A tool that is not there cannot be misused | `refund_order` has no amount, so nobody can convince the model to change it |
| **The rules** | They are checked inside the tool, each time | The owner, the state, and the 30 days |
| **What is private** | The same error for an order of another person and for one that does not exist | "This customer has no order B2001" |
| **Approval** | A person says yes to what cannot be undone, and sees facts from the data | The text of step 4. To cancel has no confirmation yet: it is a gap that you close in [protect.ipynb](example/protect.ipynb) |
| **The end** | A limit of steps and of time, and somebody who receives the job | 6 steps, 12 requests in total, and 120 seconds that are checked between steps. The sentence for the user is there; the list for the person is in [An agent in production](in-production.md) |
| **The record** | The code that acts writes what it did | `done`, apart from the answer |

OWASP calls the main risk *excessive agency*: more functions, permissions, or autonomy than the task needs [[3]](#references).

**What it receives from the start** matters too. In our first version, the model had to use a tool to see the orders. Sometimes it did not, and it asked the customer for the number. Now each message comes with the orders, and that failure disappeared. If it needs something in almost every task, give it.

## How it fails

| You see | Where to look first |
|---|---|
| **It asks and does not look**: "What is your order number?" | The description of the tool, or data that it should have from the start |
| **It explains and does not act.** The words are right, and nothing was done | The instructions, and a test that checks the action |
| **It acts after a question** | The instructions, the approval, and the rules of the tool |
| **It says that it did or undid something**, and it did not | Show the user the record of the complete conversation, next to the answer |
| **It repeats** the same tool with the same arguments | The error: does it say what is possible? |
| **It reaches the limit** | The trace, before you raise the limit |

**Try it:** in sections 1 to 6 of the notebook [level-1-one-agent.ipynb](example/level-1-one-agent.ipynb), you start with a model that only writes, give it tools, and then say no to a refund.

## Architecture decision: which actions does it have?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **It only reads**, and answers or writes a draft | You are starting, or an error costs a lot | A person does the action | The test shows that its proposals are right, and the action can be undone |
| **It acts, and a person approves** | The action moves money, sends something, or cannot be undone | Somebody has to be there, and if it asks for everything, people stop reading | A second person who checks a sample agrees with almost all the approvals, and an error would be cheap |
| **It acts alone, with limits in code** | It can be undone, or the limit makes the damage small | You find the errors later, in the record | The record shows an action that nobody asked for |

**A starting point:** let it read. Add one action, with its rules and its approval, when your tasks show that it chooses well. Then add the next one.

**Do not use an agent if** you can write the steps before you start. That is a [workflow](workflow-or-agent.md), and it is easier to test. If it only has to answer from documents, use [basic RAG](../basic-rag/README.md). And if you cannot say when a task ended well, define that first.

**How to connect the tools:** functions in your own code are the simplest for one system. A protocol such as MCP [[4]](#references) helps when several applications share the same tools.

**Signs in production:** more tasks reach the limit of steps, or the answers and the record of actions say different things.

## Ask your agent

```text
Read architectures/tool-agent/README.md in github.com/ai-systems-atlas/ai-for-engineers.
Look at the agent of this project: [folder]. Do not change anything yet.
Make a table of its tools: what each one can do with the worst arguments, where it checks who the user is, if the action can be undone, and who approves it.
Mark each rule that exists only in the prompt.
```

**Check its work:** for one tool, open the code and find the line that stops a user who asks for the data of another one. If it shows you a sentence of the prompt, that rule does not exist yet.

## Check that you understood

1. The prompt says "never refund more than 100 euros". What is missing?
2. The agent answers "I have cancelled your order". Where do you look to know if it is true?
3. Your agent asks for approval 200 times each day, and the person always says yes. Is it safe?

<details>
<summary><b>Answers</b></summary>

1. The limit in the tool. The sentence helps the model to choose, and an error or an attacker can take it to another place.
2. In the record that the code writes when it acts. The answer is only text.
3. No. Nobody reads the request number 150. Let the code decide the small ones, with a limit, and ask only for those that matter.

</details>

## The path

Three levels, and three ways to use them: read a page, try it in the notebook, or build with your coding agent.

### Level 1: one agent

1. **An agent: a model that chooses the next step.** You are here
2. **[Designing tools for a model](designing-tools.md).** What to return, what to accept, and how to say no
3. **[Prompt injection](prompt-injection.md).** When a text gives orders, and what stops it
4. **[Evaluating an agent](evaluating-an-agent.md).** Look at what it did, and then read what it says

**Try it:** the notebook [level-1-one-agent.ipynb](example/level-1-one-agent.ipynb), and then [evaluate.ipynb](example/evaluate.ipynb) and [protect.ipynb](example/protect.ipynb).

### Level 2: long work

5. **[Workflow or agent](workflow-or-agent.md).** How much freedom the job needs
6. **[State: continue without repeating](state-and-resumption.md).** What happens if the computer stops in the middle
7. **[One agent or several](several-agents.md).** What is won and lost when you divide the work

**Try it:** the notebook [level-2-long-work.ipynb](example/level-2-long-work.ipynb).

### Level 3: yours

8. **[Create your own agent](create-your-own.md).** From a sheet with five answers to a test that can fail

9. **[An agent in production](in-production.md).** An approval that arrives tomorrow, a service that does not answer, and a switch

**Try it:** the notebook [level-3-yours.ipynb](example/level-3-yours.ipynb) works without a model.

**Build it:** ask your agent: "Follow architectures/tool-agent/[AGENTS.md](AGENTS.md) to build an agent for this job: [job]."

**Then:** two larger examples are the [message desk](../message-desk/README.md), which receives messages of several kinds and saves each step, and the [model judge](../model-judge/README.md), which reviews the answers of another model.

## References

1. Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629). An early example of the loop.
2. Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Recommends simple patterns first, and clear stopping conditions.
3. OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). Covers minimum permissions, human approval, and checks outside the model.
4. [Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro), an open standard to connect AI applications with tools and data.

*The runs are from the [example](example/README.md), with a small model on one computer. The store and its customers are invented. The recommendations without a source are ours.*

---

**Level 1.** Next: [Designing tools for a model](designing-tools.md)
