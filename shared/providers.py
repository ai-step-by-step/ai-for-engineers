"""One way to call a model, for all the examples. You choose the provider, with the variable PROVIDER.

PROVIDER=ollama      a small model on your computer
PROVIDER=anthropic   Claude, with the Anthropic API
PROVIDER=bedrock     Claude, with Amazon Bedrock in your AWS account

There is no default: README.md, in this folder, compares the three.
"""
import os

CHAT_MODELS = {"ollama": "qwen3:4b-instruct", "anthropic": "claude-haiku-5-5", "bedrock": "anthropic.claude-haiku-5-5"}
EMBED_MODELS = {"ollama": "nomic-embed-text", "bedrock": "amazon.titan-embed-text-v2:0"}
CHOOSE = """Choose your model first, with the variable PROVIDER:
  ollama      a small model on your computer, without an account
  anthropic   Claude, with the Anthropic API and your account
  bedrock     Claude, with Amazon Bedrock and your AWS account
For example: export PROVIDER=ollama
In a notebook, write it in the first cell and run that cell again. To compare them, see shared/README.md."""


def provider():
    chosen = os.environ.get("PROVIDER", "")
    if chosen not in CHAT_MODELS:
        raise SystemExit(f"PROVIDER is {chosen!r}, and it is not one of the three.\n{CHOOSE}" if chosen else CHOOSE)
    return chosen


def chat_model():
    return os.environ.get("CHAT_MODEL") or CHAT_MODELS[provider()]


def embed_provider():
    """The Anthropic API has no model to search by meaning, so with it the search uses Ollama."""
    chosen = os.environ.get("EMBED_PROVIDER") or ("bedrock" if provider() == "bedrock" else "ollama")
    if chosen not in EMBED_MODELS:
        raise SystemExit(f"EMBED_PROVIDER is {chosen!r}. Use one of these: {', '.join(EMBED_MODELS)}")
    return chosen


def embed_model():
    return os.environ.get("EMBED_MODEL") or EMBED_MODELS[embed_provider()]


def code():
    """The file of the chosen provider. The others do not need to be installed."""
    if provider() == "ollama":
        import with_ollama as chosen
    else:
        import with_claude as chosen
    return chosen


def complete(messages, schema=None):
    """Return the text of the model. With a schema, the text is JSON with that shape."""
    return code().ask(provider(), chat_model(), messages, schema=schema)[0]


def step(messages, tools):
    """Return the text, the tools that the model asks for as (name, arguments), and its turn.

    Add the turn to the messages without changes: it can hold parts that the provider needs back.
    """
    return code().ask(provider(), chat_model(), messages, tools=tools)


def tool_results(turn, calls, results):
    """The messages that give the model the result of each call, in the same order."""
    return code().tool_results(turn, calls, results)


def unreachable(error):
    """True if no model answered, so that trying again later can work. A wrong request is another thing."""
    return type(error).__name__ in ("URLError", "ConnectionRefusedError", "ConnectionResetError", "APIConnectionError", "APITimeoutError")


def vary(number):
    """Let the next answers be different, to repeat a measurement. Claude already varies, and has no setting for it."""
    if provider() == "ollama":
        code().OPTIONS.update(temperature=0.7, seed=number)


def embed(texts, kind):
    """Turn texts into vectors. The kind is "document" or "query"."""
    if embed_provider() == "ollama":
        import with_ollama
        return with_ollama.embed(embed_model(), texts, kind)
    import with_claude
    return with_claude.titan_embed(embed_model(), texts)
