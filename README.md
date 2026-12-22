<div align="center">

# 🧭 AI Systems Atlas · Handbook

**Learn to think like an AI systems engineer and architect.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

</div>

---

## Why does this exist?

Most AI content teaches you how to **use a tool**: a framework, a chatbot, an agent. Tools change fast, and that knowledge ages with them.

This project focuses on **judgment**: when AI is the right choice and when it isn't, how to choose between alternatives, and how to think about what happens when a system fails, grows, gets expensive, or is attacked.

It is vendor- and framework-neutral: **concepts come first; tools are interchangeable examples.**

## 🚀 Start here

| Reading | Level | What you'll learn |
|---------|-------|----------------|
| [Thinking like an AI architect](concepts/thinking-like-an-ai-architect.md) | 🟢 | Seven questions to answer before you build an AI system |
| [The LLM as a system component](concepts/the-llm-as-a-system-component.md) | 🟢 | What a language model does, its limits, and what to build around it |
| [Workflow or agent: how to decide](decisions/workflow-or-agent.md) | 🟡 | How much autonomy to give the model, with a decision tree |
| [Reference architecture: basic RAG](architectures/basic-rag/README.md) | 🟡 | Components, decisions, and failure modes of a system that answers from documents |

🟢 **Fundamental:** no advanced technical prerequisites · 🟡 **Intermediate:** requires programming and basic AI concepts

## 🧪 Follow one example from start to end

A small RAG system for a fictional store, which runs on your computer. Each step uses the same example and shows its real results, including what failed.

| Step | Question | Reading |
|------|----------|---------|
| 1. Build | How does it work? | [Basic RAG](architectures/basic-rag/README.md), then its [notebook](architectures/basic-rag/example/build.ipynb) |
| 2. Evaluate | Does it work? | [Evaluating a RAG system](concepts/evaluating-a-rag-system.md) and its [notebook](architectures/basic-rag/example/evaluate.ipynb) |
| 3. Decide | Did I need it? | [Prompting, RAG, or fine-tuning](decisions/prompting-rag-or-fine-tuning.md) |
| 4. Protect | What if someone attacks it? | [Prompt injection](concepts/prompt-injection.md) and its [notebook](architectures/basic-rag/example/protect.ipynb) |

## 🤖 Learn with your agent

Give your coding agent the link to this repository and ask, for example:

> Read AGENTS.md in this repository. Help me decide if my project needs a workflow or an agent, and explain why.

It gets the full detail of each page, and you can ask it to go deeper with your own project as the example.

## ✨ What to expect

- **Judgment before tools:** the *why* and the *trade-offs*, not just the *how*.
- **When NOT to use it:** architectures and patterns include their limits.
- **Review dates:** every reading shows when it was last reviewed.

## 🤝 How to contribute

- 💡 [Propose a topic](https://github.com/ai-systems-atlas/handbook/issues/new?template=content-proposal.md) you'd like to see. You don't need to have written anything yet.
- 📝 Write a new piece or improve an existing one.
- 🐛 Fix errors or outdated content.

Start with [CONTRIBUTING.md](CONTRIBUTING.md). If you find this project useful, a ⭐ helps more people find it.

## 📄 License

[MIT](LICENSE)
