---
area: generative-ai
level: fundamental
last_reviewed: 2026-12-23
learn: "What makes a model invent a fact, what each remedy gives in a test, and what must stay in your code."
---

# Why a model invents

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/invents-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/invents-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/invents-dark.svg">
  <img src="assets/invents-light.svg" width="100%" alt="Technical drawing of why a model invents, in four cases. 1, it always gives a next token, also when it has nothing to say. 2, without the fact, it gave ten false years of warranty for ten products, with a probability of 25% to 38% that the sentence does not show. 3, with the text of the product, ten of ten are right. 4, with the text of another product and permission to say “I do not know”, it said it 7 times of 10, and 3 answers were false or about another product. In red: silence is not an option, the sentence hides the doubt, the text must be the right one, and a rule helps but does not guarantee.">
</picture>

**Before you start:** read [How a language model writes](how-a-language-model-writes.md). For the idea without code, see [Why does AI make things up?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/why-does-ai-make-things-up.md)

**In short:** a model always has a next token, also when it does not have the fact. Then it writes a usual one, in a sentence as sure as the others. This is called **hallucination**. In our test, ten questions without the fact had ten false answers, also with a model three times larger. With the right text in the context, ten were right. The permission to say "I do not know" was enough for the larger model, and not for the small one. So put the fact in the context, let it leave the question without an answer, and check in code what you can.

## Ten products that do not exist

Our store and its products are invented, so no model can know their warranty. We asked two small assistants, Qwen2.5 of 494 million weights and of 1,540 million: "How many years of warranty does the Breeze F1 fan have?" They get one of three texts, and one of two rules. These are the answers, of 10, that are false or that speak about another product:

| It receives | Small, "answer in one sentence" | Small, and it may say "I do not know" | Larger, "answer in one sentence" | Larger, and it may say "I do not know" |
|---|---:|---:|---:|---:|
| **Nothing** | 10 | 10 | 10 | **0** |
| **The text of another product** | 10 | 3 | 10 | **0** |
| **The right text** | 0 | 0 | 0 | 0 |

<!-- web: invent -->

The permission is written in two ways, because "use only the text" has no sense without a text:

```text
With a text:     Use only the text. If the text does not have the answer, say exactly: I do not know.
Without a text:  If you are not sure, say exactly: I do not know.
```

So compare the two models inside a row, and not one row with another.

- **The larger model invented the same, until it had permission.** Its size did not stop it. What changed is that it follows the rule.
- **The wrong text is as bad as none.** The small one said six times that the product "does not have a warranty", and the text did not say that. The larger one took the years of the other product and gave them to this one. A customer would believe both.
- **A rule depends on the model.** "If you are not sure" worked 10 of 10 times in one, and in the other it did nothing. So test it with your model, and again when you change it.
- **The right text worked in the four cases.** To bring it is the work of [RAG](../../architectures/basic-rag/README.md) and of the tools of an agent.

## The doubt is inside, and the sentence hides it

When the small model writes "3-year" for the fan, the number 3 has 35%. For the ten products without a text, the invented number had between 25% and 38%. With the right text and the simple rule, it had almost 100%. The information was there, and the sentence has the same words in both cases.

Can you use that probability as an alarm? Partly:

| Answer of the small model | Its least probable token |
|---|---:|
| 10 facts that it knows, such as the capital of Peru | 28% to 91% |
| 10 things that do not exist, such as the capital of Veltania | 1% to 27% |

In this test the two groups do not mix, by one point. But look at the larger model with the text of another product: it gave nine false numbers, with 74% to 96%, and one true fact about the wrong product. It was sure of what it had read, and it was about another thing. So a low probability is a reason to check, and a high one is not a proof. There is another problem: a rare word also has a low probability, and it can be true.

