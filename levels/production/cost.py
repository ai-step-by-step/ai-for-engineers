"""The text that a model reads for one finished job, and what falls first when many arrive. The limits are invented: put yours."""


def tokens_read(looks, start, answer):
    """The program sends the whole conversation in each call, so the model reads again everything from before. `start`: the instructions and the alert. `answer`: what one look adds."""
    return sum(start + answer * seen for seen in range(looks + 1))


def use(alerts, tokens_each, calls_each, to_a_person=0.9):
    return {"alerts for people in one hour": alerts * to_a_person, "calls in one minute": alerts * calls_each, "tokens in one minute": alerts * tokens_each}


def times_the_limit(used, limits):
    """More than 1: it does not fit. The first one is the one that falls first. Round only when you print it: 1.04 does not fit."""
    if set(limits) != set(used):
        raise ValueError(f"The limits must have these names: {', '.join(used)}")
    return sorted(((used[name] / limits[name], name) for name in limits), reverse=True)
