---
area: generative-ai
level: intermediate
last_reviewed: 2026-12-23
learn: "Which type of transformer fits each job: to write, to search, to order, to classify, or to read images and sound."
---

# Types of transformers: which one for each job

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/types-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/types-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/types-dark.svg">
  <img src="assets/types-light.svg" width="100%" alt="Diagram of three types of transformer. To write: each token looks only at the ones before, and the next token comes out. To search: each token looks at both sides, and one vector comes out for the text. To order: it reads the question and a text together, and one score comes out.">
</picture>

**Before you start:** read [Inside an LLM: the transformer](README.md).

**In short:** the block is the same: attention and a small network, repeated. Three things make a type: **what each token may look at**, **what comes out**, and **what it was trained for**. An LLM looks only back and gives the next token. A model for search looks at both sides and gives a vector. Choose by what your code needs to receive: a text, a vector, a score, or a label.

## What a token may look at

An LLM has to predict the next token, so it cannot see it. That is right for writing, and it has a price. We compared the vector of `bank` in two sentences:

| Sentences | A model that looks only back (GPT-2 small) | A model that looks at both sides (bge-small) |
|-----------|---------------:|---------------:|
| "The **bank** of the river was covered…" and "The **bank** of the city was closed…" | **1.000** | 0.735 |

For GPT-2, after its last layer, both are exactly the same: `river` and `city` come later, and `bank` cannot see them. The tokens that come after can use everything, so an LLM still understands the sentence. But if you need one vector for each token, or for a text, a model that reads both sides is usually a better start.

| Family | Each token looks at | Its typical job | Known examples |
|--------|---------------------|-----------------|----------------|
| **Decoder** | The ones before | To write | GPT, Qwen, and most of the LLMs |
| **Encoder** | All of them | To read: vectors, scores, labels | BERT [[1]](#references) and many embedding models |
| **Encoder and decoder** | One part reads everything, and the other writes and looks at it | To turn one sequence into another | The first transformer, for translation [[2]](#references), and Whisper, from sound to text [[3]](#references) |

The family is not the job. There are embedding models and rerankers made from an LLM, such as [Qwen3-Embedding](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B). Read the page of the model: it says what it was trained for.

## What comes out

The same question, "I opened the box. Can I still send it back?", with three texts, and two small models that read:

| Text | To search: similarity of two vectors | To order: score of the pair |
|------|-----------:|-----------:|
| "Opened items can be returned within 14 days…" | 0.64 | 2.73 |
| "The gift box is made of blue paper and can be opened…" | 0.56 | −4.25 |
| "Express delivery takes 1 business day." | 0.51 | −11.09 |

Both put the right one first. The first model makes the vector of each text **once**, before any question, so it can search in a large collection. The second reads each pair, so it sees how they fit, and it has to read again for each question. For that reason search finds, and a reranker orders the few that remain. A study made the difference concrete: to find the most similar pair among 10,000 sentences, reading pairs took about 65 hours, and comparing vectors took about 5 seconds [[4]](#references).

The guide of RAG measures both with a larger collection: [types of embeddings](../../architectures/basic-rag/types-of-embeddings.md) and [search in stages](../../architectures/basic-rag/search-in-stages.md).

## Images and sound

A transformer needs a list of vectors, and it does not matter where they come from:

- **Images to read:** the image is cut into squares, and each square is a token [[5]](#references).
- **Sound to text:** Whisper takes 30 seconds of sound, as a list of small slices, and a decoder writes the words [[3]](#references).
- **Images to create:** a transformer can also learn to remove noise from an image, step by step. It does not write tokens one after another [[6]](#references).
- **An LLM that sees:** it often joins the two: one part turns the image into vectors, and the LLM reads them as a part of its context. So an image uses context too.

For your system the questions are the same as with text: what goes in, what comes out, and how you test it.

<!-- web: kinds -->

## Architecture decision: which type do you need?

| Your code needs | Start with | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **A new text**: an answer, a summary, code | An LLM, with instructions | It writes token by token, and it can invent | The output is always one of a few values. Then you need a label |
| **To find** similar texts in many | An embedding model | One vector loses details, such as a code or a "not" | The right text is found, and too low. Add a reranker |
| **To order** a few candidates | A reranker | It reads each pair, for each question | The right text is not in the candidates. Repair the search |
| **A label** from a fixed list | An LLM with the list, or embeddings and some examples | The LLM needs no examples; the embeddings answer faster, and need them | You have many messages, or many examples. See [the same task in nine ways](use-adapt-or-train.md) |
| **Text from sound** | A speech model | Names and numbers can be wrong | Your words are special. Test with your own recordings |
| **Data from an image or a scan** | An LLM that accepts images | It can read a wrong digit and sound sure | The format never changes. Then a reader of characters and rules can be enough |

**A starting point:** write what your code receives: text, vector, score, or label. That discards most of the options. Then take the smallest model that passes your test.

**Try it:** in section 4 of [level-1-understand.ipynb](example/level-1-understand.ipynb), compare the vectors of a word in your own sentences.

**Signs of a wrong type:** your code cuts a long text to take one word from it, you ask an LLM to compare a thousand texts one by one, or you use the similarity of two vectors as if it were a yes or a no.

## Ask your agent

```text
Read concepts/transformers/types-of-transformers.md in github.com/ai-systems-atlas/ai-for-engineers.
Look at each call to a model in my project: [folder].
For each one, tell me what my code needs (text, vector, score, or label), and what it asks for today.
Mark the calls where another type would be simpler, and tell me how you would test it. Do not change anything.
```

**Check its work:** open two of the calls and look at what the code does with the answer. If it recommends another model, ask for the page of its maker, and for a test with your data.

## Check that you understood

1. You need to find the 20 most similar tickets among 200,000. Which type, and why not a reranker?
2. An LLM looks only back. How can it understand "The bank of the river"?
3. Your code asks an LLM "Is this message urgent? Explain", and then searches for the word "yes". What do you change?

<details>
<summary><b>Answers</b></summary>

1. An embedding model: the vectors of the tickets are made once. A reranker would read 200,000 pairs for each search. It can order the 20 or 50 that you found.
2. The vector of `bank` does not change, but `river` sees `bank`, and the last token sees all of them. The next token comes from that last vector.
3. It needs a label, not a text. Limit the answer to the values that you accept, as in [Structured outputs](../structured-outputs.md), or use a classifier.

</details>

## References

1. Devlin et al., [BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding](https://arxiv.org/abs/1810.04805).
2. Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762).
3. Radford et al., [Robust Speech Recognition via Large-Scale Weak Supervision](https://arxiv.org/abs/2212.04356). The paper of Whisper.
4. Reimers and Gurevych, [Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks](https://arxiv.org/abs/1908.10084). Their computers and their models, of 2019.
5. Dosovitskiy et al., [An Image is Worth 16x16 Words](https://arxiv.org/abs/2010.11929).
6. Peebles and Xie, [Scalable Diffusion Models with Transformers](https://arxiv.org/abs/2212.09748).

*The numbers come from our run, with [kinds.py](../../site/simulators/transformers/kinds.py): GPT-2 small, `bge-small-en-v1.5` for search, and `ms-marco-MiniLM-L6-v2` for order. The recommendations without a source are ours.*

---

**Level 1.** Previous: [Long contexts: time, memory, and what gets lost](long-contexts.md) · Next: [Create and train a small transformer](create-a-small-one.md), the start of level 2
