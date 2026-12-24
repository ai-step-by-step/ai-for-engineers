# Evaluate an AI system: instructions for agents

Use this file when someone asks you to evaluate a system with a model, to compare two versions, or to find out why people complain about it. If they ask only for an explanation, answer that with their case, and change nothing. The ideas and their reasons are in [README.md](README.md), [a-model-as-a-judge.md](a-model-as-a-judge.md), and [observing-an-ai-system.md](observing-an-ai-system.md): read them first, because this file does not repeat them. For a RAG, read also [Testing](../../architectures/basic-rag/testing.md). For an agent, read [Evaluating an agent](../../architectures/tool-agent/evaluating-an-agent.md). The goal has two parts: a result that the person can trust, and a person who can repeat it without you.

## 1. Know what is asked

Find out which decision depends on the result: to launch, to choose a version, or to find a fault. If no result would change what they do, say so and stop. If people already use the system, look first at the traces and the complaints: they are better cases than the ones that you can invent.

## 2. Agree on the decisions

Find out what you can from the project, then ask about the rest in one message that the person can answer with "OK to all" and their changes. For each question, recommend an option and give the reason. "OK to all" does not cover the right answers or the use of real data: they need their own answer.

| Ask about | Why the person decides |
| --- | --- |
| What "well" means, with two good answers and two bad ones | You would measure your own taste |
| Which errors must never happen | They are counted apart, and one can stop the launch |
| The real cases, and who says what the right result is | That person must know the subject |
| Which data you may read, and if it can go to a model or a service | The traces have what users write |
| Which result is good enough | It is easier to agree before you see it |
| The cases that the person keeps, about 8, and does not show you | You would adapt the system to them without noticing |

## 3. Build in small steps

Complete each step before the next one.

| Step | Do | Done when |
| --- | --- | --- |
| 1. Cases | A file with the input, the user, the right result, and the kind: usual, without an answer, real failure, never. Start with 20, apart from the ones that the person keeps | The person corrected the right results. While you wait, continue with step 2, and call the results provisional |
| 2. Check in code | Values, actions, formats, and forbidden words | It fails with a wrong answer that you wrote, and passes with a right one in other words. If words are not enough to separate them, do not add more words: go to step 4 |
| 3. Run today's version | Each case at least 3 times, if the model varies. Save every answer with the versions | You have read all the answers, also the ones that passed |
| 4. A reviewer, only if code is not enough | One precise question, with the source in front. Compare it with at least 40 answers that a person marked before, and 20 of them bad | The two errors are counted apart, and the person accepts them |
| 5. Compare | Both versions with the same cases. Use [chance.py](example/chance.py) on the ones that changed | The person has seen the text of each change |

If you change the system, change one thing each time, and run all the cases.

## 4. Verify

Show the real results, including the failures. Do not call it ready if a check failed or did not run; say which one and why.

- [ ] **The test can fail:** break the system on purpose, and see that the result goes down.
- [ ] **The range:** next to each percentage, the number of cases and what it can mean.
- [ ] **Never:** the list of errors that must not happen, one by one, and not inside the total.
- [ ] **New cases:** the ones that the person kept, once, at the end. If you repair something after that, they are no longer new.
- [ ] **What it does not cover:** the kinds of real cases that are not in the file.

## 5. Explain and offer more

When you finish, tell the person in three to five lines what the result is, how sure it is, the worst error that you found, and what you recommend. Then offer to go deeper: read five wrong answers together, or show how to add a case. If they only want the result, stop there.

## Limits

- Do not change a right answer of the file so that the system passes. If the test is wrong, show it to the person.
- Do not say that a version is better with a difference that can be luck.
- Do not run cases that do real actions, such as payments or messages. Use a copy of the data.
- Do not send real answers to a model or a service that the person has not approved.
