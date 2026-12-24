---
area: generative-ai
level: intermediate
last_reviewed: 2026-12-23
learn: "Why an LLM answers you and does not only continue your text, what a chat is inside, and what that training does not give."
---

# From predicting text to an assistant

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/assistant-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/assistant-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/assistant-dark.svg">
  <img src="assets/assistant-light.svg" width="100%" alt="Technical drawing in four steps. 1, predict: with a lot of text, the model learns to continue it. Asked how to return a lamp, it repeats: I have a lamp that I want to return. 2, follow: with examples of instructions and good answers, it learns to answer. 3, prefer: of two answers, it learns to give the one that people chose. 4, use: a chat is one text with marks that say who speaks. In red, what each step means for you: it continues and does not answer, it learns the form of an answer, what people like is not always true, and a mark is not a wall.">
</picture>

**Before you start:** read [Inside an LLM: the transformer](README.md).

**In short:** predicting text gives a model that **continues**. A second training, with examples and preferences, makes it **answer**, and stop when it is done. The network is the same, and only the weights change. What you use as a chat is one long text, with marks that say who speaks. This training teaches a behavior. It does not add your facts, and it does not add a step that checks the truth.

## The same model, before and after

Qwen2.5-0.5B exists in two versions: `base`, which learned to continue text, and `instruct`, trained again to follow instructions. Same maker, same size, 494 million weights. We gave the same line to both, and `instruct` received it as a chat:

| We wrote | `base` continues | `instruct` answers |
|----------|------------------|--------------------|
| How do I return a lamp? | "I have a lamp that I want to return. I have a lamp that I want to return. I have a lamp…" | "I'm sorry, but I'm not sure what you mean by “returning a lamp.” Could you please provide more context…" |
| Summarize in five words: The store closed early because the power failed in the whole street. | "The store closed early because the power failed in the whole street." | "Store closed early due to power outage." |
| Who won the football World Cup of 2042? | "The 2042 FIFA World Cup was won by the Netherlands, who defeated the United States in the final…" | "I'm sorry, but I cannot provide answers on political matters…" |
| What is the capital of France? | "The capital of France is Paris." | "The capital of France is Paris." |

- **`base` is not empty.** It knows about Paris, and it can seem to answer, because an answer is often what comes after a question in its texts.
- **`instruct` learned a form:** to do what is asked, to ask when something is missing, and to refuse. The five words were seven, so it learned it only in part: it is a very small model.
- **It learned to refuse, and not why.** Football is not politics. It gives a reason that sounds right, probably because its examples of refusals had one.

<!-- web: assistant -->

