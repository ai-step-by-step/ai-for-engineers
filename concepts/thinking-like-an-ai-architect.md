---
area: getting-started
level: fundamental
last_reviewed: 2026-12-21
---

# Thinking like an AI architect

![Animated diagram. A demo with a question, a model, and an answer has seven open questions around it. Each one is answered in turn: problem, need for AI, evidence, errors, data, budget, and operation. The model stays the same and the system becomes measurable and operable.](assets/seven-questions.svg)

*[View without animation](assets/seven-questions-static.svg).*

**In short:** a demo shows that it can work once. Seven questions help you build something people can depend on.

**Use this when** you start an AI system, review a design, or turn a prototype into a product.

## The seven questions

1. **What problem am I solving, and for whom?**
2. **Do I need AI for this?** A rule, a query, or a search may be enough [[1]](#references).
3. **How will I know it works?**
4. **What happens when it is wrong?**
5. **What data does it touch, and who can see it?**
6. **How much can each use cost, and how long can it take?**
7. **How will I operate and improve it?**

A question without an answer points to a part of the design that is still missing.

**Then start simple:** build the simplest version that could work, measure it, and add complexity when the measurements ask for it.

**You can skip most of this** for a throwaway experiment that nobody depends on and that touches no sensitive data.

## Go deeper

<details>
<summary><b>What each question makes you define</b></summary>

| # | What to define |
|---|----------------|
| 1 | A measurable outcome, not a technology |
| 2 | Which parts need language or judgment, and which need exact logic |
| 3 | Quality criteria and a set of test cases |
| 4 | Impact of errors, human oversight, a fallback |
| 5 | Security, privacy, and permissions |
| 6 | A cost and latency budget |
| 7 | Monitoring, versioning, and an improvement loop |

</details>

<details>
<summary><b>Why AI makes this harder</b></summary>

| Property | Why it matters |
|----------|----------------|
| **Variable output** | The same input can produce different answers, so one successful test proves little |
| **Confident errors** | A wrong answer can look like a correct one |
| **Cost and time per call** | Both grow with usage and with the size of the input |
| **Text as an attack path** | Content the model reads can carry malicious instructions |
| **Changing dependencies** | Models and providers change, and behavior can change with them |

[The LLM as a system component](the-llm-as-a-system-component.md) explains the first, second, and fourth in more detail. Systems that learn from data also carry maintenance costs that ordinary code does not show [[2]](#references).

</details>

<details>
<summary><b>Example: a customer support assistant</b></summary>

One approach is to connect a model to the documentation and ship it. The seven questions lead to a different design:

| Question | Answer |
|----------|--------|
| 1. Problem | Reduce the time it takes to resolve frequent questions |
| 2. Need for AI | Yes for questions in natural language; no for checking an order's status, which is an API call |
| 3. Evidence that it works | 100 real questions with expected answers, measured before launch |
| 4. When it is wrong | Without enough evidence, it hands the case to a person |
| 5. Data | Public information, plus the authenticated customer's own data |
| 6. Budget | A limit per conversation, and cost measured per resolved case |
| 7. Operation | A trace of each answer, and a weekly review of failures |

The model can be the same in both. The second design can be measured, operated, and corrected.

</details>

<details>
<summary><b>Trade-offs to expect</b></summary>

Most designs give up something to gain something else. These tensions are common:

| Tension | Example |
|---------|---------|
| Quality ↔ Cost | A more capable model can answer better, but usually costs more |
| Quality ↔ Latency | Longer reasoning can improve the result, but the user waits |
| Autonomy ↔ Control | More autonomy adds flexibility and reduces predictability |
| Speed ↔ Security | Broader permissions speed up the work and widen the risk |
| Convenience ↔ Independence | One provider is faster to adopt, but creates coupling |

Write down the important choices and their reasons in an [architecture decision record](../templates/adr.md) (ADR) [[3]](#references), so others can understand them or revisit them later.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. Which of the seven questions has no written answer yet?
2. Which component could you remove without failing the quality criteria?
3. What would users see if the model were wrong, slow, or unavailable?
4. Which decision would be the hardest to reverse, and where are its reasons written down?

</details>

**Keep reading:** [The LLM as a system component](the-llm-as-a-system-component.md) · [Workflow or agent](../architectures/tool-agent/workflow-or-agent.md) · [Basic RAG](../architectures/basic-rag/README.md)

## References

1. Google, [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml). Rule #1 is about launching without machine learning.
2. Sculley et al., [Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html).
3. Nygard, [Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions).
