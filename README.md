<div align="center">

# 🧭 AI Systems Atlas · AI for Engineers

**The AI systems handbook for engineers.** Learn to think like an AI systems engineer and architect.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

</div>

---

## Why does this exist?

Most AI content teaches you how to **use a tool**: a framework, a chatbot, an agent. Tools change fast, and that knowledge ages with them.

This project focuses on **judgment**: when AI is the right choice and when it isn't, how to choose between alternatives, and how to think about what happens when a system fails, grows, gets expensive, or is attacked.

It is vendor- and framework-neutral: **concepts come first; tools are interchangeable examples.**

## 🚀 Start here

Six guides, in the order of [AI Made Simple](https://github.com/ai-systems-atlas/ai-made-simple), which tells the same ideas without code. Each guide has drawings, notebooks with real results, decisions with their trade-offs, and instructions for your agent.

| Guide | Level | What you'll learn |
|---------|-------|----------------|
| 1. [How a model learns from examples](concepts/learning/README.md) | 🟢 | A weighted sum, a neural network, and how to know if it learned or only remembers |
| 2. [Words](concepts/language/README.md) | 🟢 | Tokens, the choice of each word, embeddings, why a model invents, and what a chat remembers |
| 3. [Inside an LLM: the transformer](concepts/transformers/README.md) | 🟡 | What happens inside, long contexts, types of models, and when to use, adapt, or train one |
| 4. [Basic RAG](architectures/basic-rag/README.md) | 🟡 | A system that answers from documents, in three levels: a prototype, a chat, and a company |
| 5. [Agents](architectures/tool-agent/README.md) | 🟡 | Tools, protection, long work, one agent or several, and how to create your own |
| 6. [Evaluation](concepts/evaluation/README.md) | 🟢 | How much of a result is luck, a model that reviews another, and what to look at in production |

**To design a complete system:**

| Reading | Level | What you'll learn |
|---------|-------|----------------|
| [Thinking like an AI architect](concepts/thinking-like-an-ai-architect.md) | 🟢 | Seven questions to answer before you build an AI system |
| [The LLM as a system component](concepts/the-llm-as-a-system-component.md) | 🟢 | What a language model does, its limits, and what to build around it |
| [Prompting, RAG, or fine-tuning](decisions/prompting-rag-or-fine-tuning.md) | 🟡 | What each one changes, and which to try first |
| [Data extraction](architectures/data-extraction/README.md) | 🟡 | How to turn text into data, and stop the errors that nobody sees |
| [Message desk](architectures/message-desk/README.md) | 🟡 | How to send each message to the right place, and survive a stop |
| [A model as a judge](architectures/model-judge/README.md) | 🟡 | How to review many answers with a model, and when not to trust it |

🟢 **Fundamental:** no advanced technical prerequisites · 🟡 **Intermediate:** requires programming and basic AI concepts

## 🧪 Follow an example from start to end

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

## 🤖 Learn with your agent

Give your coding agent the link to this repository and ask, for example:

> Read AGENTS.md in this repository. Help me decide if my project needs a workflow or an agent, and explain why.

It gets the full detail of each page, and you can ask it to go deeper with your own project as the example.

## ✨ What to expect

- **Judgment before tools:** the *why* and the *trade-offs*, not just the *how*.
- **When NOT to use it:** architectures and patterns include their limits.
- **Review dates:** every reading shows when it was last reviewed.

## 🤝 How to contribute

- 💡 [Propose a topic](https://github.com/ai-systems-atlas/ai-for-engineers/issues/new?template=content-proposal.md) you'd like to see. You don't need to have written anything yet.
- 📝 Write a new piece or improve an existing one.
- 🐛 Fix errors or outdated content.

Start with [CONTRIBUTING.md](CONTRIBUTING.md). If you find this project useful, a ⭐ helps more people find it.

## 📄 License

[MIT](LICENSE)
