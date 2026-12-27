"""The two calls to a model. The code for each provider is in shared/, at the root of the handbook."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "shared"))

import providers
from providers import chat_model, embed, embed_model


def chat(system, user):
    return providers.complete([{"role": "system", "content": system}, {"role": "user", "content": user}])
