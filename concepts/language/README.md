---
area: generative-ai
level: fundamental
last_reviewed: 2026-12-23
learn: "What a model reads in place of words, why the same text can cost double, and which problems are born there."
---

# What a model reads: tokens

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/words-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/words-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/words-dark.svg">
  <img src="assets/words-light.svg" width="100%" alt="Technical drawing of how a model reads and writes, in four steps. 1, cut: “ strawberry” with its space is one token, and without the space it is three: st, raw, berry. 2, number: each token has a number in the vocabulary, and the model sees only those numbers. 3, score: after “The customer opened the box and found a”, small has 2.8% and box 2.7%. 4, repeat: the chosen token is added, and it starts again. In red, what each step means for you: it does not see letters, limits count tokens, probable is not true, and it cannot go back.">
</picture>

**Before you start:** you can read Python. For the idea without code, see [What is a token?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-a-token.md)

**In short:** a language model does not receive letters or words. Before it, a program called **tokenizer** cuts the text into pieces from a fixed list, the **vocabulary**, and changes each piece into its number. Those pieces are the **tokens**. The limits of a model, its speed, and usually its bill are counted in tokens. So the same content can use the double, only because of its language or its format.

## The same data, very different sizes

These are the tokens of GPT-2, a model of 2019 that learned mostly from English, and of Qwen2.5, a newer one that learned from many languages:

| Text | Characters | GPT-2 | Qwen2.5 |
|------|-----------:|------:|--------:|
| You can return any item within 30 days of delivery, if it is not used. | 70 | 17 | 19 |
| The same rule, in Spanish | 90 | 35 | 23 |
| The same rule, in Japanese | 25 | 38 | 18 |
| `{"order_id": "A1001", "status": "delivered", "days_since_delivery": 10}` | 71 | 26 | 27 |
| `A1001,delivered,10` | 18 | 7 | 11 |
| `3f2b8c1e-9a47-4d10-b6de-0c5a7e12f983` | 36 | 31 | 34 |

- **The language matters, and the model too.** GPT-2 uses double for Spanish. The newer one uses only 4 more than for English. So "one token is four characters" is an approximation for English, and it can fail outside of it.
- **The format matters.** The same data in CSV has 19 tokens less than in JSON, which has 26: they are names, quotes, and marks. They also explain what each value is, so do not remove them without a test.
- **Identifiers are very expensive.** Those 36 characters use more than a complete rule in English, and the model has to copy them piece by piece.

<!-- web: tokens -->

## Where the pieces come from

