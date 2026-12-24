---
area: ai-fundamentals
level: fundamental
last_reviewed: 2026-12-23
learn: "To notice when a good number is false: memory, a column that knows the future, a rare case, or a world that changed."
---

# Did it learn, or does it remember?

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/apart-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/apart-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/apart-dark.svg">
  <img src="assets/apart-light.svg" width="100%" alt="The examples are divided into three groups. The model learns with the first one, you decide with the second, and you look at the third only once. A network that got 99% in the first group got 76% in new parcels.">
</picture>

**Before you start:** read [What a neural network adds](neural-networks.md).

**In short:** a model with enough weights can remember its examples, and then it is right in all of them and fails with new ones. So the only number that matters comes from examples that it never saw. And that number can also be false: if a column has the answer inside, if the important case is rare, or if the world changed. These four errors are the same with an LLM, a prompt, or an agent.

## Memory looks like success

We trained a network of 64 neurons, more than this rule needs, with only 100 parcels:

| Round | Right in the 100 that it learned from | Right in 4,000 new ones |
|------:|-------:|-------:|
| 50 | 85% | 82% |
| **100** | **87%** | **84%** |
| 500 | 95% | 79% |
| 3,000 | **99%** | **76%** |

We chose the best round with those 4,000 parcels, so they are our group **to decide**. To know what to promise, we would need others: see the three groups below.

The left column improves until the end. The right one goes up, and then down. After round 100, what is left to learn are the surprises: the parcel that was late because of the rain. The network learns that a parcel of 3.2 km and 7.1 kg is late, and that is not a rule. This is called **overfitting**.

<!-- web: memory -->

What reduces it, in the order that we would try:

1. **More examples.** With 1,000 parcels and the same 64 neurons, it got 90% and 89%: too many surprises to remember.
2. **A smaller model.** With the same 100 parcels and 8 neurons, five trainings got from 79% to 86% in the new ones. With 64 neurons, from 74% to 79%.
3. **To stop sooner,** at the best round for the examples that you set apart to decide.

## Three groups, and one that you see only once

| Group | You use it to | If you use it for something else |
|-------|---------------|----------------------------------|
| **To learn** | Move the weights | |
| **To decide** | Choose the size, the round, the threshold, or the prompt | Each decision adapts a bit to this group, so its number becomes optimistic |
| **For the end** | Know what to promise. Once | It becomes another group to decide, and you need a new one |

Divide them in the way that you will use the model. If it will predict the future, learn with January to May and test with June. If the same customer has ten orders, put the ten in the same group. If not, the model recognizes the customer, and you believe that it knows the rule.

**It is the same with a prompt.** If you change your prompt until your 25 questions pass, they are your group to decide. That is why [the guide of RAG](../../architectures/basic-rag/testing.md) keeps some questions apart until the end.

## A column that knows the future

We added a third column to the parcels: how many times the customer called about that parcel. The network went from 88% to **100%** in the test. In real use, it would be right in **49%**, the same as to say always "on time".

Customers call *after* a parcel is late. In the table, the number is there. On the day of the prediction, it is still 0. This is called **leakage**, and the test does not detect it, because the test has the same column.

**How to find it:** for each column, ask "at what moment is this written?". And distrust a result that is too good. Here 8% was luck, so nothing honest could pass about 92%.

In a system with an LLM, it looks like this: the test questions were written with the document open, the example of the prompt is one of the test cases, or the public test was in the text that the model learned from.

## One of each ten: the total hides it

Now only 10% of the parcels are late. A program that says always "on time" is right in **90%**, and it finds none. So count the two mistakes apart. Our network gives a probability, and you choose the **threshold** from which it warns:

| Warns from | Warnings | Late ones that it finds, of 400 | False warnings | Right in total |
|-----------:|---------:|-----------------------------:|---------------:|---------------:|
| 5% | 1,029 | 392 | 637 | 83.9% |
| 10% | 751 | 389 | 362 | 90.7% |
| **30%** | **426** | **357** | **69** | **97.2%** |
| 50% | 359 | 300 | 59 | 96.0% |
| 90% | 76 | 65 | 11 | 91.3% |

- **Recall** is how many of the late ones it finds: with 30%, 357 of 400, that is 89%.
- **Precision** is how many of its warnings are true: 357 of 426, that is 84%.
- **There is no right threshold in the table.** If a warning is a message that says "sorry, it can be late", a false one costs little: choose a low one. If it is a taxi for the parcel, choose a high one. Who knows the price of each mistake is not the model.

50% is the usual value in the libraries, and here it is not the best even for the total.

## The world changes, and the model does not

The store buys faster bikes: now a light parcel is late only from 7 km. The model does not know, and it goes from 88% to **82%** without any error in the code. Trained again with 400 parcels of now, it goes back to 88%.

For this reason a model needs something that a function does not: a measurement that continues after the launch, with real results, and somebody who looks at it. See [Observing an AI system](../evaluation/observing-an-ai-system.md).

## Practice: do you believe it?

<!-- web: suspicious -->

**Try it:** in sections 5 and 6 of [level-1-learn.ipynb](example/level-1-learn.ipynb), make the network remember, give it a column that knows the future, and choose a threshold.

## Architecture decision: what do you promise?

| You can promise | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **A total percentage** | The cases are balanced, and all the mistakes cost the same | It hides the rare case | Somebody asks "and how many of the late ones?" |
| **Recall with a maximum of false warnings** | One mistake is worse than the other. It is the usual case | You must agree on the two numbers with the people who receive the warnings | They stop reading the warnings: there are too many false ones |
| **Better than the rule of today**, with the same new cases | A rule or a person already does it | You have to measure the present too, and it can be uncomfortable | The process that you compare with disappears |

**A starting point:** the third one, with the two mistakes counted apart. "It finds 357 of 400 late parcels, with 69 false warnings; the rule of today finds 210" can be discussed in a meeting. "97.2%" cannot.

## Ask your agent

```text
Read concepts/learning/did-it-learn.md in github.com/ai-systems-atlas/ai-for-engineers.
Review this model, or this evaluation of a prompt: [files]. Do not improve anything yet. Tell me:
which examples it learned from, which ones were used to decide, and which ones nobody has looked at;
for each input, at what moment it is written, and if it exists when we need the answer;
what the most frequent answer would get; and the two mistakes, counted apart.
```

**Check its work:** choose the best column yourself, and ask the person who fills it when they do it. Look for the same customer, or the same text, in two groups. If it says that there is no problem, ask for the search that it ran.

## Check that you understood

1. 100% in the test, at the first try. Do you celebrate?
2. You tried 40 prompts, and the best one has 23 of 25. What will it have with new questions?
3. The doctor says that a test for a rare illness is right in 99%. What do you ask?

<details>
<summary><b>Answers</b></summary>

1. Not yet. Look for a column that knows the future, and for examples that are in both groups.
2. Probably less. The best of 40 also had luck with those 25. Measure it with questions that you did not use.
3. How many of the ill people it finds, and how many of its warnings are true. If 1 of 100 is ill, to say always "healthy" is also right in 99%.

</details>

*The numbers come from our run of [learn.py](example/learn.py), with [measure.py](../../site/simulators/learning/measure.py). The parcels are invented, and "the rule of today finds 210" is only an example of a sentence. The recommendations are ours.*

---

**Level 1.** Previous: [What a neural network adds](neural-networks.md)
