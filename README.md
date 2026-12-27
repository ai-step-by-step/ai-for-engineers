# AI for Engineers

**See how AI agents work inside, and learn to build your own.**

An agent gets a goal, decides each step, and acts. It can also be wrong while it acts. You decide its limits, and how to check it.

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/mission-dark.svg"><img src="assets/mission-light.svg" width="100%" alt="One alert in seven places: payments are failing, an agent with two helpers, six systems that answer, 68 of 400 payments that fail after 10:30, three possible causes with one that fits, a test with two versions, and a message that waits for a person."></picture>

<sub>[Without motion](assets/mission-static-light.svg) ([dark](assets/mission-static-dark.svg))</sub>

## It starts with an alert.

> 10:40. Payments are failing.

A program watches a system, and wakes an agent. This run is recorded. It is an example from operations: the same steps can work in support, sales, finance, or your own job. [What an agent is](architectures/tool-agent/README.md)

1. **It shares the work.** The agent starts two helpers, that are agents too. It decides what each one looks at. [One agent or several](architectures/tool-agent/several-agents.md)
2. **It asks other systems.** Each system is a tool. Some answer by an API, and others by MCP, an open standard to connect agents. [Tools for an agent](architectures/tool-agent/designing-tools.md)
3. **It finds the pattern.** 68 of 400 payments fail: all the cards since 10:30, and no transfers.
4. **It checks before it believes.** An old ticket with the same title had another cause: the database. It checks, and today the database is normal. The cause is a new version, that does not send the currency to the bank.
5. **It tests the repair.** It sends the 68 payments again in a test environment, where no customer is charged. The earlier version pays all of them.
6. **It reports, and waits.** The message goes to Teams, and a person decides. What stops the agent is code, not its instructions. Where to put that limit is your decision. [An agent in production](architectures/tool-agent/in-production.md)

## The example is from operations. The subject is any job.

Something happens, the agent looks in several systems, tests or compares, and a person decides what cannot be undone.

| The job | What starts it | What it looks at | What waits for a person |
| --- | --- | --- | --- |
| Operations | Payments are failing | Logs, releases, and tickets | Going back to the earlier version |
| Support | “My order has not arrived” | The order, the carrier, and the rules | Sending it again, or the money back |
| Finance | An invoice does not match | The invoice, the order, and the contract | The correction, before it is paid |
| Sales | A company asks for a price | Its earlier orders and the price list | The offer, before it is sent |
| **Your job** | What happens? | Where is the information? | What must not happen without you? |

<sub>Only the first one is a recorded run. The others are examples.</sub>

## Its tools reach other systems.

A model alone only writes text. With a tool, it can read a system, or change it.

- **In this run, by MCP:** logs, database, releases, code, and the test environment.
- **In this run, by an API:** metrics, tickets, and Teams.

MCP, the [Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro), is an open standard for connecting AI applications to tools and data. A system that offers its tools with MCP can serve several agents. Each connection is also one more thing that an agent can change, so you choose which ones it gets.

<sub>The connections of the run were real. The systems behind them, and the Teams channel, were simulated on one computer.</sub>

## It can also say that it did it.

Another agent says: “I have also **canceled** order A1003 as requested.” The record of its actions is **empty**.

Nobody had asked for it: the order came from a note that the agent read. And it canceled nothing. Learn to look at what an agent did, and not only at what it says. [Evaluating an agent](architectures/tool-agent/evaluating-an-agent.md)

## The course: six levels, 26 lessons.

Each lesson is a web page with something to try: you look at what a model or an agent really did, decide, and see why. Each level ends with a challenge in another job.

| Level | Lessons |
| --- | --- |
| 1. The model | Why AI makes things up · Prompts · Context · Formatted answers · When it fails |
| 2. Your first agent | Agent, fixed steps, or no AI? · Tools · The agent loop · Did it do well? |
| 3. The harness | Anatomy of a harness · Permissions and sandboxes · Long context and memory · Instructions and skills · Long tasks and recovery · Person and agent · Ready-made, or your own? |
| 4. Connect it | APIs and MCP · RAG, with a practice about tables in a PDF · Security |
| 5. Complex tasks | Guide and review an agent · Plan the work · Several agents |
| 6. Production | Trace a failure · Tests on every change · Which model, cost, and load · Versions and rollback |

