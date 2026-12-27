"""One question to a system, and what the code looks at before the model reads the answer."""
SHOP = {"production": {"payments": 100, "failed": 68}, "test": {"payments": 100, "failed": 0}}


def count_payments(environment, hour="10:40", works=True):
    """The connection. It says its place and the hour of its data. If the system does not answer, it says that, and not a zero."""
    if not works:
        return {"error": "the system did not answer"}
    return {"environment": environment, "hour": hour, **SHOP[environment]}


def minutes(hour):
    hours, rest = hour.split(":")
    return int(hours) * 60 + int(rest)


def why_not(answer, now, expected="production", oldest=10):
    """The first reason to not use an answer, or None. It is only code: the model is not asked."""
    if "error" in answer:
        return answer["error"] + ". We do not know if the payments fail"
    if "environment" not in answer or "hour" not in answer:
        return "it does not say its place, or its hour"
    if answer["environment"] != expected:
        return f"it is from {answer['environment']}, and we need {expected}"
    if minutes(now) - minutes(answer["hour"]) > oldest:
        return f"its data is {minutes(now) - minutes(answer['hour'])} minutes old"
    return None


def pieces(agents, systems):
    """What somebody has to write: each agent with its own code for each system, or one part for each agent and one for each system."""
    return agents * systems, agents + systems
