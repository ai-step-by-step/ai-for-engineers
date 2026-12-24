---
area: generative-ai
level: fundamental
last_reviewed: 2026-12-22
---

# How a language model writes

![Animated diagram. The text "the lamp has a warranty of" waits for its next word. The model gives a probability to each option: 2 with one half and 3 with one half. One is chosen by chance, 3, and added to the text. The sentence sounds right and it is false. With a longer context, the model sees the word lamp and gives all the probability to 2.](assets/how-a-language-model-writes.svg)

*Real results of the [tiny language model](../labs/tiny-language-model/README.md). [View without animation](assets/how-a-language-model-writes-static.svg).*

**In short:** a language model gives a probability to each possible next piece of text. One is chosen, it is added, and the model starts again. It looks for what is probable, and that is not always what is true.

**Use this when** you want to understand why a model writes so well, and why it can be wrong with the same confidence.

**Try it:** the [lab](../labs/tiny-language-model/README.md) has a model that you can read completely.

## What to remember

- **It writes one piece at a time,** and each piece depends on the ones before.
- **It only sees its context.** What is out of it does not exist for the model.
- **Probable is not true.** A false sentence can have the form of the true ones.
- **It does not look for the answer in a database,** unless you give it one: see [Basic RAG](../architectures/basic-rag/README.md).

## Go deeper

<details>
<summary><b>1. Pieces: what the model reads</b></summary>

A model works with numbers, so the text is cut into pieces, called **tokens**. A common word can be one piece, and a rare one several. One way to learn them is to start with letters and join the pairs that appear most [[1]](#references).

In the lab, after 120 joins:

| Word | Pieces | |
|------|--------|---|
| kettle | `kettle` | It appears often |
| teapot | `t` `e` `a` `p` `o` `t` | It never appeared |

This is why limits are counted in tokens and not in words, and why a model can fail to count the letters of a word: it does not see them.

</details>

<details>
<summary><b>2. Probabilities: what the model gives</b></summary>

After "the kettle", the tiny model gives: `arrived` 50%, `is` 25%, `has` 25%. It counted its text, and nothing more.

A modern model does not count. It is a neural network that learned from a very large quantity of text, and it can give a good probability to sentences that it never saw. Many use a design called **transformer**, which decides how much each piece of the context matters for the next one [[2]](#references). To look inside one, see [Inside an LLM](transformers/README.md).

</details>

<details>
<summary><b>3. Choice: why the answer changes</b></summary>

The model gives probabilities, and another step chooses:

- **Temperature 0:** the most probable one. The same text gives almost always the same answer.
- **Higher temperature:** the others have more opportunities, so there is more variety and more surprise.

Temperature 0 does not make the answer true. If the most probable word is wrong, it is wrong every time.

</details>

<details>
<summary><b>4. Context: what the model can see</b></summary>

All the lamps of the lab have a warranty of 2 years. We asked the tiny model to complete "the lamp has a warranty" 100 times:

| It sees the last… | "3 years" (false) |
|---|---|
| 4 words: "has a warranty of" | 47 of 100 |
| 5 words: "**lamp** has a warranty of" | 0 of 100 |

With 4 words, the product is out of its sight, and it completes the sentence in one of the two usual ways.

A modern model sees thousands of pieces, but the idea stays: if the fact that you need is not in the context, the model can only use what is usual.

The lab also asks a real model, `qwen3:4b-instruct`, for the years of warranty of the lamp:

| Context | First options |
|---|---|
| Only the question | 2 (48%), 3 (24%), 1 (21%) |
| "All lamps have a warranty of 2 years." and the question | 2 (almost 100%) |

If the context says 9 years, it answers 9. The model uses what you give it, and it does not check it.

</details>

<details>
<summary><b>5. Why it says false things</b></summary>

"The lamp has a warranty of 3 years" was never in the text of the tiny model. It joined true parts in a false way, and nothing in its method could notice.

This is called **hallucination**. In modern models it has more causes: one study argues that training and tests give points for guessing and not for saying "I do not know" [[3]](#references).

The tiny model has a quality that a modern one does not have: if it never saw the context, it stops. A modern model continues, and it sounds equally sure.

**What you can do:** give the facts in the context, ask for the source, let it say that it does not know, and check with code what you can.

</details>

<details>
<summary><b>6. From completing text to answering</b></summary>

A model that only completes text can continue a question with another question. To make it answer, it is trained again with examples of instructions and with preferences of people. That changes what is probable. It does not add a step that checks the truth.

</details>

**Keep reading:** [Inside an LLM: the transformer](transformers/README.md) · [The LLM as a system component](the-llm-as-a-system-component.md) · [Prompting, RAG, or fine-tuning](../decisions/prompting-rag-or-fine-tuning.md) · [Structured outputs](structured-outputs.md)

## References

1. Sennrich et al., [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909). Cuts words into pieces by joining frequent pairs.
2. Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762). Presents the transformer.
3. Kalai et al., [Why Language Models Hallucinate](https://arxiv.org/abs/2509.04664). Argues that training and evaluation reward guessing.