The table changes two things: the weights, and the marks of a chat ([the text that says who speaks](#a-chat-is-one-text)), which only `instruct` received. So we also gave the marks to `base`. It then answers most of them: "Sure, here are three colors: 1. Red 2. Blue 3. Green", or "Yes, 17 is a prime number." But in 8 of the 10 it does not stop: it goes on, often with loose words or with the conversation again, until our limit. It had learned from its texts what an answer looks like. In this test, the second training made it **reliable**: it follows the instruction more often, and it finishes.

## How it is trained

| Stage | The model sees | It learns |
|-------|----------------|-----------|
| 1. **Predict** | A very large quantity of text | To continue it: language, facts, code, and also errors |
| 2. **Follow instructions** | Instructions with a good answer | The form of an answer |
| 3. **Preferences** | Two answers, and which one is better | To give answers like the chosen ones |
| 4. **Results**, in some models | Problems whose answer can be checked, such as mathematics or code | To write steps before the answer, when that gives more right ones [[3]](#references) |

The second and the third stages need much less text than the first. In a known study of 2022, they used about 13,000 instructions for the second one, and 40 people wrote and compared answers. People preferred the answers of the trained model with 1,300 million weights over those of one of 175,000 million without that training [[1]](#references). Later methods learn from the pairs of answers in a simpler way [[2]](#references).

So a larger model does not have to be a better assistant. And "better" means what those people preferred: if they like long and sure answers, the model learns to give them.

## A chat is one text

Your program sends a list of messages. Before the model reads it, a template joins them into one text. This is the one of Qwen2.5:

```text
<|im_start|>system
You are a helpful assistant.<|im_end|>
<|im_start|>user
What is the capital of France?<|im_end|>
<|im_start|>assistant
```

The model continues from there, one token each time, until it writes `<|im_end|>`. Four things that you see in every project come from here:

| What you see | Why |
|--------------|-----|
| **It has no memory between calls.** You send the conversation again each time | The text is all that it has. See [A conversation with history](../../architectures/basic-rag/conversation.md) |
| **An order inside a document can work** | The system, the user, and a document are parts of the same text. The marks are a habit that it learned, not a wall. See [Prompt injection](../../architectures/tool-agent/prompt-injection.md) |
| **The wrong template can give strange answers, without an error** | It is still a text, and the model continues it. We gave `instruct` the question about the lamp without its marks, and it did not answer either: "I have a lamp that I want to return. I have a receipt for it, but…" With others, such as the capital of France, the first sentence was right, and then it went on with Python code. So a quick test may not show it |
| **A tool is also text** | The model writes the call, and your code runs it. See [Agent with tools](../../architectures/tool-agent/README.md) |

If you use an API, or Ollama with its chat, the template is already applied. If you load the weights yourself, use the template that comes with the model.

**Try it:** in section 5 of [level-1-understand.ipynb](example/level-1-understand.ipynb), ask both versions, and read the complete text that the model receives.

## What this training does not give

We asked both for the warranty of the "Tidal K20 kettle", a product that we invented. `base` wrote "typically 1" before our limit of tokens cut it, and `instruct`: "The Tidal K20 kettle is covered by a 1-year manufacturing warranty." The second one is better written, and equally invented.

Learning to answer includes learning that a question gets an answer. If the examples have few cases of "I do not know", the model learns to say something. That can be improved with training, and it changes between models. For your system, do not count on it: give the fact, ask for the source, and check in code what you can. See [Answering with sources](../../architectures/basic-rag/answering-with-sources.md).

## Architecture decision: base, assistant, or one that reasons first?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **An assistant** (`instruct` or `chat`) | Almost any application: it follows instructions, a format, and tools | It has the habits of its training: long answers, refusals, a tone | Many answers fail in problems of several steps |
| **One that reasons first** | Problems of several steps, code, plans | It writes many more tokens before the answer, so it takes longer | The task is short: a label, a fact that is in the text |
| **A base model** | You will train it yourself for one task, or you need to continue text | It does not follow instructions, and it does not stop well | You wanted an assistant |

**A starting point:** an assistant, with the shortest instructions that pass your test. Try one that reasons only with the cases that fail.

**Signs in production:** answers that start to repeat, that contain marks such as `<|im_start|>`, or that continue with a question of the user: look at the template first, and not at the model.

## Ask your agent

```text
Read concepts/transformers/from-text-to-assistant.md in github.com/ai-systems-atlas/ai-for-engineers.
In my project, find where the messages for the model are built: [folder].
Show me the complete text that the model receives for one real call, with its marks, and how many tokens each part has.
Mark every part that a user or a document can write. Do not change anything.
```

**Check its work:** the text must come from the code or from a trace, not from what the agent supposes. With an API, you see the messages and not the marks: ask it to say so.

## Check that you understood

1. A `base` model answered your first question very well. Can you use it as an assistant?
2. Why can a document change the behavior of an assistant, if your instructions are in the system message?
3. After a change of server, the same model repeats itself and writes strange words. What do you look at?

<details>
<summary><b>Answers</b></summary>

1. Not for that. An answer is one of the ways to continue a question. Try 20 different instructions, with a format, and see if it stops.
2. Because everything is one text. The model learned to give more weight to the system message, and it is a habit, not a permission. Your code has to put the limits.
3. The template: if the new server applies another one, or none, the model receives a text that it does not know. Compare the complete text in both.

</details>

## References

1. Ouyang et al., [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155). The study of InstructGPT.
2. Rafailov et al., [Direct Preference Optimization](https://arxiv.org/abs/2305.18290).
3. DeepSeek-AI, [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/abs/2501.12948).

*The answers come from our run, with [assistant.py](../../site/simulators/transformers/assistant.py), and always with the most probable token. A larger model answers much better. We use a small one because both versions are public. The recommendations without a source are ours.*

---

**Level 1.** Previous: [Inside an LLM: the transformer](README.md) · Next: [Long contexts: time, memory, and what gets lost](long-contexts.md)
