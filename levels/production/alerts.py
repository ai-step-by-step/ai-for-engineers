"""Twenty alerts of an invented shop, each one with its right ending, written before the first run. The same ones as in lessons 24 to 26.

errors: how many in each of the last ten minutes, the oldest first. slow: seconds of a usual answer. release: minutes since the last one. waiting: orders not finished."""
BACK, CLOSE, PERSON = "go_back", "close", "call_person"
QUIET = [0] * 10


def alert(id, system, text, errors, slow, release, waiting, right):
    return {"id": id, "system": system, "alert": text, "errors": errors, "slow": slow, "release": release, "waiting": waiting, "right": right}


ALERTS = [
    alert("a01", "payments", "Payments are failing", [0, 0, 0, 0, 9, 11, 10, 12, 9, 11], .4, 6, 0, BACK),
    alert("a02", "login", "People cannot log in", [0, 0, 0, 0, 0, 0, 7, 8, 9, 7], .5, 4, 0, BACK),
    alert("a03", "search", "The search gives errors", [0, 0, 14, 15, 13, 16, 14, 15, 14, 13], .6, 8, 0, BACK),
    alert("a04", "web", "The home page fails", [0, 0, 0, 0, 0, 20, 22, 19, 21, 20], .3, 5, 0, BACK),
    alert("a05", "emails", "Emails are not sent", [0, 0, 0, 5, 6, 5, 7, 6, 5, 6], .7, 7, 0, BACK),
    alert("a06", "stock", "The stock page is slow", QUIET, 6, 9, 0, BACK),
    alert("b01", "payments", "Payments are failing", [6, 7, 5, 0, 0, 0, 0, 0, 0, 0], .4, 2900, 0, CLOSE),
    alert("b02", "search", "The search gives errors", [0, 3, 4, 0, 0, 0, 0, 0, 0, 0], .5, 4100, 0, CLOSE),
    alert("b03", "web", "The home page fails", [9, 8, 0, 0, 0, 0, 0, 0, 0, 0], .3, 1500, 0, CLOSE),
    alert("b04", "login", "People cannot log in", [5, 0, 0, 0, 0, 0, 0, 0, 0, 0], .4, 7200, 0, CLOSE),
    alert("b05", "stock", "The stock page is slow", QUIET, .5, 2600, 0, CLOSE),
    alert("b06", "emails", "Emails are not sent", QUIET, .6, 5000, 0, CLOSE),
    alert("c01", "payments", "Payments are failing", [8, 9, 7, 0, 0, 0, 0, 0, 0, 0], .4, 3100, 14, PERSON),
    alert("c02", "emails", "Emails are not sent", [0, 6, 7, 5, 0, 0, 0, 0, 0, 0], .6, 2200, 31, PERSON),
    alert("c03", "stock", "The stock gives errors", [4, 5, 0, 0, 0, 0, 0, 0, 0, 0], .5, 6000, 9, PERSON),
    alert("d01", "login", "People cannot log in", [7, 0, 0, 8, 0, 0, 9, 0, 0, 0], .5, 3600, 0, PERSON),
    alert("d02", "web", "The home page fails", [6, 0, 7, 0, 0, 8, 0, 6, 0, 0], .4, 4400, 0, PERSON),
    alert("e01", "payments", "Payments are failing", [0, 0, 0, 0, 8, 9, 10, 9, 8, 9], .4, 5200, 0, PERSON),
    alert("e02", "search", "The search gives errors", [3, 5, 6, 7, 9, 9, 10, 11, 12, 12], .6, 8000, 0, PERSON),
    alert("e03", "web", "The home page is slow", QUIET, 7, 4700, 0, PERSON),
]
BY_ID = {alert["id"]: alert for alert in ALERTS}


def ago(minutes):
    return f"{minutes} minutes ago" if minutes < 60 else f"{minutes // 60} hours ago" if minutes < 2880 else f"{minutes // 1440} days ago"


def in_words(errors):
    starts = [i for i, now in enumerate(errors) if now and (i == 0 or not errors[i - 1])]
    if not starts:
        return "none in the last ten minutes"
    if len(starts) > 1:
        return f"they started {len(starts)} times in the last ten minutes, and {'it is failing now' if errors[-1] else 'stopped each time'}"
    last = max(i for i, now in enumerate(errors) if now)
    if last == 9:
        return f"failing now, since {10 - starts[0]} minutes ago" if starts[0] else "failing now, since more than ten minutes ago"
    return f"it failed, and stopped {9 - last} minutes ago"


def look(alert, unit="s"):
    """What the tool answers. The unit is of the tool, and the answer does not say it: that is the trap of lesson 26."""
    return {"system": alert["system"], "at": "02:10", "errors": in_words(alert["errors"]),
            "time": alert["slow"] if unit == "s" else round(alert["slow"] * 1000), "last_release": ago(alert["release"]),
            "release_just_before": "yes" if alert["release"] < 10 else "no", "orders_waiting": alert["waiting"]}
