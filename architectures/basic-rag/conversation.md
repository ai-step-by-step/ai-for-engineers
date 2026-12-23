---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "To complete a question with the conversation, and to see when that changes what the user asked."
---

# A conversation with history

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/conversation-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/conversation-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/conversation-dark.svg">
  <img src="assets/conversation-light.svg" width="100%" alt="The user asks “And if it has my name on it?”. A model completes it with the last turns: “And if the item has my name on it?”. The search, the answer model, and the checks work with the completed question.">
</picture>

**Before you start:** read [Answering with sources](answering-with-sources.md).

**In short:** in a chat, people write "and for a gift?". The search does not see the conversation, so it looks for those words and nothing else. Add one step before it that brings the topic back: join the question with the one before, or ask a model to complete it. The rest of the system stays the same.

## What fails without it

A user asks "How long does standard delivery take?", and then "And the fast one?". For the search, the second question has no topic. In our example, the right chunk falls to place 15, and the system says that it could not find the answer.

| You search with | "And the fast one?" becomes | Problem |
|-----------------|-----------------------------|---------|
| **The question as it is** | And the fast one? | It has no topic |
| **Joined with the one before** | How long does standard delivery take? And the fast one? | It answers the old question again, and it only sees one turn back |
| **Completed by a model** | And how long does fast delivery take? | One more call, and the model can change what the user asked |

## Complete the question

The model receives the last turns and the new question, and writes only a question. This is the main part of the instructions. [chat.py](example/chat.py) has all of them, with an example from another topic:

```text
Rewrite the last question so that a person who did not read the conversation can understand it.
- Keep what the last question asks, with its own words. Add only what is missing:
  what "it" or "that one" refers to, or the topic.
- If the last question is already clear alone, or starts another topic, copy it without changes.
- Do not answer it, and do not add details that the user did not mention.
```

Then the search and the answer use the completed question:

```python
def reply(db, history, question, user):
    full = complete(history, question)      # the first question of a conversation stays as it is
    result = rag.answer(db, full, user, asked=question)
    history.append({"question": full, "answer": result["answer"]})
    return result
```

**The answer model does not read the history.** It receives the completed question and the chunks, so each fact still needs a source from this search, and not from something that was said before. The price is that "say it shorter" or "thanks" do not work: they are not questions for the documents. Decide in your interface what to do with them.

## Check what the model wrote

The completed question decides what is searched, so treat it as a draft too:

- **Numbers.** Our check lets the answer repeat a number of the question. A number that the model invents while it completes the question would look like something that the user said. So the code accepts only numbers that are in the conversation. If there is another one, it uses the question as it was.
- **Size.** One line, and less than 300 characters. If the model answers in place of completing, it often writes more.
- **Show it.** Our chat writes "Understood as: ..." under the answer. The user sees the error before you do.

**The history belongs to one user.** Keep it with their session, never accept it from the browser, and delete it with a date. If the permissions of a person change, start a new conversation: the old answers can have facts that they may not read now.

## What we measured

20 second questions, and then 10 that we did not use to write the instructions. In 6 of the 30, the user changes the topic. The model is `qwen3:4b-instruct`. "Right" means that the fact for the last question is there, with its source:

| Search with | Right chunk first | In the first 3 | Right answers |
|-------------|------------------:|---------------:|--------------:|
| **As it is** | 16 of 30 | 21 of 30 | 16 of 30 |
| **Joined with the one before** | 17 of 30 | 30 of 30 | **30 of 30** |
| **Completed by a model** | 26 of 30 | 30 of 30 | 22 of 30 |

**The simplest way won, and we did not expect it.** But these conversations are short: 29 of the 30 have only one question before. So we took the 24 that need their history, and put a question about another topic in the middle:

| Search with | In the first 3 | Right answers |
|-------------|---------------:|--------------:|
| **As it is** | 15 of 24 | 10 of 24 |
| **Joined with the one before** | 11 of 24 | 3 of 24 |
| **Joined with all of them** | 20 of 24 | 15 of 24 |
| **Completed by a model** | 22 of 24 | 17 of 24 |

