---
area: generative-ai
level: intermediate
last_reviewed: 2026-12-23
learn: "What a longer context changes in time and memory, and why a model can miss a fact that is in front of it."
---

# Long contexts: time, memory, and what gets lost

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/context-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/context-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/context-dark.svg">
  <img src="assets/context-light.svg" width="100%" alt="Technical drawing in four steps. 1, read: all the tokens pass through the layers, 1,000 in 0.13 seconds and 8,000 in 1.20. 2, keep: the keys and values of each token stay in memory, 98 megabytes with 8,000 tokens. 3, write: each new token uses what was kept, 0.007 to 0.009 seconds each. 4, find: in a list of 120 orders, the right city was found 18 times of 20 at the start, 4 in the middle, and 12 at the end. In red, what each step means for you: the user waits for this, each open conversation needs its own, a change at the start loses it, and in the context is not the same as used.">
</picture>

**Before you start:** read [Inside an LLM: the transformer](README.md).

**In short:** each token that you send is read by all the layers, and stays in memory while the model writes. So a longer context means more waiting before the first word, and more memory for each conversation. And a fact that is in the context can still be missed: in our test, a small model found it 18 times of 20 at the start of a list, and 2 to 4 times near the middle. The largest context that a model accepts is not the largest that it uses well.

## Reading and writing are different work

When you send a prompt, the model does two things:

1. **It reads** all the tokens together, in one pass. Attention compares each one with all the ones before.
2. **It writes** one token each time. It does not read everything again, because it kept the keys and the values of each token, in each layer. This is the **KV cache**.

We measured it with Qwen2.5-0.5B, on a laptop with an M1 Max:

| Tokens in the context | To read them | To write each new token | Memory of the KV cache |
|------:|------:|------:|------:|
| 500 | 0.06 s | 0.007 s | 6 MB |
| 1,000 | 0.13 s | 0.007 s | 12 MB |
| 2,000 | 0.25 s | 0.007 s | 25 MB |
| 4,000 | 0.51 s | 0.008 s | 49 MB |
| 8,000 | 1.20 s | 0.009 s | 98 MB |

- **Reading grows with the text.** Up to 4,000 tokens, twice the text is twice the time. From 4,000 to 8,000 it is already 2.3 times, probably because the comparisons of attention grow faster: with twice the tokens, four times as many. In short texts, the rest of the work hides it.
- **Writing almost does not change** here. But an answer has many tokens: after a context of 8,000, the first word takes 1.2 seconds, and 200 tokens take about 1.7 more. The context decides the first wait, and the length of the answer decides the second.
- **Memory grows in proportion.** In this model, each token needs 12,288 bytes, whatever it says.

The numbers of your model and your computer are others. The form is what you can expect.

### Calculate the memory before you need it

Multiply five numbers of the model. The last one is the bytes of each number, 2 here:

| Model | Layers | Key and value heads | Size of a head | Key and value | Bytes | For each token |
|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-0.5B | 24 | 2 | 64 | 2 | 2 | 12,288 bytes |
| Qwen3-4B | 36 | 8 | 128 | 2 | 2 | 147,456 bytes |

