---
area: ai-engineering
level: intermediate
last_reviewed: 2026-12-22
---

# Structured outputs: valid is not true

![Animated diagram. An invoice says 30 openers at 4.20 and a total of 205, without a currency. A schema makes the model return a valid record, and the record says USD, which the invoice never said. A check in code looks for the value in the text, does not find it, and sends the record to a person.](assets/structured-outputs.svg)

*A real result of the [data extraction example](../architectures/data-extraction/example/README.md), with fewer fields. [View without animation](assets/structured-outputs-static.svg).*

**In short:** a schema makes the model answer with the fields and types that your code expects. It fixes the shape, not the truth: check the values against the source and against each other.

**Use this when** code will read what a model writes.

## What to get right

- **A way to say "it is not there".** If a field cannot be null, the model has to invent something.
- **Closed lists** for the values that you know, such as currencies or categories.
- **Copy, do not calculate.** Ask for what the text says, and do the arithmetic in code.
- **Check the values,** not only the shape.

## When NOT to use a schema

| Situation | Consider first |
|-----------|----------------|
| A person will read the answer | Normal text |
| You need one value from a short list | The same idea, but a small classification is enough |
| The text always has the same layout | [Patterns in code](../architectures/data-extraction/README.md#when-not-to-use-this-architecture) |

## Go deeper

<details>
<summary><b>Three levels of "correct"</b></summary>

| Level | Question | Who can check it |
|-------|----------|------------------|
| **Shape** | Is it JSON, with the right fields and types? | The schema |
| **Evidence** | Does each value appear in the source? | Code |
| **Meaning** | Is it the right value for this field? | Code, if there is a rule. If not, a person |

In the example, one model wrote the order number `4471` in the field of the invoice number. It had the right type, and it **was** in the text. Only a rule about how each supplier numbers its invoices detected it.

</details>

<details>
<summary><b>How a schema is applied</b></summary>

```json
{
  "type": "object",
  "required": ["number", "currency", "total"],
  "properties": {
    "number":   {"anyOf": [{"type": "string"}, {"type": "null"}]},
    "currency": {"enum": ["EUR", "USD", "GBP", null]},
    "total":    {"anyOf": [{"type": "number"}, {"type": "null"}]}
  }
}
```

There are two common ways, and it is important to know which one you have:

- **While it writes:** the system allows only the words that keep the text valid [[1]](#references). The shape is guaranteed, unless the answer is cut by a limit.
- **In the instructions:** you ask for JSON and hope. Validate it, because it can fail.

A strict format can also reduce the quality of tasks that need reasoning [[2]](#references). One option is to let the model reason first, and apply the schema only to the final answer. For copying data, as in the example, a model that answers directly was enough, with the checks in code.

</details>

<details>
<summary><b>What happens if you ask the model to correct itself</b></summary>

We gave the model its record and the reasons of the checks, and asked it to correct it. In five invoices:

| The check found | After asking again |
|-----------------|--------------------|
| A currency that the text does not say | It wrote null, which is right. It also changed a quantity from 10 to **0** |
| A date with two readings | The same date. It changed a quantity from 14 to **0** |
| "A dozen", read as 12 | It deleted the quantities, which were right |
| A missing total | Still missing: it was not in the text. It changed the date, which was right |
| The lines add up to 444, and the invoice says 484 | The same. The mistake is in the invoice |

It repaired one value and damaged four records, because it writes the complete record again. In the last invoice, another model changed the total to 444. The record agreed with itself, and it no longer said what the invoice says.

Asking again can help when the model copied badly. Ask only for the field that failed, or run every check on the new record. If the document may be the problem, send it to a person.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. What does the model write when a value is not in the source?
2. Which fields could have a closed list?
3. For each field, how would you detect a value that is valid and false?
4. Is your schema enforced, or only requested?
5. What happens after a check fails: another attempt, or a person?

</details>

**Keep reading:** [Data extraction](../architectures/data-extraction/README.md) · [Message desk](../architectures/message-desk/README.md) · [Designing tools for a model](../architectures/tool-agent/designing-tools.md) · [The LLM as a system component](the-llm-as-a-system-component.md)

## References

1. Willard and Louf, [Efficient Guided Generation for Large Language Models](https://arxiv.org/abs/2307.09702). How to guide the text so that it follows a pattern or a grammar.
2. Tam et al., [Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models](https://arxiv.org/abs/2408.02442). Reports lower results in reasoning tasks with strict formats.
