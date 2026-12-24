---
area: generative-ai
level: intermediate
last_reviewed: 2026-12-22
---

# Prompting, RAG, or fine-tuning: how to decide

![Animated diagram. Three columns. If the model lacks instructions, improve the prompt, which changes what you ask. If it lacks facts, use RAG, which changes what it can read. If it lacks a behavior, consider fine-tuning, which changes the model itself. Start on the left and move right when a test shows the need.](assets/what-is-missing.svg)

*[View without animation](assets/what-is-missing-static.svg).*

**In short:** ask what the model is missing. For clear instructions, improve the prompt. For facts, give it the documents. For a behavior that instructions do not achieve, consider fine-tuning.

**Use this when** a model does not answer as you need and you are choosing what to change.

## Decide

```mermaid
flowchart TD
    S["Does it fail with<br/>a clear prompt?"] -->|No| P["Prompting"]
    S -->|Yes| F["Is it missing<br/>facts?"]
    F -->|Yes| C["Do the documents<br/>fit in the context?"]
    C -->|Yes| L["Send them<br/>in the prompt"]
    C -->|No| R["RAG"]
    F -->|No| B["Do you have many<br/>good examples?"]
    B -->|Yes| T["Consider<br/>fine-tuning"]
    B -->|No| E["Collect examples,<br/>or try another model"]
```

They can be combined: a RAG system also needs a good prompt.

## When NOT to use each one

- **Prompting alone:** the answer depends on facts that the model does not have.
- **RAG:** the documents are few and fit in the prompt, or the answer is a record in a database.
- **Fine-tuning:** the facts change, users have different permissions, or you need to cite a source.

## Go deeper

<details>
<summary><b>The same questions, answered in three ways</b></summary>

The [basic RAG example](../architectures/basic-rag/example/README.md) has 8 short documents from a fictional store. The same model answered the same 17 questions:

| What the model received | Answers with the right fact |
|-------------------------|-----------------------------|
| Only the question | 7 of 17 |
| All the documents that the user may read | 14 of 17 |
| The 3 passages found by the search (RAG), and the checks in code | 15 of 17 |

- **Without documents, it guessed.** Asked "Do you deliver to Germany?", it answered "Yes, we deliver to Germany!". The store does not. Some of the 7 correct answers are lucky too: 30 days to return an item is a common policy.
- **With all the documents, a small model missed one more.** Once it said that it could not find a fact that was there. The difference is small, and with a larger model there may be none: with a model that reasons before it answers, both got 17 of 17, before we made that check stricter. With so little text, sending it all is simpler. RAG becomes useful when the documents do not fit, or when sending them all is too slow or costly.
- **RAG lost one right answer in a check.** The model wrote 16 right answers, and our code rejected one because it did not repeat the limit of the source. The other two rows have no checks, so nothing stops an invented number there.
- **One question failed in the three:** the documents list the countries where the store delivers, and the model did not conclude that Germany is not one of them. More text does not repair that.
- **Fine-tuning was not tested** here. [Another example](../concepts/transformers/use-adapt-or-train.md) adapts a small model to one task, and compares it with a prompt and with embeddings.

Try some of the questions in the [notebook](../architectures/basic-rag/example/level-1-prototype.ipynb), or run them all with `python3 compare.py`.

</details>

<details>
<summary><b>Compare the criteria</b></summary>

| Criterion | Prompting | RAG | Fine-tuning |
|-----------|-----------|-----|-------------|
| Changes | What you ask | What it can read | The model itself |
| You need | Clear instructions, a few examples | Documents and a search | Many good examples and a way to train |
| Updating a fact | Edit the prompt | Update the document | Prepare data and train again |
| Citing the source | If the text is in the prompt | Yes | Not reliably |
| Permissions per user | You choose what to send | Filter the search | Not inside one model |
| Main risk | Long instructions that conflict | The right passage is not found | Old facts, and a model you must maintain |

</details>

<details>
<summary><b>Why fine-tuning is a weak way to add facts</b></summary>

It is natural to think that training a model on your documents teaches it what they say. A study that compared both approaches found that RAG consistently did better, and that models struggled to learn new facts through unsupervised fine-tuning [[1]](#references). The result depends on the models and the method, so test it if your case is different.

There are also practical reasons: a fact inside the model is hard to correct, to delete, or to hide from some users.

</details>

<details>
<summary><b>When fine-tuning is worth testing</b></summary>

- The format or the tone must be very consistent, and a prompt with examples does not achieve it.
- A smaller model must do one narrow task that a larger one already does well.
- You have a test set, so you can show that the trained model is better than a good prompt.

</details>

<details>
<summary><b>How much fits in the context?</b></summary>

It depends on the model. As a reference, Anthropic suggested in 2024 including the whole knowledge base in the prompt if it is smaller than about 200,000 tokens, around 500 pages [[2]](#references). Models can also miss details in a long context [[3]](#references), so test with your own questions.

A context that is too small may cut your text without an error. The example sets the size in [with_ollama.py](../shared/with_ollama.py) for that reason.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. In the answers that fail, is an instruction, a fact, or a behavior missing?
2. How much text do your documents have, and does it fit in the context of your model?
3. How often do the facts change?
4. Do all users have the right to see the same information?
5. Which test would show that the more complex option is better?

</details>

**Keep reading:** [Basic RAG](../architectures/basic-rag/README.md) · [Evaluating a RAG system](../concepts/evaluating-a-rag-system.md) · [Workflow or agent](../architectures/tool-agent/workflow-or-agent.md)

## References

1. Ovadia et al., [Fine-Tuning or Retrieval? Comparing Knowledge Injection in LLMs](https://arxiv.org/abs/2312.05934).
2. Anthropic, [Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval). Published in 2024; context sizes change.
3. Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172). The effect varies by model and task.
