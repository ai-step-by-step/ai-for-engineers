---
area: generative-ai
level: fundamental
last_reviewed: 2026-12-23
learn: "Why the same question can have two answers, what temperature and top-p change, and what they cannot repair."
---

# How a language model writes

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/writes-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/writes-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/writes-dark.svg">
  <img src="assets/writes-light.svg" width="100%" alt="Technical drawing of the choice of a token in four cases, for “The customer opened the box and found a”. With temperature 0, the most probable token, small, always wins. With 0.5, small has 18%. With 1, it has 2.8%, and thousands of tokens are possible. With top-p 0.9, only the best tokens that add up to 90% stay. In red: the same text is not a true text, a low temperature repeats, a high one breaks the sentence, and a cut does not check facts.">
</picture>

**Before you start:** read [What a model reads: tokens](README.md).

**In short:** a language model does one thing. It reads a text and gives a probability to each token of its vocabulary: how probable is it that this one comes next? Another step chooses one, adds it to the text, and the model reads everything again. A complete answer is this step, repeated. You control how to choose, with the temperature and top-p. You do not control if the probable is true.

## One step

We gave GPT-2 the text "The customer opened the box and found a". It gave a probability to its 50,257 tokens, and these are the first ones:

| Next token | Probability |
|------|---:|
| ` small` | 2.8% |
| ` box` | 2.7% |
| ` large` | 2.4% |
| ` package` | 1.3% |
| ` pair` | 1.2% |

No option wins clearly, and that is correct: a box can have many things inside. With "The Eiffel Tower is in the city of", the options are few. The model did not decide to doubt more in one sentence than in the other. It learned that from the texts.

The loop is short:

```python
for _ in range(count):
    p = probabilities(next_scores(text), temperature, top_p)   # one number for each token
    text += text_of(luck.choice(len(p), p=p))                  # choose one, add it, and read again
```

It writes from left to right, and it does not go back. If it starts with "Yes," the rest of the answer usually defends the yes. That is a reason to ask for the evidence first and the conclusion later, when your code has to use the conclusion.

## Two controls for the choice

- **Temperature** divides the scores before they become probabilities. Below 1, the favorites win more. Above 1, the rare ones get more opportunities. With 0, by convention, the favorite always wins.
- **Top-p** sorts the tokens, keeps the best ones until they add up to that part, such as 90%, and takes out the rest [[1]](#references).

| Temperature | Top-p | Tokens that can come next | One continuation |
|---:|---:|---:|---|
| 0 | | 1 | small box with a small amount of |
| 0.5 | 0.9 | 43 | box containing a bottle of water. |
| 1 | 0.9 | 2,968 | water bottle while on the floor. |
| 1 | 1 | 50,257 | very large pile of very large brown |
| 1.5 | 1 | 50,257 | few files engaging tradition. Many appropriate |

<!-- web: choice -->

With temperature 0, GPT-2 repeats itself: "a small box with a small amount of". The most probable token each time does not give the best text. With 1.5 the sentence breaks.

## Does variety cost right answers?

We asked a small assistant, Qwen2.5 of 494 million weights, about the warranty of ten products. Each time, the text with the answer was in the prompt:

| Temperature | Right | Different answers |
|---:|---:|---:|
| 0 | 10 of 10 | 10 |
| 0.5 | 30 of 30 | 17 |
| 1 | 30 of 30 | 25 |
| 1.5 | 21 of 30 | 30 |

At 0 we asked each question once, and at the others three times. Ten questions have at least ten different answers. Nine were wrong at 1.5. We saved six of them, and they are broken text.

Until 1, the words changed and the number did not. The fact was in the context, so its probability was near 100%, and there was almost nothing to choose. When the fact is **not** there, several numbers have a similar probability, and the temperature chooses which false one you read: see [Why a model invents](why-it-invents.md).

So a different answer each time tells you something. If you ask five times and the *fact* changes, the model is choosing between options. If only the words change, it is style. A study used this idea to detect invented facts by comparing the meaning of several answers [[2]](#references).

## Temperature 0 is not a guarantee

- **It is not more true.** If the favorite is false, you read the same false answer each time.
- **It is not always identical.** In a server, your request is calculated together with others, and small differences of the numbers can change a favorite when two are very near. A new version of the model changes more.
- **It is not always there.** Some models do not let you change the temperature. Look at the documentation of yours.

If your code needs a valid form, use a [structured output](../structured-outputs.md): it takes out the tokens that would break the format. If it needs a true value, check the value.

**Try it:** in sections 3 and 4 of [level-1-words.ipynb](example/level-1-words.ipynb), move both controls with your own sentence. And to see a model that you can read completely, with 61 sentences and no neural network, open the [tiny language model](../../labs/tiny-language-model/README.md).

## Architecture decision: how much variety do you allow?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Low temperature**, 0 to 0.3 | To extract, classify, call tools, or answer from a text | It repeats its error the same way | You need several ideas |
| **The value of the provider** | Conversation and writing | You have to test with several runs, because one can be luck | A test passes and fails without any change |
| **Several answers, and then choose** | You can check which one is good: with a test, a rule, or a person | Each answer uses tokens and time | The check cannot tell the good one |

**A starting point:** the value of the provider for text that a person reads, and a low one for data that your code reads. Change only one of the two controls. And before you touch them, look at the context: in most of the problems that we saw while making this guide, a fact was missing.

## Ask your agent

```text
Read concepts/language/how-a-language-model-writes.md in github.com/ai-systems-atlas/ai-for-engineers.
Find each call to a model in my project, and list its temperature and top-p, or say that it uses the default.
For the one that [extracts or decides something], run 10 real cases, 5 times each, without changing anything.
Tell me in how many cases the fact changed, and in how many only the words. Do not change a value before I see it.
```

**Check its work:** ask for the answers, and not only for the count. If a fact changes, first look at the text that the model received in that case. If it proposes temperature 0 as the solution to a false fact, ask what the first answer would be.

## Check that you understood

1. With temperature 0, the model says that the fan has 3 years of warranty. It is false. You run it 100 times. How many are false?
2. An evaluation passed yesterday with 9 of 10, and today it has 8 of 10. Nobody changed anything. Is it worse?
3. Why did temperature 1 not damage the answers about the warranty?

<details>
<summary><b>Answers</b></summary>

1. Probably all, or almost all. A constant answer is not a proof.
2. You cannot know it with 10 cases and one run. Repeat it, and look at which cases change.
3. The fact was in the context, so one number had almost all the probability. At 1 its rivals were too weak to be chosen. At 1.5 they were not, and the text broke.

</details>

## References

1. Holtzman et al., [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751). Presents top-p, and shows that the most probable text repeats itself.
2. Farquhar et al., [Detecting hallucinations in large language models using semantic entropy](https://www.nature.com/articles/s41586-024-07421-0).

*The numbers come from [words.py](example/words.py), [limits.py](example/limits.py), and [measure.py](../../site/simulators/language/measure.py). The table of right answers has one run with temperature 0 and three with the others. The recommendations are ours.*

---

**Level 1.** Previous: [What a model reads: tokens](README.md) · Next: [Embeddings: near does not mean equal](embeddings.md)
