---
area: generative-ai
level: intermediate
last_reviewed: 2026-12-23
learn: "What happens between your prompt and the next token, and which part to change when the answer is not good."
---

# Inside an LLM: the transformer

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/inside-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/inside-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/inside-dark.svg">
  <img src="assets/inside-light.svg" width="100%" alt="Technical drawing of a transformer in four steps. 1, numbers: each token becomes a vector. 2, look back: the token “to” takes information from the tokens before it, mostly from “Mary”. 3, transform: a small network changes each vector. Steps 2 and 3 repeat 12 times. 4, score: each token of the vocabulary gets a probability, and “Mary” gets 45%. In red, what each step means for you: it sees tokens and not letters, it sees only the context, what it learned can be old or wrong, and probable is not the same as true.">
</picture>

**Before you start:** you can read Python, and you know that a language model gives a probability to each possible next token. If not, read [How a language model writes](../language/how-a-language-model-writes.md). For the idea of attention without code, see [What does a transformer do?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-does-a-transformer-do.md)

**In short:** a transformer is a neural network that turns each token into a vector, lets each vector take information from the others, and repeats it in many layers [[1]](#references). In an LLM, the last vector becomes a score for each possible next token. So an answer depends on three things: the context, the **weights**, which are the numbers that training adjusts, and how one token is chosen from the scores. Those are three places where you can act. The fourth is to change the model.

## The path of a token

The examples of this page come from GPT-2 small, a model of 2019. It is old, and small enough to run on a laptop and to read completely: [transformer.py](example/transformer.py) has all of it, in NumPy.

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/pass-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/pass-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/pass-dark.svg">
  <img src="assets/pass-light.svg" width="100%" alt="One pass for each new token: tokens, vectors, 12 layers, scores, and one token chosen. Then the text is one token longer, and it goes in again.">
</picture>

| Part | What it does | Share of the weights |
|------|--------------|---------------------:|
| **Embedding table** | Gives each token its first vector: 768 numbers, the same in every text. GPT-2 also adds one for its position | 31.6% |
| **Attention**, in each layer | Each token takes information from itself and the tokens before it | 22.8% |
| **Feed-forward network**, in each layer | Changes each vector by itself, without looking at the others | 45.5% |
| **Output** | Compares the last vector with the whole table, and gives 50,257 scores | It uses the table again |

This is the loop, almost as it is in the file:

```python
x = token_table[ids] + position_table[:n]      # one vector for each token
for layer in range(12):
    x = x + attention(norm(x))                 # take from the tokens before
    x = x + network(norm(x))                   # change each vector, alone
scores = norm(x[-1]) @ token_table.T           # one score for each token of the vocabulary
```

`norm` keeps the numbers of a vector in a similar range. Look at `x = x + …`: no layer replaces the vector. Each one adds something to it, so the meaning is built little by little. The token `bank` starts with almost the same vector in "savings bank" and "river bank": the similarity is 1.00. For the river, the difference is largest after layer 10: 0.73. There, "a loan from the bank" has 0.89. At the end they are closer again: 0.93 and 0.97.

## Attention: what each token takes from the others

For each token, attention computes three vectors: a **query** (what I look for), a **key** (what I offer), and a **value** (what I give). The query is compared with its own key and the key of each token before it. `softmax` turns the results into shares that add up to 1, and the token takes that mix of the values:

```python
match = q @ k.T / sqrt(64)       # each query with each key. 64 = 768 numbers / 12 heads
match[future] = -infinity        # in an LLM, a token cannot see the ones after it
taken = softmax(match) @ v       # a mix of the values
```

This happens in 12 **heads** at the same time in each layer, and each head learned its own way to look. GPT-2 small has 144 of them.

It is easy to look at these shares and believe that they explain the answer. Test that idea:

<!-- web: heads -->

In the text "When Mary and John went to the store, John gave a drink to", GPT-2 gives 45% to `Mary`. The head that looks most at `Mary` is number 8 of layer 11, with 58%. Without it, `Mary` does not go down: it goes **up**, to 68%. We repeated it with ten sentences, with other names, places, and things, and it went up in all ten. A study of this same task in GPT-2 found that head too, and calls it a "negative" one, because it writes against the name that it looks at [[2]](#references).

**Attention says where a head looked, not why the model answered.** Another study found the same problem in other networks [[3]](#references). If a tool shows you a map of attention as the explanation of an answer, ask what happens when that part is removed.

## Layers: the answer is built step by step

The output can read the vector after any layer, not only after the last one. That shows how the prediction changes on the way. It is an approximation, known as the *logit lens*, and it is often unreliable, above all in the first layers [[4]](#references).

<!-- web: layers -->

After "The Eiffel Tower is in the city of", the favorite is `Rome` after layer 9, `London` after layer 10, and `Paris` only after layer 11. At the end, `Paris` wins with **7%**, and `London` has 6%. Nothing in the code looks up a fact in a list. The right answer won by little, and in the text, both would sound equally sure.

## From GPT-2 to the LLM that you use

The design is the same, with more of everything. Compare it with the model that our other examples use:

| | GPT-2 small | Qwen3-4B [[5]](#references) |
|---|---:|---:|
| Weights | 124 million | 4,000 million |
| Layers | 12 | 36 |
| Heads in each layer | 12 | 32 |
| Numbers in each vector | 768 | 2,560 |
| Context, in tokens | 1,024 | 32,768 |

Newer models also improve the parts: how a position is written, how a vector is normalized, and how the heads share keys and values to use less memory. And most assistants are trained again after learning to predict text, to follow instructions. GPT-2 was not, so it continues your text and does not answer you: see [From predicting text to an assistant](from-text-to-assistant.md).

**A transformer is not only for writing.** The same block also gives one vector for a text, to search; one score for a question and a text, to order; or a label for an image. What changes is where each token may look, and what comes out: see [Types of transformers](types-of-transformers.md).

## Architecture decision: which part do you change?

When the answers are not good, the inside of the model tells you where you can act:

| You change | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **The context**: prompt, retrieved text, results of tools | A fact or an instruction is missing | Every token is read, and uses time and memory: see [Long contexts](long-contexts.md) | The information is there, and the answer is still wrong |
| **The choice** of the token: temperature, or only the tokens that a format allows | You need a valid format, or less variety | A valid answer can be false. See [Structured outputs](../structured-outputs.md) | The format is right, and the content is not |
| **The weights**: fine-tuning | You need the same behavior in many calls, and you have good examples | Training data, and new tests for each version. It is not a reliable way to add facts. See [Use, adapt, or train](use-adapt-or-train.md) | A fact is missing. Go back to the context |
| **The model** | The task is too difficult for this one, or it needs a vector and not a text | All your tests again | A smaller one passes the same tests |

**A starting point:** the context first, because you can change it today and see what changed. See [Prompting, RAG, or fine-tuning](../../decisions/prompting-rag-or-fine-tuning.md).

### When it fails, where do you look?

| You see | It is probably | Look at |
|---|---|---|
| It gives a fact that you never gave it | The fact is not in the context, and it answers anyway | The complete text that the model received. [What it never read, it invents](create-a-small-one.md#what-nobody-told-it-it-invents) |
| The fact is in the context, and it gives another one | A long context, or many parts that look alike | The same question with only the necessary part: [long contexts](long-contexts.md#in-the-context-is-not-the-same-as-used) |
| It repeats itself, or it does not stop | The template of the chat, or a `base` model | The text with its marks: [a chat is one text](from-text-to-assistant.md#a-chat-is-one-text) |
| The answers are right, and your code must cut them | It is the wrong type | [What your code needs](types-of-transformers.md#architecture-decision-which-type-do-you-need): a label, a vector, or a score |
| The rules are clear, and it does not follow them | The model | The same test with a larger one, and with some examples: [the same task in nine ways](use-adapt-or-train.md#the-same-task-in-nine-ways) |

## Try it with your own text

**Try it:** in sections 2 and 3 of [level-1-understand.ipynb](example/level-1-understand.ipynb), follow your own sentence through the 12 layers, and turn off a head. Or use the terminal:

```sh
cd concepts/transformers/example
pip install numpy regex
python3 transformer.py "The Eiffel Tower is in the city of"
```

It prints the three favorites after each layer. The first time, it downloads GPT-2, about 550 MB. It needs Python 3.11 or newer, and no graphics card.

## Ask your agent

```text
Read concepts/transformers/README.md and example/transformer.py in github.com/ai-systems-atlas/ai-for-engineers.
Run it with this sentence: [a sentence that ends just before a fact of my work].
Show me the favorite tokens after each layer. Then add the fact at the start of the text, and run it again.
Explain what changed, only with those results.
```

**Check its work:** the percentages must come from a run: ask for the command. Be careful if it says that a layer "knows" or "decides" something, because the run shows a prediction and not a reason.

## Check that you understood

1. "The bear did not fit in the tent because it was too big." In GPT-2, can the token `it` use the word `big`?
2. Your assistant gives an old price, and it sounds sure. Which of the four parts do you change?
3. A tool shows that the model "looked" at the right paragraph. Does that prove that the answer comes from it?

<details>
<summary><b>Answers</b></summary>

1. No. `big` comes after `it`, and a token sees only itself and the ones before. The tokens from `big` on can use both.
2. The context: put the price of today in it. The old one is in the weights, or in a text that you gave it. Look at the prompt first.
3. No. You saw where some heads looked. Take the paragraph out, or change its fact, and see if the answer changes.

</details>

## The path

Two levels, with the same three ways to use them as in the guide of [basic RAG](../../architectures/basic-rag/README.md#the-path): read a page, try it in the notebook, or build with your agent.

### Level 1: understand the one that you use

1. **Inside an LLM: the transformer.** You are here
2. **[From predicting text to an assistant](from-text-to-assistant.md).** Why it answers you, and what a chat really is
3. **[Long contexts](long-contexts.md).** What more text changes in time, memory, and right answers
4. **[Types of transformers](types-of-transformers.md).** To write, to search, to order, to classify, and for images and sound

**Try it:** the notebook [level-1-understand.ipynb](example/level-1-understand.ipynb) opens two real models and looks inside.

**Go to level 2 when** you want to know where the weights come from, or you think that a model of your own could help.

### Level 2: create one, and decide

5. **[Create and train a small transformer](create-a-small-one.md).** Sounding right comes before being right
6. **[Use, adapt, or train from zero](use-adapt-or-train.md).** The same task in nine ways

**Try it:** the notebook [level-2-create.ipynb](example/level-2-create.ipynb) trains a small one, breaks it, and adapts a real one.

**Build it:** ask your agent: "Follow concepts/transformers/[AGENTS.md](AGENTS.md) to choose and test a model for my task: [task]."

## References

1. Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762). Presents the transformer, for translation.
2. Wang et al., [Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small](https://arxiv.org/abs/2211.00593). It counts from 0, so our head 8 of layer 11 is its 10.7.
3. Jain and Wallace, [Attention is not Explanation](https://arxiv.org/abs/1902.10186). It studies older networks, not LLMs.
4. Belrose et al., [Eliciting Latent Predictions from Transformers with the Tuned Lens](https://arxiv.org/abs/2303.08112). Calls the logit lens useful but often brittle, and proposes another one.
5. Qwen, [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B) and its [technical report](https://arxiv.org/abs/2505.09388).

*The numbers of GPT-2 come from our own run, with [measure.py](../../site/simulators/transformers/measure.py). To turn off a head, we replaced what it gives with zeros. It is a simple method, and other methods can give other numbers. The recommendations without a source are ours.*

---

**Level 1.** Next: [From predicting text to an assistant](from-text-to-assistant.md)
