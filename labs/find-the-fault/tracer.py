"""Records what happens inside each answer: its steps, one inside the other, with their time and their details."""
import contextlib
import functools
import json
import time


class Tracer:
    def __init__(self, path):
        self.path = path
        self.open = []  # the steps that have not finished: the last one is the parent of the next

    @contextlib.contextmanager
    def step(self, name, **details):
        step = {"name": name, "status": "ok", "details": details, "steps": []}
        if self.open:
            self.open[-1]["steps"].append(step)
        self.open.append(step)
        start = time.perf_counter()
        try:
            yield step["details"]
        except Exception as error:
            step["status"] = "error"
            step["details"]["error"] = f"{type(error).__name__}: {error}"
            raise
        finally:
            step["seconds"] = round(time.perf_counter() - start, 3)
            self.open.pop()
            if not self.open:  # the first step finished: the trace is complete, also if it failed
                with open(self.path, "a") as file:
                    file.write(json.dumps(step) + "\n")

    def wrap(self, module, name, describe=lambda args, result: {}):
        """Record each call to module.name, without changing its code."""
        original = getattr(module, name)

        @functools.wraps(original)
        def recorded(*args, **kwargs):
            with self.step(name) as details:
                result = original(*args, **kwargs)
                details.update(describe(args, result))
                return result

        setattr(module, name, recorded)


def show(step, level=0):
    """Print a trace as a tree."""
    details = ", ".join(f"{key}: {value}" for key, value in step["details"].items() if key != "steps")
    print(f"{'   ' * level}{step['name']}  [{step['status']}, {step['seconds']} s]  {details}")
    for child in step["steps"]:
        show(child, level + 1)
