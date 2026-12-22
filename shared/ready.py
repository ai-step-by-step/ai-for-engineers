"""Gets a notebook ready for the chosen provider: installs and checks only what that one needs."""
import getpass
import importlib
import importlib.util
import json
import os
import subprocess
import sys
import urllib.request

import providers


def installed(host):
    with urllib.request.urlopen(host + "/api/tags", timeout=10) as response:
        return {model["name"].removesuffix(":latest") for model in json.load(response)["models"]}


def download(host, model):
    print("Downloading", model)
    request = urllib.request.Request(host + "/api/pull", json.dumps({"model": model}).encode())
    shown = -1
    with urllib.request.urlopen(request) as response:
        for line in response:  # Ollama sends one line for each advance
            step = json.loads(line)
            if "error" in step:
                raise SystemExit(f"Ollama could not download {model}: {step['error']}")
            tenth = 10 * step.get("completed", 0) // step.get("total", 1)
            if step.get("total", 0) > 10_000_000 and tenth > shown:
                shown = tenth
                print(f"  {10 * tenth}%")


def check_ollama(needed):
    import with_ollama
    try:
        found = installed(with_ollama.HOST)
    except OSError:
        raise SystemExit("Ollama does not answer. Open it, or install it from https://ollama.com, and run this cell again.")
    for model in needed:
        if model not in found:
            download(with_ollama.HOST, model)
        print("Model", model, "ready")


def install_claude():
    if importlib.util.find_spec("anthropic") and importlib.util.find_spec("boto3"):
        return
    if sys.prefix == sys.base_prefix:
        raise SystemExit("This is the Python of your system. Choose the kernel of your .venv, and run this cell again.")
    print("Installing the package of Claude")
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "anthropic[bedrock]"], check=True)
    importlib.invalidate_caches()


def check_anthropic(model):
    import with_claude

    def ask():  # it asks about the model, and generates no text
        with_claude.client("anthropic", model).models.retrieve(model)

    try:
        ask()
    except Exception as error:
        if os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit(f"The Anthropic API did not accept the request: {error}")
        # The key stays in the memory of this kernel. It is not shown, and it is not saved in the notebook.
        os.environ["ANTHROPIC_API_KEY"] = getpass.getpass("No sign-in was found. Paste your key of the Anthropic API here: ")
        with_claude.client.cache_clear()
        try:
            ask()
        except Exception as again:
            del os.environ["ANTHROPIC_API_KEY"]
            raise SystemExit(f"The Anthropic API did not accept the request: {again}")


def check_claude(provider, model):
    install_claude()
    import with_claude
    if provider == "anthropic":
        check_anthropic(model)
        print("Model", model, "ready")
    else:
        if not (os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")):
            raise SystemExit("Set the variable AWS_REGION to a region where your account can use Claude, such as us-east-1.")
        with_claude.client(provider, model)
        print("Model", model, "chosen. The first question will show if your account can use it.")
    print("Your texts go to this provider, and it charges for each call.")


def check_python():
    if sys.version_info < (3, 10):
        raise SystemExit("Choose a kernel with Python 3.10 or later.")
    print("Python", sys.version.split()[0])


def check(search=False):
    """With search=True, also check the model that turns texts into vectors."""
    check_python()
    chosen, local = providers.provider(), []
    if search and providers.embed_provider() == "ollama":
        local.append(providers.embed_model())
    if chosen == "ollama":
        local.append(providers.chat_model())
    if local:
        check_ollama(local)
    if chosen != "ollama":
        check_claude(chosen, providers.chat_model())