Now the question before does not have the topic, so joining only that one is worse than doing nothing. Joining all of them and completing are close: 15 and 17 in one run can be [chance](improving.md#compare-before-each-change).

**What the numbers do not show.** We read the 30 answers of the joined questions. All of them repeat the answer to the old question before the new one, and one says something false about it: that a blender has 2 years of warranty, when the store gives 3. The completed questions answer only what was asked.

Completing adds about 0.3 seconds, and it creates its own errors. You see them only if you read the completed questions:

| The user wrote | The model completed | What happened |
|----------------|---------------------|---------------|
| I lost mine. | I lost my gift card. **How long is it valid for?** | It repeated the question of before, and answered that |
| What are 100 worth? *(points)* | What are 100 **euros** worth? | Another question |
| What does error E-42 mean? *(after asking about countries)* | What does error E-42 mean **for the delivery service?** | It mixed the old topic with the new one |

Repeat it with `python3 chat.py measure --answers`, and add `--between` for the longer conversations.

<!-- web: talk -->

**When not to complete a question:** if it is the first one, if it is already clear alone, or if it is a code or an exact name, which a model can change. Each call that you do not make is also an error that cannot happen.

**Try it:** in section 2 of [level-2-chat.ipynb](example/level-2-chat.ipynb), have a conversation and look at each completed question.

## Architecture decision: what to do with the history?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **No history**, each question alone | A search box, or a form | People have to repeat the topic | Your traces have questions such as "and that one?" |
| **Join the question before** | Short conversations, with one more question about the same thing | It answers the old question again, and fails if the topic is two turns back | Your traces have longer conversations |
| **Complete the question** with a model | Longer conversations, where the user wants one short answer | One more call on each turn, its own errors, and only a small advantage over joining all of them in our test | The questions need several searches |
| **All the conversation to an agent** that decides what to search | Questions with several steps | More calls, and a path that is harder to test. See [Workflow or agent](../../decisions/workflow-or-agent.md) | Most questions need one search |

**A starting point:** count how many questions your conversations have. If most have two, join the question with the one before: it needs no model. If they are longer, compare joining all of them and completing it, with your own conversations. In both, save what the user wrote and what was searched, and read them each week. Our example completes: its answers are shorter, because they do not repeat the old ones.

**Signs in production:** the user repeats the question with more words, or the second answers of a conversation have more "not found" than the first ones.

## Ask your agent

```text
Read architectures/basic-rag/conversation.md in github.com/ai-systems-atlas/ai-for-engineers.
In [file with traces], find the questions that depend on the conversation. First, remove the personal data.
For 20 of them, show me: what the user wrote, how you would complete it, and if the search finds the right chunk with each one.
Mark the ones where the completed question asks something else.
```

**Check its work:** read the 20 completed questions yourself. A question that changed can still find a chunk and give an answer with a source.

## Check that you understood

1. The answer model does not read the history. What do you gain, and what do you lose?
2. The user says "and for 80 euros?", and the completed question has 80. Is it safe to accept that number?
3. The second question starts another topic. What do you look at in the trace?

<details>
<summary><b>Answers</b></summary>

1. Each fact needs a chunk from this search, and the prompt stays short. You lose requests about the conversation, such as "say it shorter".
2. As a question, yes: the user wrote it, and what this step must reject is a number that nobody said. In the answer it proves nothing: see [what the checks cannot catch](answering-with-sources.md#check-the-draft).
3. The question as the user wrote it, and the completed one. If the old topic is there, the model mixed them.

</details>

*The conversations and results come from our example. The recommendations are ours: a place to start, not a rule.*

---

**Level 2.** Previous: [Storing and updating the documents](storing-and-updating.md) · Next: [Keyword and hybrid search](hybrid-search.md)