With 32,768 tokens, one conversation with Qwen3-4B needs about 4.8 GB only for this, more than its weights when they are compressed to 4 bits. With ten conversations open at the same time, ten times that. The data is in the `config.json` of each model. Qwen3-4B has 32 heads for the queries, and they share 8 for the keys and values, to use less memory. The size of a head is a separate number there. A study of large models found that, with less memory for each token, the context can be up to 32 times longer [[1]](#references).

## Reuse what was read

If two calls start with the same text, the second one can use the KV cache of the first and read only what is new. Many servers and APIs offer it, with names such as *prompt caching*.

It works only from the start and while the text is **identical**. One different token, and everything after it is read again. So the order of your prompt matters:

| Put first | Put last |
|-----------|----------|
| Instructions and examples, which do not change | The date, the name of the user, the question |
| Documents that many calls share | The search results of this question |

A clock in the first line of the system message is enough to lose it in every call.

## In the context is not the same as used

We made lists of orders, such as "Order A4821: 3 blue mugs, to Lisbon, sent.", and asked: "To which city does order A4821 go?". The answer is always in the list. We moved the line to five places, with 20 lists for each one.

<!-- web: context -->

All the results:

| Where the line is | 10 orders, 213 tokens | 40 orders, 734 | 120 orders, 2,135 |
|-------------------|----:|----:|----:|
| At the start | 20 of 20 | 20 | 18 |
| At 25% | 19 | 11 | **2** |
| In the middle | 13 | 8 | **4** |
| At 75% | 11 | 8 | 6 |
| At the end | 19 | 20 | 12 |

It accepts 32,768 tokens, and it already misses with 213, in the middle of ten orders. So a long text is not necessary to fail. That the lines look alike is probably a part of it, and we did not test that apart. With 120 orders it is much worse. There are ten cities, so 2 of 20 is what luck gives.

When it fails it does not say so. In 38 of its 58 errors with 120 orders, it answered the same city, Lyon.

Is it only because the model is small? One 3 times larger, of the same family, found 20, 13, 15, 14, and 18 of 20 in the same places with 120 orders: 80 of 100, and not 42. It is better, with the same form: the start and the end are the best places, and it still misses in the others. This larger model moved the limit, and did not remove it.

A known study found the same form in larger models of 2023: better at the start and at the end, and worse in the middle [[2]](#references). It changes with the model and the task. Another study tested 17 models. They were almost perfect at finding one isolated sentence, and almost all of them got much worse in harder tasks as the text grew [[3]](#references). So "it found the needle" does not tell you how it will do with your work.

**Why does it happen?** We know that the model fails there, and the exact reason inside is still studied. One possible part of it: the shares of attention add up to 1, so all the tokens compete for them, and a line that looks like the other 119 has little to make it different.

### What we tried

| Change, with 120 orders | Right, of 100 |
|--------|------:|
| The list, and the question after it | 42 |
| The question before **and** after the list | 41 |
| Only 10 orders, with the right one among them | 82 |

Repeating the question did not help here. In the study of 2023 it helped a lot in one task, with some models [[2]](#references): test it, because it is easy. What helped was **less text**. And for this question, the best tool is not a model: `orders["A4821"]` is right every time.

**Try it:** in section 6 of [level-1-understand.ipynb](example/level-1-understand.ipynb), measure your computer, and look for the fact in short and long lists.

## Architecture decision: what do you do with a lot of text?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Send everything** | It fits, and your test passes with the fact at the start, in the middle, and at the end | Time and memory in each call | The answers fail only with long inputs, or the first word takes too long |
| **Send everything, with the same start** | Many questions about the same documents | The start cannot change | The documents are different for each user |
| **Search first, and send a few parts** ([RAG](../../architectures/basic-rag/README.md)) | The answer is in a few parts | What the search does not find, the model cannot use | The questions need the complete text, such as a summary |
| **In parts, and then join** | A summary, or data from each page | More calls, and what joins two parts can be lost | The parts depend much on each other |
| **A query in code** | The question has an exact key, such as an order | It needs structured data | The question is in free words |

**A starting point:** the shortest context that passes your test. Before you send more, ask which line of the answer needs it.

**Signs in production:** the first word takes longer each week (the history grows), the server has no memory with few users (the KV cache), or the right answers fall when the documents are longer.

## Ask your agent

```text
Read concepts/transformers/long-contexts.md in github.com/ai-systems-atlas/ai-for-engineers.
Take 10 questions of my project whose answer is in one paragraph: [file].
For each one, put that paragraph at the start, in the middle, and at the end of an input as long as my longest real one.
Give me the right answers in each place, the time to the first word, and the same with only the paragraph.
Then calculate the memory of the KV cache for my model, with the numbers of its config.json, and for [number] users at the same time.
```

**Check its work:** open three wrong answers, and look for the paragraph in the text that was sent. A limit of the server can cut the start without an error, and that is another problem.

## Check that you understood

1. Your prompt starts with "Today is 23 December, 10:42". Why is each call slow, also with caching?
2. The model accepts 200,000 tokens. Do you send the 150,000 of the manual?
3. The answers are right in your tests and wrong with real users. Their documents are ten times longer. What do you test first?

<details>
<summary><b>Answers</b></summary>

1. The minute changes, so the start is different, and everything is read again. Put the date near the end.
2. You can try, and compare. Ask for facts at the start, in the middle, and at the end, and measure the time. If only a few parts matter for each question, search first.
3. The same questions with the same facts, inside documents of that size. If they fail, send less text before you change the model.

</details>

## References

1. Pope et al., [Efficiently Scaling Transformer Inference](https://arxiv.org/abs/2211.05102).
2. Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172).
3. Hsieh et al., [RULER: What's the Real Context Size of Your Long-Context Language Models?](https://arxiv.org/abs/2404.06654)

*The numbers come from our run, with [context.py](../../site/simulators/transformers/context.py): Qwen2.5-0.5B-Instruct, with numbers of 2 bytes, on a Mac with an M1 Max. The size of Qwen3-4B comes from its [config.json](https://huggingface.co/Qwen/Qwen3-4B/blob/main/config.json). The recommendations without a source are ours.*

---

**Level 1.** Previous: [From predicting text to an assistant](from-text-to-assistant.md) · Next: [Types of transformers: which one for each job](types-of-transformers.md)
