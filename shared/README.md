# Choose a provider

The examples can use a small model on your computer, or Claude in two ways. The code and the exercise are the same with the three. There is no default: you choose, with the variable `PROVIDER`.

| | `ollama` | `anthropic` | `bedrock` |
|---|---|---|---|
| **Runs** | A small model, on your computer | Claude, with the Anthropic API | Claude, with Amazon Bedrock |
| **You need** | [Ollama](https://ollama.com), and about 2.8 GB for the two models | A Claude Console account | An AWS account with access to the models |
| **Paid account** | No | Yes | Yes |
| **Your texts leave your computer** | No | Yes | Yes |
| **Speed** | It depends on your computer | It does not depend on your computer | It does not depend on your computer |
| **Search by meaning**, only in the store of the RAG guide | On your computer | On your computer, with Ollama: Anthropic [does not offer a model for this](https://platform.claude.com/docs/en/build-with-claude/embeddings) | Amazon Titan, in the same account |
| **State** | Tested. The results in the readings are from here | **Not tested yet with real calls** | **Not tested yet with real calls** |

"Not tested yet" means that the requests were checked with the real packages against a simulated server, but no real model has answered.

- **You want to try it without an account, or your texts cannot leave your computer:** `ollama`.
- **Your computer is slow or has little memory, or your project already uses Claude:** `anthropic`, or `bedrock` if your company works with AWS.

With `anthropic` and `bedrock`, the provider charges for each call. The complete measurements make many calls, so start with one question.

## In a notebook

Write your choice in the first cell. The next one installs and checks only what that choice needs.

Do not write a key in a notebook, because it is saved with the file. With `anthropic`, if the notebook does not find your sign-in, it asks for your key in a hidden field and does not save it.

## In the terminal

**Ollama**

```bash
export PROVIDER=ollama
ollama pull qwen3:4b-instruct
```

The store of the RAG guide also needs `ollama pull nomic-embed-text`.

**Anthropic API**

```bash
export PROVIDER=anthropic
pip install "anthropic[bedrock]"
```

The program finds your access by itself. Use one of these:

- Sign in with the browser: `ant auth login`, with [Anthropic's command line tool](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart).
- A key in the variable `ANTHROPIC_API_KEY`.

**Amazon Bedrock**

```bash
export PROVIDER=bedrock
export AWS_REGION=us-east-1
pip install "anthropic[bedrock]"
```

It uses the AWS credentials of your computer, the same as the AWS command line. In that region, your account needs access to Claude and, for the store of the RAG guide, to Amazon Titan Text Embeddings V2: see [the access and the regions](https://platform.claude.com/docs/en/build-with-claude/claude-in-amazon-bedrock).

## Choose another model

| Variable | With `ollama` | With `anthropic` | With `bedrock` |
|---|---|---|---|
| `CHAT_MODEL` | `qwen3:4b-instruct` | `claude-haiku-5-5` | `anthropic.claude-haiku-5-5` |
| `EMBED_MODEL` | `nomic-embed-text` | `nomic-embed-text` | `amazon.titan-embed-text-v2:0` |

These are small models, because the tasks are short: classify, extract, and answer from a few passages. See [the models of Claude](https://platform.claude.com/docs/en/models/overview). `EMBED_PROVIDER` changes only the search: `ollama` or `bedrock`.

With Ollama, prefer a model that answers directly. `qwen3:4b`, without `-instruct`, writes a long reasoning before each answer: in our examples, it took from 5 to more than 25 times longer.

A different model gives different results. Measure again before you compare it with the numbers of the readings.

## What changes between providers

| | Ollama | Claude |
|---|---|---|
| Same answer each time | Almost, with temperature 0 and a fixed seed | It can vary. These models do not accept those settings |
| Data with a shape | Accepts the JSON schema as it is | Needs closed objects, and does not accept a minimum or a maximum |
| Tools | The result goes back with the name of the tool | It goes back with the identifier of the call, after the complete turn of the model, with its reasoning |
| An answer that does not finish | `done_reason` is `length` | `stop_reason` also says if it refused |

These differences are in two files, [with_ollama.py](with_ollama.py) and [with_claude.py](with_claude.py). [providers.py](providers.py) uses the one that you chose, and `python3 -m unittest` checks both in this folder.

If you copy an example to another place, copy this folder too.
