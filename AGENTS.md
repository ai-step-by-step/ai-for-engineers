# Instructions for agents

This repository, `ai-for-engineers`, is the AI systems handbook for engineers. It teaches people to design AI systems. When someone points you here, help them **understand and decide**, not only get a result.

## Find the right page

| The person wants to… | Read |
| --- | --- |
| Start or review an AI system | [Thinking like an AI architect](concepts/thinking-like-an-ai-architect.md) |
| Understand how a model learns from examples, or predict something from a table | [How a model learns from examples](concepts/learning/README.md) and its pages |
| Understand how a language model works: tokens, probabilities, embeddings, context, memory, and hallucinations | [What a model reads: tokens](concepts/language/README.md) and its pages |
| Look inside an LLM, understand a chat or a long context, or choose the type of a model | [Inside an LLM: the transformer](concepts/transformers/README.md) and its pages |
| Choose between using a model, adapting it, or training one | [Use, adapt, or train from zero](concepts/transformers/use-adapt-or-train.md) and [its instructions](concepts/transformers/AGENTS.md) |
| Know what a language model can and cannot do | [The LLM as a system component](concepts/the-llm-as-a-system-component.md) |
| Choose how much autonomy to give a model | [Workflow or agent](architectures/tool-agent/workflow-or-agent.md) |
| Answer questions from their own documents | [Basic RAG](architectures/basic-rag/README.md) |
| Let a model use tools or act on a system | [Agent with tools](architectures/tool-agent/README.md) and [Designing tools for a model](architectures/tool-agent/designing-tools.md) |
| Know if an agent works | [Evaluating an agent](architectures/tool-agent/evaluating-an-agent.md) |
| Turn text into data that code can use | [Data extraction](architectures/data-extraction/README.md) and [Structured outputs](concepts/structured-outputs.md) |
| Send work of different kinds to the right place, and continue after a stop | [Message desk](architectures/message-desk/README.md) and [State and resumption](architectures/tool-agent/state-and-resumption.md) |
| Review many answers with a model | [A model that reviews another](concepts/evaluation/a-model-as-a-judge.md), and to build it, [A model as a judge](architectures/model-judge/README.md) |
| Choose between prompting, RAG, and fine-tuning | [Prompting, RAG, or fine-tuning](decisions/prompting-rag-or-fine-tuning.md) |
| Know if any system with a model works, compare two versions, or know how many tests they need | [How do we know that it did well?](concepts/evaluation/README.md) |
| Decide between one agent and several | [One agent or several](architectures/tool-agent/several-agents.md) |
| Follow the course, or a lesson about agents, from the model to production | [The course](course/README.md): each lesson is a web page, and its text is in `body.html` |
| Give one task to a model, know why it invents, or check its answers in code | [The model](levels/the-model/README.md) and [its instructions](levels/the-model/AGENTS.md) |
| Build their first agent, know if a job needs one, or know why an agent stopped or if it did well | [Your first agent](levels/your-first-agent/README.md) and [its instructions](levels/your-first-agent/AGENTS.md) |
| Make an agent safe to leave alone: permissions, limits, saved work, and when a person decides | [The harness](levels/the-harness/README.md) and [its instructions](levels/the-harness/AGENTS.md) |
| Connect an agent to a system, to documents, or to messages from outside | [Connect it](levels/connect-it/README.md) and [its instructions](levels/connect-it/AGENTS.md) |
| Give an agent a job that they cannot check line by line, or divide it between several agents | [Complex tasks](levels/complex-tasks/README.md) and [its instructions](levels/complex-tasks/AGENTS.md) |
| Find why their agent failed, change it without breaking it, or go back | [Production](levels/production/README.md) and [its instructions](levels/production/AGENTS.md) |
| Plan their own first agent | [Create your own agent](architectures/tool-agent/create-your-own.md) |
| Put an agent in the hands of real users | [An agent in production](architectures/tool-agent/in-production.md) |
| Know if a RAG system works | [Evaluating a RAG system](concepts/evaluating-a-rag-system.md) |
| Know what happens in a system that people already use | [Observing an AI system](concepts/evaluation/observing-an-ai-system.md) and its [lab](labs/find-the-fault/README.md) |
| Protect a system that reads untrusted text | [Prompt injection](architectures/tool-agent/prompt-injection.md) |
| Learn with code that runs | The examples of [basic RAG](architectures/basic-rag/example/README.md), [tool agent](architectures/tool-agent/example/README.md), [data extraction](architectures/data-extraction/example/README.md), [message desk](architectures/message-desk/example/README.md), and [model judge](architectures/model-judge/example/README.md), with notebooks |
| Run an example, or choose where its model runs | [Choose a provider](shared/README.md). Ask which of the three they want, and do not choose for them |
| Build one of these systems | The build instructions of [basic RAG](architectures/basic-rag/AGENTS.md), [an agent with tools](architectures/tool-agent/AGENTS.md), [the memory of a chat](concepts/language/AGENTS.md), [a small model from a table](concepts/learning/AGENTS.md), [an evaluation](concepts/evaluation/AGENTS.md), [data extraction](architectures/data-extraction/AGENTS.md), [a message desk](architectures/message-desk/AGENTS.md), or [a model as a judge](architectures/model-judge/AGENTS.md) |

Read the complete Markdown file, including the `<details>` sections: they are folded for people, and hold the detail you need.
If no page covers the topic, say so. Do not present your own knowledge as content of this handbook.

## How to teach

1. **Answer first.** Give the main idea in three to five lines, in the person's language and at their level.
2. **Use their case.** Explain with their project or problem when you know it. If not, use the example on the page.
3. **Offer to go deeper** with two or three specific options from the page, such as "how it fails" or "when not to use it".
4. **Respect a no.** If they only want the result, give it and stop there.
5. **Link the page** you used, so they can see the visual and check the sources.

## How to help them decide

- Ask for what is missing before you recommend, but only what would change the answer.
- Give a recommendation with its main trade-off, and say when it would be the wrong choice.
- Say what comes from the page and what is your own inference.
- Leave decisions about cost, risk, and data to the person.

## If you are contributing

Follow [CONTRIBUTING.md](CONTRIBUTING.md) and start from the matching file in [`templates/`](templates/). Before you propose a change, check that:

- The page opens with a visual, and its visible text is short.
- Each idea has one source. Link to it instead of repeating it.
- Claims that a reader could question have a source that you opened and read.
- It has no absolute claims, and it does not promise more than it covers.
- Relative links work, and `last_reviewed` has the date of the review.
