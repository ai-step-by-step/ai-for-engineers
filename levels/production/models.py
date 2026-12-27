"""The calls to a model. The code for each provider is in shared/, at the root of the handbook."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "shared"))

from providers import chat_model, complete, step, tool_results
