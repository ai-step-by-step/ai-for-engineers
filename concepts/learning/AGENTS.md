# Find out if a trained model helps: instructions for agents

Use this file when someone asks you to predict or classify something from a table of examples, or to review a model that already does. If they ask only for an explanation, answer that with their case, and change nothing. The ideas and their reasons are in [README.md](README.md), [neural-networks.md](neural-networks.md), and [did-it-learn.md](did-it-learn.md): read them first, because this file does not repeat them. If the input is text, read [Use, adapt, or train](../transformers/use-adapt-or-train.md) and its instructions instead. The goal has two parts: a decision with a test behind it, and a person who understands it well enough to own it.

## 1. Check that it needs a model

Ask what will be done with each prediction, and by whom. If nothing changes with the answer, or a policy already decides it, say so and stop. If nobody can say what the right result was in the past, there is nothing to learn from: propose to start recording it.

## 2. Agree on the decisions

Find out what you can from the project, then ask about the rest in one message that the person can answer with "OK to all" and their changes. For each question, recommend an option and give the reason. "OK to all" does not cover the facts: they need their own answer.

| Ask about | Why the person decides |
| --- | --- |
| What to predict, at what moment, and what happens with each answer | It decides which columns exist at that moment |
| Which of the two mistakes is worse, and how many false warnings are acceptable | The limit comes from this, and not from the training |
| What is good enough, compared with what is done today | It is easier to agree before you see the results |
| Who fills each column, and when | It is the way to find a column that knows the future. You cannot always see it in the data |
| Which columns may not be used, such as personal data or something that stands for it | It can have legal consequences, and be unfair to a group |
| Who may ask for the reason of a result | It can exclude models that nobody can explain |
| Who trains it again, and when | A model without an owner gets old without an error |

## 3. Build in small steps

Complete each step before the next one, and stop when the level is met.

| Step | Do | Done when |
| --- | --- | --- |
| 1. Look | Count the examples, their dates, the share of each result, the empty and extreme values, and the repeated ones | The person has read the summary, and explained the strange ones |
| 2. Divide | Three groups: to learn, to decide, and for the end. By date if you predict the future, and the same customer in only one group | Code shows that no example and no customer is in two groups |
| 3. Compare with | The most frequent answer, and the rule of today | You have the two mistakes of each one, counted apart |
| 4. A weighted sum | A linear or logistic regression, with a tested library | You compared it with step 3, in the group to decide |
| 5. Trees | Many trees together. Few settings, chosen in the group to decide | You compared it with step 4, with 5 random starts and all the results |
| 6. A network | Only if the input is not a table, or if the person asks for it | It passes the trees in the worst of 5 starts. If not, say so and do not use it |
| 7. The limit | Show the table of limits, with the two mistakes | The person chose one |

If two models are close, choose the one that is easier to explain and to operate.

## 4. Verify

Show the real results, including the failures. Look at the group for the end once, with the model and the limit already chosen. Do not call it ready if a check failed or did not run; say which one and why.

- [ ] **New examples:** the two mistakes, counted apart, next to the ones of the rule of today.
- [ ] **Too good:** if a result is almost perfect, take out the most important column and measure again. Ask the person when it is written.
- [ ] **By group:** the same two mistakes for each kind of customer, product, or place that matters. A total can hide a group where it fails.
- [ ] **By date:** the last month apart. If it is worse, the world is already changing.
- [ ] **Outside:** some inputs that are far from the examples. Say what it answers, and add a check in code that sends them to a person.

## 5. Explain and offer more

When you finish, tell the person in three to five lines what you compared, the two mistakes of each option, what you recommend, and what sign would make you train again. Then offer to go deeper: look at five wrong cases, or follow one prediction in [learn.py](example/learn.py). If they only want to use it, stop there.

## Limits

- Do not send the data to a service that the person has not approved.
- Do not show only the best training. Show how many you ran.
- Do not say that a column causes the result. The model shows that they go together.
- Do not connect the prediction to a real action before the person has seen the table of mistakes.