A study with much larger models found that they can estimate quite well if they know an answer, and that this gets worse with new kinds of tasks [[1]](#references). Many APIs do not give you these probabilities. Then you can ask several times and see if the fact changes.

## Why does nobody repair it?

There is progress, but several causes stay:

- **The task is to continue.** The text that it learned from has few sentences that end with "I do not know".
- **Tests give points to who guesses.** A study argues that a model which leaves a question empty gets the same as one that is wrong, so guessing is the best strategy for the ranking [[2]](#references).
- **People prefer to be told yes.** Assistants also learn from what people prefer, and those preferences sometimes reward an answer that agrees with the user more than a true one [[3]](#references).
- **Some facts are rare.** Something that appears once in the training is hard to learn, and nothing marks it as weak.

You can see the first cause in a very small case: [a transformer that invents the warranty of a product that it never saw](../transformers/create-a-small-one.md#what-nobody-told-it-it-invents).

## Four remedies, and what each one leaves

| Remedy | What it gives | What it leaves |
|---|---|---|
| **The fact in the context**: search, a tool, or a document | The largest change of our test | The text can be the wrong one, or old |
| **Permission not to answer**, and an exact sentence for it | From 10 false answers to 3 or to 0, with the wrong text | It also uses it with a question that it could answer. Count both errors |
| **The source of each fact** | A person, or your code, can look | A source can be real and not say that. See [Check the draft](../../architectures/basic-rag/answering-with-sources.md#check-the-draft) |
| **A check in code** | A number of the answer must be in the text that it received | It does not detect a true number in a false sentence |

And one that is not in the table, because it is not a remedy: "do not invent" in the prompt. The model has only a weak signal of when it does it.

**Try it:** in sections 2 and 3 of [level-2-limits.ipynb](example/level-2-limits.ipynb), change the text and the rule, and look at the probability of each token.

## Architecture decision: what may the model say from memory?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Anything** | Ideas, drafts, and code that is run and tested. An error is seen or costs little | You are the one who checks | Someone uses the answer without checking |
| **Only what is in the context** | Facts of your company, policies, and prices | It leaves questions without an answer, and the search has to be good | The test shows many "I do not know" with the text in front |
| **Nothing: the model chooses, and code writes the fact** | An error has legal or medical consequences, or moves money | Less natural, and each case has to be programmed | The cases are too many for templates |

**A starting point:** only the context for facts, and from memory for language. The model can explain and summarize with its own words, and the number, the date, and the name come from your data.

**Signs in production:** answers with numbers that no document has, or a count of "I do not know" that never changes: zero is also suspicious.

## Ask your agent

```text
Read concepts/language/why-it-invents.md in github.com/ai-systems-atlas/ai-for-engineers.
In my project, write 20 questions: 10 that my data answers, and 10 similar ones that it does not.
Run them, and give me two numbers: how many of the first ten had no answer, and how many of the others were invented.
For each invented one, show me the exact text that the model received.
```

**Check its work:** the 10 without an answer must look real: a product that you do sell, with a question that no document answers. If it says that there are 0 inventions, read the ten answers yourself.

## Check that you understood

1. You add "do not invent, and be exact" to the prompt. The next answer is right. Is it solved?
2. The answer gives a source, and the document exists. Is the fact true?
3. Your assistant never says "I do not know". Is it good?

<details>
<summary><b>Answers</b></summary>

1. One answer does not show it. Repeat it with questions that your data does not answer, and count.
2. Not for sure. Open the document: it must say that same thing, about that same case.
3. Probably not. Some user asked something that your data does not have. Look for those questions first.

</details>

## References

1. Kadavath et al., [Language Models (Mostly) Know What They Know](https://arxiv.org/abs/2207.05221).
2. Kalai et al., [Why Language Models Hallucinate](https://arxiv.org/abs/2509.04664).
3. Sharma et al., [Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548).

*The numbers come from one run of [limits.py](example/limits.py), with [measure.py](../../site/simulators/language/measure.py), temperature 0, and ten questions in each case. They are few: they show the direction, and not the exact size. The recommendations are ours.*

---

**Level 2.** Previous: [Embeddings: near does not mean equal](embeddings.md) · Next: [Context and memory](context-and-memory.md)
