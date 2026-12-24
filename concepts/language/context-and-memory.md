---
area: generative-ai
level: fundamental
last_reviewed: 2026-12-23
learn: "Who remembers in a chat, what each way to shorten a conversation loses, and where to keep a fact that must not be lost."
---

# Context and memory

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/keeps-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/keeps-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/keeps-dark.svg">
  <img src="assets/keeps-light.svg" width="100%" alt="Four ways to continue a conversation, and what a small model answered about 8 of them. Send everything: 278 tokens, 8 of 8 order numbers and 2 of 8 addresses right. Only the last 3 exchanges: 124 tokens, 0 of 8 order numbers and 0 of 8 addresses right. A summary by the model: 172 tokens, 0 of 8 order numbers and 3 of 8 addresses right. Facts saved by code: 118 tokens, 8 of 8 order numbers and 6 of 8 addresses right.">
</picture>

**Before you start:** read [Why a model invents](why-it-invents.md). For the idea without code, see [What does AI remember?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-does-ai-remember.md)

**In short:** a model does not remember your conversation. Each time, it starts from zero and reads the text that you send: that text is the **context**. If a chat seems to remember, it is because a program sends the old messages again. So memory is a decision of your code: what to keep, in which form, and when to delete it. In our test, the facts saved by code won against sending everything, with less than half of the tokens.

## The model starts from zero each time

This is all the memory of a simple chat:

```python
turns.append({"role": "user", "content": question})
answer = model.reply([rules, *turns])                       # everything, again
turns.append({"role": "assistant", "content": answer})
```

Take out `*turns`, and it does not know what you said one minute ago. Some APIs keep the conversation for you. The work is the same: somebody sends it to the model again.

This has a price that grows. If each question and its answer have 100 tokens, exchange 50 sends 5,000, and the 50 exchanges together have sent about 127,000. And there is a maximum, the **context window**. When you pass it, some systems give an error, and others cut the start without telling you.

## What each way loses

We wrote 8 conversations with a store. At the start, the customer gives an order number and an address. After three other questions, they say "I moved. Please send it to 8 Garden Street". Three questions later, we ask for both facts:

| The code sends | Tokens | Right order number | Right address | It gave the old address |
|---|---:|---:|---:|---:|
| **Everything** | 278 | 8 of 8 | 2 of 8 | **6** |
| **The last 3 exchanges** | 124 | 0 of 8 | 0 of 8 | 0 |
| **A summary** by the same model, and the last 2 | 172 | 0 of 8 | 3 of 8 | 5 |
| **Facts saved by code**, and the last 2 | 118 | 8 of 8 | 6 of 8 | 0 |

With a model three times larger, the addresses were better: 7, 0, 6, and 8 of 8. The order number was the same: 8, 0, **0**, and 8.

This test is hard for some of them, and easy for another one. The two facts are always older than the last 3 exchanges, so cutting could not win. We did not tell the summary which facts to keep. And we wrote the patterns of the last row for these two facts.

<!-- web: memory -->

- **Everything is not always enough.** Both addresses were there, and the small model took the first one 6 times. A context with two versions of a fact asks the model to decide which one counts.
- **Cutting does not warn you.** Without the order number, the small model wrote in 7 of 8 cases a number such as `1234567890` that nobody had said. The larger one did it once.
- **A summary is another answer of a model.** Without being asked for it, the small one dropped the order number in 7 of 8, and the larger one in all of them. One wrote that the store does not sell gift cards, and in the conversation it does. If a fact must stay, ask for it by its name, and check that it is there.
- **Saved facts replace.** The new address takes the place of the old one, so there is nothing to confuse. The two errors of the small model were of another kind: one gave the order number as the address, and another did not give any.

The saved facts are not magic either: we wrote the pattern that looks for an order number and an address. A fact that nobody expected is lost.

## Three places for what you want to keep