Nobody writes the vocabulary. A usual method starts with single characters, or bytes, and joins the pair that appears most, again and again, until the list has the size that you want [[1]](#references). GPT-2 has 50,257 tokens. A frequent word gets its own piece, and a rare one is built from several:

| Text | Tokens in GPT-2 |
|------|--------|
| ` kettle` | 1 |
| ` Kettle` | 2 |
| ` KETTLE` | 4 |
| ` ketle`, with a mistake | 2 |

The space before a word is part of its token. That is why ` strawberry` is one token and `strawberry`, at the start of a text, is three: `st`, `raw`, `berry`. For the model they are different inputs, and it had to learn that they mean the same.

**The vocabulary belongs to the model.** The number 41236 is ` strawberry` only in GPT-2. If you count with the tokenizer of another model, the result is another one, as you saw in the table.

## Problems that are born here

| You see | Why | What to do |
|---------|-----|------------|
| It counts the letters of a word badly | It received one number, and not ten letters | Ask for code that counts, or count in your own code |
| It makes mistakes with long numbers | GPT-2 cuts `1234567890` into `123`, `45`, `678`, `90`. A study found that the way to cut the digits changes how well a model adds [[2]](#references) | Do the arithmetic in code: the model decides what to calculate, and a function calculates |
| It changes a character of an identifier | It copies some 30 pieces without meaning | Give each item a short number, `1` to `20`, and change it back in your code |
| Your limit of characters fails with some users | Their language uses more tokens | Measure in tokens, with the tokenizer of your model |
| The answer is cut in the middle | You reached the maximum of tokens for the answer | Look at the reason of the stop that the API gives, and do not use an incomplete answer |

**Try it:** in section 2 of [level-1-words.ipynb](example/level-1-words.ipynb), cut your own texts, and compare a table in three formats.

## Architecture decision: how do you send your data?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **JSON**, with names | The data has levels, or each record is different | The names repeat in each record | You send many equal records, and the names are most of the tokens |
| **A table**, with the names once | Many records with the same few columns | With many columns, the value is far from its name | It confuses columns in your test |
| **Sentences** | Few facts, and they need an explanation | The words repeat in each record, and somebody has to write them | You have more than a few records |

**A starting point:** the format that you already have. Count its tokens, and remove first the fields that the task does not use: that also takes out information that can confuse the model. Then compare formats with your own test, because a shorter one is not better if the answers get worse.

**Signs in production:** the tokens for each request grow and nobody changed the prompt, or the users of one language get more cut answers.

## Ask your agent

```text
Read concepts/language/README.md in github.com/ai-systems-atlas/ai-for-engineers.
Take 20 real requests of my system: [file or place]. First, remove the personal data.
Count their tokens with the tokenizer of the model that I use, and not with another one.
Give me the share of each part: instructions, examples, data, history, and question.
Then show the three fields or texts that I could remove, and what test would tell us if the answers get worse.
```

**Check its work:** ask which tokenizer it used, and how it knows that it is the one of your model. Some providers do not publish it and give a function to count. If it divided the characters by four, ask for a count.

## Check that you understood

1. Your prompt has 20 records with an identifier of 36 characters each. What do you change first?
2. A model fails to say how many "r" are in "strawberry". Is it a sign that it is a bad model?
3. You change to another model and keep the limit of 3,000 tokens for the documents. What can happen?

<details>
<summary><b>Answers</b></summary>

1. Give each record a short number, and keep the pair in your code. Here an identifier has 31 to 34 tokens, so 20 of them have more than 600, and the model could copy one badly.
2. Not of the thing that you need. It does not receive the letters. Test it with your task, and use code to count.
3. The same documents have another number of tokens. Some could stay out, or you could use less than you can. Count them again.

</details>

## The path

Two levels, with the same three ways to use them as in the guide of [basic RAG](../../architectures/basic-rag/README.md#the-path): read a page, try it in the notebook, or build with your agent.

### Level 1: words

1. **What a model reads: tokens.** You are here
2. **[How a language model writes](how-a-language-model-writes.md).** One token each time, and what temperature changes
3. **[Embeddings: near does not mean equal](embeddings.md).** Meaning as a list of numbers, and why opposites are neighbors

**Try it:** the notebook [level-1-words.ipynb](example/level-1-words.ipynb) opens GPT-2 on your laptop, without an account.

### Level 2: limits

4. **[Why a model invents](why-it-invents.md).** What a fact in the context changes, and what a rule does not
5. **[Context and memory](context-and-memory.md).** A chat remembers only what your code sends again

**Try it:** the notebook [level-2-limits.ipynb](example/level-2-limits.ipynb) uses a small assistant, also on your laptop.

**Build it:** ask your agent: "Follow concepts/language/[AGENTS.md](AGENTS.md) to give memory to this chat: [project]."

**Then:** how a model does all this inside is in [Inside an LLM: the transformer](../transformers/README.md).

## References

1. Sennrich et al., [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909). The method of joining frequent pairs, applied to translation. Language models took it from there.
2. Singh and Strouse, [Tokenization counts: the impact of tokenization on arithmetic in frontier LLMs](https://arxiv.org/abs/2402.14903).

*The numbers come from [words.py](example/words.py) and [measure.py](../../site/simulators/language/measure.py). The recommendations without a source are ours.*

---

**Level 1.** Next: [How a language model writes](how-a-language-model-writes.md)
