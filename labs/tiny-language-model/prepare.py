"""Gets the notebook ready: checks Python, Ollama, and the model."""
import models
import ready  # in shared/


def check():
    ready.check_python()
    ready.check_ollama([models.CHAT_MODEL])
