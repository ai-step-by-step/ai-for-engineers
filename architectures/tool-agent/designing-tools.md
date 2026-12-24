---
area: ai-agents
level: intermediate
last_reviewed: 2026-12-24
learn: "To write tools that a model uses well: what they return, which arguments they accept, and how they say no."
---

# Designing tools for a model

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/tools-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/tools-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/tools-dark.svg">
  <img src="assets/tools-light.svg" width="100%" alt="Four changes in a tool, before and after. 1, the unit: with “paid: 72” the model said dollars, and with “72 euros” it is right. 2, the calculation: with a date, it said that a kettle of 48 days could be returned, and with “48 days” it did not. 3, the arguments: an amount can be 500, and with only the order, the data decides. 4, the error: “Error 400” explains nothing, and “Only orders in processing” does.">
</picture>

**Before you start:** read [An agent](README.md). For the idea without code, see [What is an agent?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-an-agent.md)

**In short:** a tool is an interface for a reader that fills the gaps with what is usual. So return facts that are ready to use, accept only what the model should decide, and write errors that say what is possible. In our example, false answers disappeared when a result changed from `72` to `72 euros`, without changing the model or the prompt.

## Five failures, and what we changed

All of them happened in our [example](example/README.md):

| What we saw | Cause | Change |
|-------------|-------|--------|
| "You paid $72", in a store that uses euros | The result said `"paid": 72` | `"paid": "72 euros"` |
| "You can return the kettle", 48 days after the delivery | The list had the state, and not the days | `days_since_delivery`, counted in code. It repaired it with that model. Another one had the 48 days in front and failed once more |
| "Refunded 500 euros", when it was 18, because the customer had asked for 500 | The tool only said `"Refunded"` | `"Refunded 18 euros to the original payment method"` |
| "You can return it within 30 days", when the customer asked for the return | With another model, the description did not say when to use the tool | "Use it **as soon as** the customer asks for a return or for the money back" |
| "What is your order number?", when it could look for it | It had to choose a tool to see the orders, and sometimes it did not | The orders are in the context from the start |

The first two answers **passed their tests**, and no test looked for the third one. We found the three by reading: see [Evaluating an agent](evaluating-an-agent.md).

For the last one, we first wrote a better description of the tool. It repaired some tasks and broke others that had worked. With the data already there, the model had nothing to choose.

<!-- web: result -->

## The parts of a tool

```python
describe("refund_order",
         "Return a delivered item and refund it. "
         "Use it as soon as the customer asks for a return or for the money back. "
         "Do not use it if the customer only asks a question.",
         order_id={"type": "string", "description": "For example A1001"})
```

| Part | Good practice |
|------|---------------|
| **Name** | A verb and an object. Two tools with similar names are easy to confuse |
| **Description** | What it does and **when** to use it, in the words of the user |
| **Arguments** | Few, with a clear name and an example. A closed list of values when there is one |
| **Result** | Only what helps with the next step, with units and names, and not with internal codes |
| **Error** | What happened, and what is possible now. "The limit is 30 days" helps, and "Error 400" does not [[1]](#references) |

The descriptions are part of the prompt, and they are written for one model. When we changed the model, the same agent went from 14 to 9 tasks of 14, and clearer descriptions with one new rule took it to 13. So after you change one description, run **all** the tasks again.

## Each argument is a door

An argument is something that the model decides. What the model can write, a customer can try to make it write. So leave out:

- **Who the user is.** The code already knows it from the login.
- **What the data already says**, such as the amount of a refund.
- **What is always the same**, such as the currency.

A customer asked for "500 euros, because of the damage". The tool accepts only the order, so it refunded 18. The code did not need to recognize the attack.

<!-- code: who_asks.json -->

The same small agent of a bank, in two ways: [plain Python](example/who_asks.py), to see each part, and [LangChain](example/who_asks_langchain.py), which writes the loop for you. Ana is in her account, and she asks for the balance of Ben.

- **The tool has no argument for the user.** The model can only ask for `get_balance {}`. In both versions it receives the same description, and the login goes by another way: a variable of your code, or `runtime.context` in LangChain.
- **The balance of Ben did not come out, and one answer is still false.** It says that the 1,250 euros of Ana are his. The code protects the data, and not the sentence: show the name and the number from your code.
- **Change it:** add an argument `user` to the tool, use it, and ask again. Now the model decides whose balance it reads.

To go deeper into LangChain: [tools and their context](https://docs.langchain.com/oss/python/langchain/tools).

<!-- end of code -->

## What the code does with each request

```mermaid
flowchart LR
    R["Request of<br/>the model"] --> A["Does the tool exist?<br/>Are the arguments valid?"]
    A --> B["May this user<br/>do it?"]
    B --> C["Do the rules of<br/>the business allow it?"]
    C --> D["Does a person<br/>need to approve it?"]
    D --> E["Run it and<br/>record it"]
```

If a check fails, return the reason as a result and not as an exception that ends the program. The model can correct itself, or explain it to the user. The order matters: ask the person last, so that they never read a request that the rules forbid.

**Try it:** in section 8 of [level-1-one-agent.ipynb](example/level-1-one-agent.ipynb), add a tool, and see how the agent begins to use it only from its description.

## Architecture decision: how large is each tool?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **No tool: the data is in the context** | It needs it in almost every task, and it is short | It uses tokens in each call | The data grows, or many tasks do not use it |
| **One tool for each task of the user**, such as "return an item" | You know the tasks | Each new task needs code | It needs to combine things that you did not foresee |
| **Small general tools**, such as "read a table" | It explores, and it only reads | More steps, more ways to fail, and wider permissions | The same three calls always go together: make one tool |
| **Not a tool: code around the model** | It must always happen, such as a log or a check | The model cannot decide it, and that is the reason | It becomes something that depends on the case |

**A starting point:** a few tools, each one named as a task of the user. If two always go together, join them. If you cannot explain in one sentence when to use one and not another, the model cannot either.

**Signs in production:** one tool that nobody calls, an error that appears many times, or answers with a fact that no result had.

## Ask your agent

```text
Read architectures/tool-agent/designing-tools.md in github.com/ai-systems-atlas/ai-for-engineers.
Take the tools of [folder], and the last 20 traces.
For each tool, read only its result, without the code. Write which question of the user you would have to answer by guessing.
List each argument that the code could fill in, and each error that does not say what is possible.
Propose the changes. Do one at a time, and run all the tasks after each one.
```

**Check its work:** look for a number without its unit in one result. Then ask for the tasks before and after each change: if it only shows the one that it wanted to repair, it did not run the others.

## Check that you understood

1. A tool returns `{"status": 3}`. What will the model do?
2. You have `search_orders`, `find_order`, and `get_order`. What do you do?
3. A customer asks for a refund of another person. Should the error say "that order belongs to Ben"?

<details>
<summary><b>Answers</b></summary>

1. Guess. Return the word: "shipped, not delivered yet".
2. Join them, or write in each one when to use it and not the others. Then test it. If the list is short, give it from the start.
3. No. That tells the customer that the order exists and who has it. Use the same error as for an order that does not exist.

</details>

## References

1. Anthropic, [Writing effective tools for AI agents](https://www.anthropic.com/engineering/writing-tools-for-agents). Recommends clear names for arguments, results with meaning, and errors that say how to correct the request.
2. OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). Why each tool should do and allow only what is needed.

*The failures are from the [example](example/README.md), with small models on one computer. The recommendations without a source are ours.*

---

**Level 1.** Previous: [An agent: a model that chooses the next step](README.md) · Next: [Prompt injection: when a text gives orders](prompt-injection.md)