| Place | What it is for | Example | Who deletes it |
|---|---|---|---|
| **The context** | What this step needs | The question, the rules, the text found | Nobody: it ends with the call |
| **The state** of the task | What must survive this conversation or a failure, with a name and one value | The order, the address, what was already paid | Your code, when the task ends |
| **The memory** between conversations | What will help another day | "Prefers answers in Spanish" | The user must be able to see it and delete it |

The state belongs in a database, and the model asks for it or your code puts it in the context. How to continue a task after a failure is in [State and resumption](../../architectures/tool-agent/state-and-resumption.md).

**Memory between conversations needs more care.** What enters there comes back in all the future contexts. So a wrong fact repeats, a private one can appear in front of another person, and an instruction hidden in a document can stay to live there: see [Prompt injection](../../architectures/tool-agent/prompt-injection.md). Save facts with their source and their date, separate them by user in code, and do not save what you would not show to that user.

## More space does not solve it

Models accept longer contexts each year. That moves the limit, and two problems stay. The first is time and memory for each token: see [Long contexts](../transformers/long-contexts.md). The second is that what is in the context is not always used: several models answered worse when the fact was in the middle of a long text [[1]](#references), and in a harder test, only half of 17 models worked well at the length of 32,000 tokens, although all of them accepted that length or more [[2]](#references).

So the question is not "does it fit?". It is "what does this step need?". The team of Anthropic describes it as looking for the smallest group of tokens with a lot of information that makes the result probable [[3]](#references).

**Try it:** in section 4 of [level-2-limits.ipynb](example/level-2-limits.ipynb), have a conversation, change a fact, and compare the four ways.

## Architecture decision: what do you do with a long conversation?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Send everything** | Short conversations, and most prototypes | It grows with each message, and keeps the old versions of a fact | The first word is slow, or it uses a fact that was corrected |
| **Only the last ones** | Each question is almost independent | It loses the start without a warning | Users repeat what they already said |
| **A summary** of the old part | The thread of the ideas matters more than the exact facts | One more call, and it can drop or invent. Keep the original | An exact number or name is lost |
| **Facts saved by code** and the last ones | You know which facts the task needs | You have to define them, and keep them correct | Each conversation needs different ones: let a model propose them, and check them |

**A starting point:** send everything, with a measure of the tokens, and save apart from the first day the facts that would hurt to lose. When it becomes long, combine: saved facts, a summary for the thread, and the last messages as they are.

**Signs in production:** the user writes "I already told you", the answers get worse after message 20, or an old address appears again.

## Ask your agent

```text
Read concepts/language/context-and-memory.md in github.com/ai-systems-atlas/ai-for-engineers.
In my chat, find what is sent to the model in message 1, 10, and 30. Show me the complete text, without personal data, and its tokens.
Tell me what happens when it does not fit: who cuts, what is cut, and if anybody is told.
Then write 5 conversations where the user corrects a fact, and measure how often the answer uses the new one.
```

**Check its work:** ask for the real text that was sent, and not for the code that builds it. Look for the correction of the user in message 30. If it proposes a summary, compare three summaries with the original, and look for the numbers.

## Check that you understood

1. You close the chat and open another one, and the assistant knows your name. Did the model learn it?
2. The user corrects their address. Both are in the context. What would you do?
3. Your summary of 200 tokens replaced a conversation of 5,000. What must you still have?

<details>
<summary><b>Answers</b></summary>

1. No, its weights are the same. A program saved it and put it in the context.
2. Save the address as a fact with one value, and send that one. If you send the history too, say in the rules that the saved facts count more.
3. The original, for as long as your policy allows. If the summary dropped a fact, it is the only way to recover it.

</details>

## References

1. Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172).
2. Hsieh et al., [RULER: What's the Real Context Size of Your Long-Context Language Models?](https://arxiv.org/abs/2404.06654)
3. Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).

*The numbers come from one run of [limits.py](example/limits.py), with [measure.py](../../site/simulators/language/measure.py), temperature 0, and 8 invented conversations with the same form. They are few, and with another model the order can change: use your own conversations. The recommendations are ours.*

---

**Level 2.** Previous: [Why a model invents](why-it-invents.md)
