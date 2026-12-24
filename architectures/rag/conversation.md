---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To decide what the search receives when a question depends on the ones before."
---

# What does “and that one?” mean?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: talking -->

## The search does not know that there is a conversation

A person asks how to restart a service, and then “And at midnight?”. For a person it is clear. The search receives three words, and none of them is the topic. Somebody has to put it back, and it can be code or a model.

## What we measured

Fourteen conversations about our handbooks: ten where the second question needs the first one, and four where the person starts another topic. Then the same ones, with a question about another topic in the middle. We count when the right section is in the first three:

| The search receives | Needs the first: of 10 | Another topic: of 4 | Longer, needs the first: of 10 | Longer, another topic: of 4 |
|---------------------|-----------------------:|--------------------:|-------------------------------:|----------------------------:|
| The last question alone | 6 | 4 | 6 | 4 |
| Joined with the one before | **10** | 4 | 3 | 4 |
| Joined with all of them | **10** | 4 | **10** | 4 |
| Completed by a small model | 10 | 2 | 6 | 3 |

- **Joining the questions won, and it needs no model.** The old topic also arrives, and with three pieces there is room for both.
- **Joining only the last one fails when the talk moves.** If the topic is two questions back, it brings the wrong one.
- **The small model wrote other questions.** From “And at midnight?” it made “How do I check my balance?”. Nothing failed, and it searched for that.

In our other example, an invented store with a model of 4 billion parameters, completing was better: 22 of 24 in the longer conversations, and 20 when code joined all the questions. The answers were also shorter, because they did not repeat the old one. The model, the documents, and the questions were different, so we cannot say which one made the difference. **Measure it with your conversations.**

**Try it:** in [conversation.ipynb](example/conversation.ipynb), write a conversation and look at what each way searches.

<!-- code: talk-code.json -->

Four ways, and the place of the right section with each one.

- **“By us” is the limit:** the question as a careful person would write it. It is always first here.
- **The model received two solved examples** about another topic, and it wrote one line.
- **Change it:** put two questions in the middle, and not one. When does joining all of them stop working?

<!-- end of code -->

## If a model completes the question

What it writes decides what is searched, so treat it as a draft:

- **Ask for little.** “Keep what the last question asks. Add only what is missing. If it is clear alone, copy it. Do not answer it.”
- **Do not call it if you do not need it:** the first question of a conversation, and an exact code, which a model can change.
- **Check it in code.** One line, a maximum size, and no number that the conversation does not have. If it fails, use the joined questions.
- **Show it:** “I understood: …”. The person sees the mistake before you do.

## What to keep of the conversation

| Decision | A starting point |
|----------|------------------|
| **Does the answer model read the history?** | No. It reads the complete question and the documents, so each fact comes from this search |
| **How many questions do you join?** | The last three or four, and measure it. In a long talk, old topics take the places |
| **Who has the history?** | The server, for each person. Never accept it from the browser |
| **When do you delete it?** | On a date, and also when the permissions of the person change |

“Thanks” and “say it shorter” are not questions for the documents. Decide what your interface does with them.

## Which way

| You choose | When | Change it when |
|------------|------|----------------|
| **Each question alone** | A search box, or a form | Your traces have questions such as “and that one?” |
| **Join the last ones, with code** | Most first versions of a chat | The old topics hide the new one |
| **A model completes it** | Long conversations, and a model that passes your test | Most questions need several searches |
| **An agent that decides what to search** | Questions with several steps | Most need one search. See [Workflow or agent](../tool-agent/workflow-or-agent.md) |

## Check that you understood

Decide, and say why, before you open the answers.

1. The first answers are good, and the second ones are “not found”. What do you look at?
2. Your agent sends all the history to the model that answers, and the search receives only the last question. What fails?
3. A person changes the topic, and the answer speaks about the old one. Which way do you have?

<details>
<summary><b>Answers</b></summary>

1. What was searched in the second ones. It is saved, or you cannot know it.
2. The search. The model understands the question, and the text that it needs does not arrive.
3. Probably one that joins, with too few pieces for two topics. Give more pieces, join fewer questions, or complete the question with a model that passes your test.

</details>

## Your mission: direct your agent

| Instead of | A person who directs says |
|------------|---------------------------|
| “Add memory” | “The search must receive the topic. Start with joining the last three questions, in code” |
| “Rewrite the questions with a model” | “Compare it with joining them, in ten conversations. Show me each question that it wrote” |
| “It lost the topic” | “Print what was searched, and the first three sections” |

**You finish when** you can say what the search receives in the second question, how you proved it, and what happens when somebody changes the topic.

*Measured with our [example](example/talk.py), with the search by meaning of the handbooks and `Qwen2.5-1.5B-Instruct`. We wrote the conversations, and they are few. In the longer ones the question in the middle is always the same. No model wrote an answer here. The recommendations without a source are ours.*
