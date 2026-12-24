"""Gets a notebook ready: checks Python and the space in the disk, and downloads the models that it uses."""
import os
import pathlib
import shutil
import sys
import warnings

warnings.filterwarnings("ignore", message="IProgress not found")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")


def check(*names):
    """names: "gpt2", "base", "instruct", or "bge". Each one downloads only the first time."""
    if sys.version_info < (3, 11):
        raise SystemExit("Choose a kernel with Python 3.11 or later.")
    print("Python", sys.version.split()[0])
    free = shutil.disk_usage(pathlib.Path(__file__).parent).free / 1e9
    if free < 5:
        raise SystemExit(f"The models need up to 3 GB, and your disk has {free:.0f} GB free. Make space, and run this cell again.")
    if "gpt2" in names:
        import transformer  # it downloads GPT-2 and checks its files
        print("GPT-2 small ready, in", transformer.MODEL.name + "/")
    if {"base", "instruct", "bge"} & set(names):
        import real
        from transformers.utils import logging
        logging.disable_progress_bar()
        for name in names:
            if name in real.MODELS:
                print(f"Preparing {real.MODELS[name][0]}. The first time it downloads 1 GB, without showing the progress: it can take many minutes.", flush=True)
                real.load(name)
                print(real.MODELS[name][0], "ready, on", real.DEVICE)
        if "bge" in names:
            import adapt
            adapt.embed(["hello"])
            print("bge-small-en-v1.5 ready")
