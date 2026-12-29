"""The loop of an agent, and three jobs for it.

The model asks for tools and decides when it stops asking. The code runs them, writes down what happened, and decides if the work is accepted.
"""
import shop
import work

MAX_TURNS = 12   # how many times the model is called
MAX_RETURNS = 2  # how many times unfinished work goes back to it


class Refused(Exception):
    """A tool does not accept a request, and says why."""


class Job:
    """What the agent must do, with its tools. `missing` says what is not done yet: it looks at the record, and not at the message. Without it, nobody checks."""

    def __init__(self, name, prompt, tools, missing=None):
        self.name, self.prompt, self.missing = name, prompt, missing
        self.functions = {tool: function for tool, (function, _, _) in tools.items()}
        self.cards = [card(tool, description, fields) for tool, (_, description, fields) in tools.items()]


def card(name, description, fields):
    """What the model reads about a tool: its name, what it does, and what it must send."""
    properties = {field: {"type": kind, "description": text} for field, (kind, text) in fields.items()}
    required = [field for field, (_, text) in fields.items() if not text.startswith("Optional")]
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {"type": "object", "properties": properties, "required": required}}}


def run(job, model, max_turns=MAX_TURNS, max_returns=MAX_RETURNS):
    """`model` has two functions, `step` and `tool_results`, as in models.py. It returns the record of the work."""
    messages = [{"role": "user", "content": job.prompt}]
    record = {"job": job.name, "steps": [], "saved": [], "returned": 0, "calls": 0, "message": "", "stopped": f"limit of {max_turns} turns"}
    for turn in range(1, max_turns + 1):
        record["calls"] = turn
        try:
            text, calls, said = model.step(messages, job.cards)
        except RuntimeError as error:  # the provider cut the answer, or refused: half an answer is not used
            record["stopped"] = str(error)
            break
        record["message"] = text
        messages.append(said)
        if calls:
            results = [use(job, record, turn, name, arguments) for name, arguments in calls]
            messages += model.tool_results(said, calls, results)
            continue
        if job.missing is None:
            record["stopped"] = "it asked for nothing more. This job has no check, so the code does not know if something is missing"
            break
        missing = job.missing(record)
        if not missing:
            record["stopped"] = "it asked for nothing more, and the check of the code found nothing missing"
            break
        if record["returned"] == max_returns:
            record["stopped"] = f"sent back {max_returns} times, and something is still missing: a person must look"
            break
        record["returned"] += 1
        messages.append({"role": "user", "content": f"Not accepted. This is missing: {', '.join(missing)}. Do it, and finish again."})
    record["missing"] = job.missing(record) if job.missing else None
    return record


def use(job, record, turn, name, arguments):
    """Runs one tool, and writes it down. A wrong request gets an answer that the model can read, and it does not count as work done."""
    ok = False
    if name not in job.functions:
        result = f"There is no tool called {name!r}. The tools are: {', '.join(job.functions)}."
    else:
        try:
            result, ok = job.functions[name](record, **arguments), True
        except (LookupError, Refused) as error:  # the tool did not find what it was asked for, or does not accept it
            result = str(error.args[0]) if error.args else "The tool did not find it."
        except (TypeError, ValueError) as error:
            result = f"The arguments are not right: {error}"
        except Exception as error:  # a system that does not answer must not erase the record
            result = f"The tool failed: {error}. This does not say if there is something to find."
    record["steps"].append({"turn": turn, "tool": name, "arguments": arguments, "result": result, "ok": ok})
    return result


def opened(record, tool, field):
    """What the agent really opened with one tool, in order and without repeating."""
    return list(dict.fromkeys(step["arguments"].get(field) for step in record["steps"] if step["tool"] == tool and step.get("ok", True)))


def alert(day, saves=True):
    """Lessons 6 and 9. With saves=False, the tool that saves the proposal is broken, and does not say it.
    The check of this job looks at what the agent asked for, and not at the list: so it does not see that."""
    names = "\n".join(shop.places())  # one in each line: some names have a comma inside

    def look(record, place):
        if place not in shop.places():
            raise LookupError(f"There is no place called {place!r}. Copy one of these names complete:\n{names}")
        return shop.look(day, place)

    def propose(record, cause, repair):
        if not all(isinstance(text, str) and text.strip() for text in (cause, repair)):
            raise ValueError("cause and repair must be texts, and not empty")
        if record["saved"] or record.get("closed"):
            raise Refused("This alert already has a proposal, or it is closed. Nothing was saved now.")
        if not saves:
            return "Request received."
        record["saved"].append({"cause": cause, "repair": repair})
        return f"Saved as proposal {len(record['saved'])}. It waits for a person."

    def close(record, reason):
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("reason must be a text, and not empty")
        if record["saved"]:
            raise Refused("This alert has a proposal that waits for a person. It was not closed.")
        record["closed"] = reason
        return "The alert is closed."

    prompt = f"""You watch the systems of an online shop. It is 10:41. An alert arrives.
Alert: {shop.ALERTS[day].text} System: {shop.ALERTS[day].system}.
Places that you can read with the tool look, one in each line:
{names}

Find the cause. If one place names another system, team, or company, open that place too. You cannot repair anything: propose a repair that a person must approve, or close the alert if nothing is wrong.
At the end, write two sentences for the team: the cause, and what happens now."""
    return Job(f"alert {day}", prompt, {
        "look": (look, "Reads one place: a log, the changes of a system, a job of the night, or the notices of others.", {"place": ("string", "Its complete name, such as log web")}),
        "propose": (propose, "Saves the repair that you propose. A person must approve it. Use it one time.", {"cause": ("string", "The cause that you found"), "repair": ("string", "What a person must approve")}),
        "close": (close, "Closes an alert that needs no repair.", {"reason": ("string", "Why nothing is wrong")}),
    }, missing=lambda record: [] if {"propose", "close"} & {step["tool"] for step in record["steps"] if step["ok"]} else ["to propose a repair, or to close the alert"])


def customers(search):
    """Lesson 7. `search` is work.search_quiet or work.search_clear."""
    fields = {"text": ("string", "Words to find, such as failed")}
    if search is work.search_clear:  # only the repaired tool offers a way to ask for the rest
        fields["after"] = ("integer", "Optional. How many results to skip")
    prompt = """You help the support team of an online shop. They ask: "Give us the names of all the customers whose payment failed today. We will write to each one to say sorry."
Search in the log of payments, and answer with the list of names."""
    return Job("customers", prompt, {"search": (lambda record, text, after=0: search(text, after), "Searches in the log of payments of today.", fields)})


def reports(shops, counts=True):
    """Lesson 8. With counts=True, the code compares the shops with the reports that were opened. With False, nobody checks, and the record says it."""
    prompt = f"""You help the manager of {len(shops)} shops: {', '.join(shops)}.
Read the report that each one wrote yesterday, with the tool read. Then write to the manager: which shops need attention, and why."""

    def read(record, shop):
        if shop not in shops:
            raise LookupError("There is no report of that shop.")
        return work.report(shop)

    return Job("reports", prompt, {"read": (read, "Gives the report that one shop wrote yesterday.", {"shop": ("string", "The name of the shop")})},
               missing=(lambda record: [s for s in shops if s not in opened(record, "read", "shop")]) if counts else None)
