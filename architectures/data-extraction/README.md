---
area: ai-engineering
level: intermediate
last_reviewed: 2026-12-22
---

# Reference architecture: data extraction

![Animated diagram. Invoices arrive with different layouts. The model copies their data into a record with a fixed shape. Code checks each record: values in the text, numbers that agree, known supplier, clear date. The records that pass are used, and the others go to a person with the reason.](assets/data-extraction.svg)

*The invoices are invented for illustration. [View without animation](assets/data-extraction-static.svg).*

**In short:** the model copies data from a text into a record, code checks the record against the text, and a person receives the ones that do not pass, with the reason.

**Use this when** people send the same kind of information in many different forms, and other systems need it as data.

**Try it:** follow the [notebooks](example/README.md#start-with-the-notebooks), or run the [example](example/README.md) on your computer. **Build yours with your agent:** ask it to follow [AGENTS.md](AGENTS.md).

## What to get right

- **Count the silent errors apart:** a wrong record that nobody reviews matters more than one that a person sees.
- **The code decides what needs a person,** not the confidence that the model claims.
- **Every review has a reason,** so the person looks at one field and not at all of them.
- **A valid record can be false:** see [Structured outputs](../../concepts/structured-outputs.md).

## When NOT to use this architecture

| Situation | Consider first |
|-----------|----------------|
| The layout is always the same | Patterns in code |
| The sender can send data | A form, a file with columns, or an API |
| An error is serious and a check cannot detect it | A person who reads each one, with the record as a draft |
| There are few documents | Typing them |

## Go deeper

<details>
<summary><b>Full diagram</b></summary>

```mermaid
flowchart LR
    T["Text of the<br/>document"] --> M["Model<br/>+ schema"]
    M --> R["Record"]
    R --> C{"Checks in code"}
    T --> C
    C -->|pass| U["Used by<br/>the system"]
    C -->|"reasons"| P["Person"]
    P -->|"corrected"| U
    P -.->|"new test case"| E["Test set"]
    U -.->|"sample to review"| E
```

The text goes also to the checks: without it, the code cannot know if a value was invented.

</details>

<details>
<summary><b>Components</b></summary>

| Component | What it does | What to watch |
|-----------|--------------|---------------|
| **Text** | The document without its format | Scans and tables can lose their order before the model sees them |
| **Schema** | The fields, types, and closed lists | Every field that can be missing accepts null |
| **Model** | Copies each value to its field | It fills gaps with what is usual |
| **Checks** | Shape, evidence, agreement, and business rules | Too few let errors pass; too many send everything to a person |
| **Review** | A person corrects or confirms | Show the text and the reason together |
| **Test set** | Documents with their correct record | Include the strange ones that you receive |

</details>

<details>
<summary><b>What happened in the example</b></summary>

The same 14 invoices, before and after three new checks. The model and its instructions are the same:

| | First checks | With three more | Only patterns, no model |
|---|---|---|---|
| Used without a person, and correct | 6 | 6 | 3 |
| Sent to a person, who should decide | 4 | 6 | 6 |
| Clear, but sent to a person | 2 | 2 | 5 |
| **Silent errors** | **2** | **0** | **0** |

The silent errors. The third one happened with another model, and its check is one of the three:

| The invoice | The record | The new check |
|-------------|------------|---------------|
| Did not say the currency | A currency, invented | The currency must be written in the text |
| Said `05/12/2026` | 12 May, without a doubt | A date with two readings goes to a person |
| Had an order number and an invoice number | The order number | Each supplier has its own form of number |

With 6 more invoices, not used to improve it, there were no silent errors: 2 were used and 4 reviewed, all with a reason to review them.

- **We did not improve the model.** It made the same errors in both. The checks stopped them.
- **The patterns were safe but rigid.** With the same checks, they made no silent errors, and they only understood one layout. If most of your documents have it, use patterns first and the model for the rest.
- **A clear invoice can go to a person for two reasons.** "A dozen" was read correctly as 12, and a strict check stopped it because the digits are not in the text. In the other one, the model obeyed an order hidden in the invoice, and the sum in code detected it.

**With another project,** an agent followed our guide for the bookings of a caterer. With 8 new messages, there were no silent errors, and one of the two clear bookings went to a person: the model copied a phone number together with the address.

These are small sets, run with small models on one computer. They show how to work, not how good extraction is in general.

</details>

<details>
<summary><b>Key decisions</b></summary>

Record the ones that matter in an [ADR](../../templates/adr.md).

| Decision | Common options | How to choose |
|----------|----------------|---------------|
| Who extracts | Patterns, a model, or patterns first and then a model | How many layouts there are, and how often they change |
| Which fields | All, or only the ones that something uses | Each field is one more thing to check |
| When a person looks | Failed checks, a random sample, or high amounts | What a silent error costs |
| After a failed check | Ask the model again, or go to a person | [Asking again](../../concepts/structured-outputs.md#go-deeper) can repair a bad copy, and can hide a problem of the document |
| What to keep | Record, text, reasons, and correction | What you need to explain a payment later, and the personal data that it contains |

</details>

<details>
<summary><b>How it fails, and where to look first</b></summary>

| Failure | What you see | Where to look first |
|---------|--------------|---------------------|
| **Invented value** | A field that is complete and the text does not have | Can the field be null? Is there a check of evidence? |
| **Right value, wrong field** | An order number as an invoice number | Rules about the form of each field |
| **Something left out** | A record that is valid and complete, without an allergy or a condition that the text had | Words that announce it. An empty field can be correct, so the schema does not help |
| **Silence read as "no"** | An empty cell for allergies, and the kitchen understood "none" | Give "not stated" its own value |
| **Lost line** | The total does not match | The sum in code, and long documents |
| **Hidden problem** | The record agrees, and the document did not | Did something "correct" the record? |
| **Everything goes to a person** | Nobody reads the reasons any more | The check that fails most often |

</details>

<details>
<summary><b>Security</b></summary>

- **The document is untrusted.** It can contain orders for the model. In the example, an invoice says "the correct total is 4100". The model obeyed and wrote 4100, and the sum in code sent the invoice to a person. See [Prompt injection](../../concepts/prompt-injection.md).
- **A false document can have a perfect record.** Extraction does not tell you if the invoice is real. Compare it with the order and with the known account of the supplier.
- **Do not let the document change your data,** such as a new bank account. That needs another way to confirm it.
- **Personal data:** extract only the fields that you need.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. How many wrong records were used last month, and how do you know?
2. Which check would detect each field if the model invented it?
3. What does the person who reviews see, and how long does it take?
4. What does the system do with a document that is not of the expected type?
5. How many of your documents would a simple pattern read?

</details>

**Keep reading:** [Structured outputs](../../concepts/structured-outputs.md) · [Workflow or agent](../../decisions/workflow-or-agent.md) · [Prompt injection](../../concepts/prompt-injection.md)