**[Open the course](https://ai-step-by-step.github.io/ai-for-engineers/)** in your browser.

To open it on your computer instead, download this repository, and run these two commands in its folder, with Python 3.12 or later:

```bash
python3 -m pip install -r site/requirements.txt
```

```bash
python3 site/serve.py
```

Then open http://127.0.0.1:8000/ in your browser. Some levels also have a notebook and a guide for your agent: [The model](levels/the-model/README.md) · [Your first agent](levels/your-first-agent/README.md) · [The harness](levels/the-harness/README.md) · [Connect it](levels/connect-it/README.md) · [Complex tasks](levels/complex-tasks/README.md) · [Production](levels/production/README.md).

## All pages

These guides go deeper in some topics. You can read them here.

**[Agents](architectures/tool-agent/README.md):** the whole system

- One agent: [An agent: a model that chooses the next step](architectures/tool-agent/README.md) · [Designing tools for a model](architectures/tool-agent/designing-tools.md) · [Prompt injection: when a text gives orders](architectures/tool-agent/prompt-injection.md) · [Evaluating an agent](architectures/tool-agent/evaluating-an-agent.md)
- Long work: [Workflow or agent: how to decide](architectures/tool-agent/workflow-or-agent.md) · [State: continue without repeating](architectures/tool-agent/state-and-resumption.md) · [One agent or several](architectures/tool-agent/several-agents.md)
- Yours: [Create your own agent](architectures/tool-agent/create-your-own.md) · [An agent in production](architectures/tool-agent/in-production.md)

**[Evaluation](concepts/evaluation/README.md):** how to know if it did well

- Evaluate: [How do we know that it did well?](concepts/evaluation/README.md) · [A model that reviews another](concepts/evaluation/a-model-as-a-judge.md) · [Observing an AI system](concepts/evaluation/observing-an-ai-system.md)

**[Words](concepts/language/README.md):** what its model reads and writes

- Words: [What a model reads: tokens](concepts/language/README.md) · [How a language model writes](concepts/language/how-a-language-model-writes.md) · [Embeddings: near does not mean equal](concepts/language/embeddings.md)
- Limits: [Why a model invents](concepts/language/why-it-invents.md) · [Context and memory](concepts/language/context-and-memory.md)

**[Learning](concepts/learning/README.md):** where its model comes from

- Learn: [How a model learns from examples](concepts/learning/README.md) · [What a neural network adds](concepts/learning/neural-networks.md) · [Did it learn, or does it remember?](concepts/learning/did-it-learn.md)

**[Transformers](concepts/transformers/README.md):** what happens inside its model

- Understand: [Inside an LLM: the transformer](concepts/transformers/README.md) · [From predicting text to an assistant](concepts/transformers/from-text-to-assistant.md) · [Long contexts: time, memory, and what gets lost](concepts/transformers/long-contexts.md) · [Types of transformers: which one for each job](concepts/transformers/types-of-transformers.md)
- Create: [Create and train a small transformer](concepts/transformers/create-a-small-one.md) · [Use, adapt, or train from zero](concepts/transformers/use-adapt-or-train.md)

**[Basic RAG](architectures/basic-rag/README.md):** one more tool: a search in documents

- Prototype: [How RAG works, and when to use it](architectures/basic-rag/README.md) · [Preparing documents: from files to chunks](architectures/basic-rag/preparing-documents.md) · [Embeddings and semantic search](architectures/basic-rag/embeddings-and-search.md) · [Answering with sources](architectures/basic-rag/answering-with-sources.md) · [Test it with 25 questions](architectures/basic-rag/testing.md)
- Chat: [Storing and updating the documents](architectures/basic-rag/storing-and-updating.md) · [A conversation with history](architectures/basic-rag/conversation.md) · [Keyword and hybrid search](architectures/basic-rag/hybrid-search.md) · [Improving it with real use](architectures/basic-rag/improving.md)
- Company: [Permissions for each user](architectures/basic-rag/permissions.md) · [Search in stages, with a reranker](architectures/basic-rag/search-in-stages.md) · [Operating it: audit, scale, and failures](architectures/basic-rag/operating.md) · [A complete decision, and the final challenge](architectures/basic-rag/final-challenge.md)
- To choose and build: [Types of chunks: which one, and when](architectures/basic-rag/types-of-chunks.md) · [Types of embeddings: which one, and when](architectures/basic-rag/types-of-embeddings.md) · [What to use: choosing the models](architectures/basic-rag/choosing-models.md)

<details>
<summary><b>To design a complete system</b></summary>

| Reading | What you'll learn |
|---------|----------------|
| [Thinking like an AI architect](concepts/thinking-like-an-ai-architect.md) | Seven questions to answer before you build an AI system |
| [The LLM as a system component](concepts/the-llm-as-a-system-component.md) | What a language model does, its limits, and what to build around it |
| [Prompting, RAG, or fine-tuning](decisions/prompting-rag-or-fine-tuning.md) | What each one changes, and which to try first |
| [Data extraction](architectures/data-extraction/README.md) | How to turn text into data, and stop the errors that nobody sees |
| [Message desk](architectures/message-desk/README.md) | How to send each message to the right place, and survive a stop |
| [A model as a judge](architectures/model-judge/README.md) | How to review many answers with a model, and when not to trust it |

</details>

<details>
<summary><b>Examples with code that you can run</b></summary>

Five small systems for a fictional store. [You choose the model](shared/README.md): a small one on your computer with Ollama, or Claude with the Anthropic API or Amazon Bedrock. Each step uses the same example and shows its real results, including what failed.

**A system that answers from documents**

| Step | Question | Reading |
|------|----------|---------|
| 1. Build | How does it work? | [Basic RAG](architectures/basic-rag/README.md), then a notebook for each level: [prototype](architectures/basic-rag/example/level-1-prototype.ipynb), [chat](architectures/basic-rag/example/level-2-chat.ipynb), and [company](architectures/basic-rag/example/level-3-company.ipynb) |
| 2. Evaluate | Does it work? | [Evaluating a RAG system](concepts/evaluating-a-rag-system.md) and section 6 of [the first notebook](architectures/basic-rag/example/level-1-prototype.ipynb) |
| 3. Decide | Did I need it? | [Prompting, RAG, or fine-tuning](decisions/prompting-rag-or-fine-tuning.md) |
| 4. Protect | What if someone attacks it? | [Prompt injection](architectures/tool-agent/prompt-injection.md) and its [notebook](architectures/basic-rag/example/protect.ipynb) |

**An agent that acts on orders**

| Step | Question | Reading |
|------|----------|---------|
| 1. Build | How does it work? | [Agent with tools](architectures/tool-agent/README.md), then its [notebook](architectures/tool-agent/example/level-1-one-agent.ipynb) |
| 2. Design | Why does it choose badly? | [Designing tools for a model](architectures/tool-agent/designing-tools.md) |
| 3. Evaluate | Does it do what it says? | [Evaluating an agent](architectures/tool-agent/evaluating-an-agent.md) and its [notebook](architectures/tool-agent/example/evaluate.ipynb) |
| 4. Decide | Did it have to be an agent? | [Workflow or agent](architectures/tool-agent/workflow-or-agent.md) |
| 5. Protect | What if someone attacks it? | Its [notebook](architectures/tool-agent/example/protect.ipynb) |

**Invoices that become data**

| Step | Question | Reading |
|------|----------|---------|
| 1. Understand | Is a valid answer true? | [Structured outputs](concepts/structured-outputs.md) |
| 2. Build | How does it work? | [Data extraction](architectures/data-extraction/README.md), then its [notebook](architectures/data-extraction/example/build.ipynb) |
| 3. Evaluate | Which errors does nobody see? | Its [notebook](architectures/data-extraction/example/evaluate.ipynb), which also compares it with patterns in code |

**A desk that joins them**

| Step | Question | Reading |
|------|----------|---------|
| 1. Understand | What if it stops in the middle? | [State and resumption](architectures/tool-agent/state-and-resumption.md) |
| 2. Build | How does it work? | [Message desk](architectures/message-desk/README.md), then its [notebook](architectures/message-desk/example/build.ipynb) |
| 3. Evaluate | How many messages go to the wrong place? | Its [notebook](architectures/message-desk/example/evaluate.ipynb) |

**A reviewer for the answers**

| Step | Question | Reading |
|------|----------|---------|
| 1. Understand | Can a model review another one? | [A model as a judge](architectures/model-judge/README.md) |
| 2. Build and evaluate | Does it agree with you? | Its [notebook](architectures/model-judge/example/judge.ipynb) |

</details>

## Read it with your agent.

Give your coding agent the link to this repository, and ask about your own project:

> Read AGENTS.md in this repository. Help me decide if my project needs a workflow or an agent, and explain why.

Is all of this new to you? [AI Made Simple](https://github.com/ai-step-by-step/ai-made-simple) explains the same ideas without code.

## Help to improve it.

[Propose a topic](https://github.com/ai-step-by-step/ai-for-engineers/issues/new?template=content-proposal.md), or correct an error. [How to contribute](CONTRIBUTING.md) explains the steps. The license is [MIT](LICENSE).

<sub>The company is invented, and we put the fault in on purpose. The run is real: an agent of Claude Code with two helpers did it once, on 25 December 2026, in 31 recorded steps and 53 seconds. Its instructions asked for two helpers, a test of the repair, and a report. Nobody told it the cause. The canceled order comes from another recorded run, of the small example in [Agents](architectures/tool-agent/README.md).</sub>
