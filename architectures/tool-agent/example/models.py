"""The calls to a model. The code for each provider is in shared/, at the root of the handbook."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "shared"))

import providers
from providers import step as chat, tool_results, vary


def fill(system, user, schema):
    """Return data with the shape of a JSON schema, instead of free text."""
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    return json.loads(providers.complete(messages, schema))
