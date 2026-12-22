"""Calls to Claude, with the Anthropic API or with Amazon Bedrock.

Both use the same package and the same request; only the client changes.
Neither the key nor the AWS credentials are in this code: the clients find them in your environment.
"""
import functools
import json
import os

INSTALL = 'pip install "anthropic[bedrock]"'


@functools.lru_cache
def client(provider, model):
    try:
        import anthropic
    except ImportError:
        raise SystemExit(f"This provider needs a package: {INSTALL}")
    if provider == "anthropic":
        return anthropic.Anthropic()
    # Amazon Bedrock serves Claude at two addresses, and the name of the model says which one:
    # "anthropic.claude-..." or, with the region group first, "global.anthropic.claude-...".
    return anthropic.AnthropicBedrockMantle() if model.startswith("anthropic.") else anthropic.AnthropicBedrock()


def closed(schema):
    """The same schema with the rules of Claude: closed objects, and no minimum or maximum."""
    if isinstance(schema, list):
        return [closed(item) for item in schema]
    if not isinstance(schema, dict):
        return schema
    schema = {key: closed(value) for key, value in schema.items()}
    if schema.get("type") == "object":
        schema["additionalProperties"] = False
    if schema.get("type") == "integer" and "minimum" in schema and "maximum" in schema:
        schema["enum"] = list(range(schema.pop("minimum"), schema.pop("maximum") + 1))
    return schema


def ask(provider, model, messages, schema=None, tools=None):
    body = {
        "model": model,
        "max_tokens": 16000,  # room for the reasoning, which these models do first, and the answer
        "messages": [message for message in messages if message["role"] != "system"],
    }
    system = "\n\n".join(message["content"] for message in messages if message["role"] == "system")
    if system:
        body["system"] = system
    if schema:
        body["output_config"] = {"format": {"type": "json_schema", "schema": closed(schema)}}
    if tools:
        body["tools"] = [
            {"name": tool["function"]["name"], "description": tool["function"]["description"],
             "input_schema": closed(tool["function"]["parameters"])}
            for tool in tools
        ]
    reply = client(provider, model).messages.create(**body)
    if reply.stop_reason not in ("end_turn", "tool_use"):  # cut, refused, or without the shape of the schema
        raise RuntimeError(f"The answer did not finish: {reply.stop_reason}")
    text = "".join(block.text for block in reply.content if block.type == "text").strip()
    calls = [(block.name, block.input) for block in reply.content if block.type == "tool_use"]
    # All the blocks go back, also the reasoning: Claude continues from it after a tool.
    return text, calls, {"role": "assistant", "content": reply.content}


def tool_results(turn, calls, results):
    # Claude identifies each call by its id, which is in its turn.
    ids = [block.id for block in turn.get("content", []) if block.type == "tool_use"]
    return [{"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": id, "content": json.dumps(result)} for id, result in zip(ids, results)]}]


@functools.lru_cache
def runtime():
    try:
        import boto3
    except ImportError:
        raise SystemExit(f"This provider needs a package: {INSTALL}")
    # The Claude client reads AWS_REGION first, and this one must use the same region.
    return boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION"))


def titan_embed(model, texts):
    """Amazon Titan Text Embeddings V2. It takes one text at a time and expects no prefix."""
    vectors = []
    for text in texts:
        reply = runtime().invoke_model(modelId=model, body=json.dumps({"inputText": text}))
        vectors.append(json.loads(reply["body"].read())["embedding"])
    return vectors
