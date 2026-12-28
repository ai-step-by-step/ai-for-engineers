---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To decide what the search receives when a question depends on the ones before."
---

# What does “and that one?” mean?

A person asks how to restart a service, and then writes “And at midnight?”. You know what they want. The search receives three words, and none of them is the service.

<!-- moves -->

Somebody has to put the topic back before the search: some lines of code, or a model. Open a conversation and read what each way puts in the search box.

<!-- web: talking -->

## Joining all the questions won here

Ten conversations need the first question, and four start another topic. In the longer ones, there is a question about something else in the middle. We count when the right section is in the first three:

| The search receives | Needs the first: of 10 | Another topic: of 4 | Longer, needs the first: of 10 | Longer, another topic: of 4 |
|---------------------|-----------------------:|--------------------:|-------------------------------:|----------------------------:|
| The last question alone | 6 | 4 | 6 | 4 |
| Joined with the one before | **10** | 4 | 3 | 4 |
| Joined with all of them | **10** | 4 | **10** | 4 |
| Completed by a small model | 10 | 2 | 6 | 3 |

**Joining all the questions was the best one here, and it needs no model.** It has a price: in the longer conversations that change topic, the right section was number three in the four cases, at the limit of what the model reads. One more topic in the middle can push it out. Joining only the one before fails when the topic is two questions back.

**The small model wrote other questions.** From “And at midnight?” it made “How do I check my balance?”. Nothing failed, and the search looked for that. The table counts it as good, because the section arrived by luck. When we read the ten questions that it completed, at most two still asked what the person wanted. So count that too, and not only the place.

In another example, an invented store with a model of 4 billion parameters, the order was the opposite, by little: completing the question brought the right text in the first three in 22 of 24 longer conversations, and joining all of them in 20. The model, the documents, and the questions were different, so we cannot say which one made the difference. So measure it with your conversations.

<!-- code: talk-code.json -->

Four ways, and the place of the right section with each one.

- **“By us” is the limit:** the question as a careful person would write it. It is always first here.
- **The model received two solved examples** about another topic, and it wrote one line.
- **Change it:** put two questions in the middle, and not one. When does joining all of them stop working?

<!-- end of code -->

To write a conversation of your own, open [conversation.ipynb](example/conversation.ipynb).

## If a model writes the question, treat it as a draft

What it writes decides what is searched. So:

1. **Ask for little.** “Keep what the last question asks. Add only what is missing. If it is clear alone, copy it. Do not answer it.”
2. **Do not call it without need:** in the first question of a conversation, or with an exact code, which a model can change.
3. **Check it in code.** One line, a maximum size, and no number that the conversation does not have. If it fails, use the joined questions.
4. **Show it:** “I understood: …”. The person sees the mistake before you do.

<details>
<summary><b>What to keep of the conversation, and for how long</b></summary>

| Decision | A starting point |
|----------|------------------|
| **Does the answer model read the history?** | No. It reads the complete question and the documents, so each fact comes from this search |
| **How many questions do you join?** | The last three or four, and measure it. In a long talk, old topics take the places |
| **Who has the history?** | The server, for each person. Never accept it from the browser |
| **When do you delete it?** | On a date, and also when the permissions of the person change |

“Thanks” and “say it shorter” are not questions for the documents. Decide what your interface does with them.

</details>

<details>
<summary><b>The four ways: when to start with each one, and when to change</b></summary>

| You choose | When | Change it when |
|------------|------|----------------|
| **Each question alone** | A search box, or a form | The conversations that you saved have questions such as “and that one?” |
| **Join the last ones, with code** | Most first versions of a chat | The old topics hide the new one |
| **A model completes it** | Long conversations, and a model that passes your test | Most questions need several searches |
| **An agent that decides what to search** | Questions with several steps | Most need one search. See [Workflow or agent](../tool-agent/workflow-or-agent.md) |

</details>

## Decide for a travel agency

People chat for a long time with the assistant of a travel agency. These are the last messages of one of them:

> Which documents do I need for Japan? · And with a baby? · What is the weather there in May? · Better Portugal. · And with a baby?

The assistant joins the last three questions. What will the search receive for the last message, and what would you do?

<details>
<summary><b>What we would answer</b></summary>

It receives “What is the weather there in May? Better Portugal. And with a baby?”. Portugal is there, and “documents” is not: that word is four messages back. The search can bring the page about strollers in Portugal.

Joining more is not a clean repair. With all the messages, Japan enters too, and the pages about both countries compete.

Here a model that completes the question can earn its place: “Which documents do I need for Portugal with a baby?”. Show that sentence to the person before the answer. And if the agency has a page for each country, keep the country as a fact in code, and [filter](search.md) with it.

But the person can also want the weather in Portugal with a baby. When two meanings are possible, a short question is better than a guess: “Documents, or the weather?”.

If you said “first collect 20 of these conversations and compare”, you are right too. This one is invented, and it does not say how many look like it.

</details>

*Measured with our [example](example/talk.py), with the search by meaning of the handbooks and `Qwen2.5-1.5B-Instruct`. We wrote the conversations, and they are few. In the longer ones the question in the middle is always the same. No model wrote an answer here. The recommendations without a source are ours.*
