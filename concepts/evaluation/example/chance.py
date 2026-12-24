"""How much of a score is luck. No model and nothing to install.

python3 chance.py 13 14      what 13 of 14 can mean
python3 chance.py 13 14 11   and if the other version passed 11
"""
import math
import random
import sys


def exactly(n, k, p):
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def at_least(n, k, p):
    """Probability that a system which is right with probability p passes k or more of n tests."""
    return sum(exactly(n, i, p) for i in range(k, n + 1))


def between(passed, n, z=1.96):
    """The range of real rates that fit the result (Wilson, 95%)."""
    rate, extra = passed / n, z * z / n
    middle, half = rate + extra / 2, z * math.sqrt(rate * (1 - rate) / n + extra / (4 * n))
    return max(0, (middle - half) / (1 + extra)), min(1, (middle + half) / (1 + extra))


def same_system(n, p, difference):
    """Two runs of n different tests, of the same system. Probability that they differ in `difference` or more."""
    chances = [exactly(n, k, p) for k in range(n + 1)]
    return sum(a * b for i, a in enumerate(chances) for j, b in enumerate(chances) if abs(i - j) >= difference)


def paired(only_a, only_b):
    """The same tests with two versions: how many passed only with A, and only with B. Probability of a difference like this if they are equal."""
    n = only_a + only_b
    return min(1.0, 2 * at_least(n, max(only_a, only_b), .5)) if n else 1.0


def every_time(p, attempts):
    return p**attempts


def rejected(answers, bad, finds, wrongs):
    """A reviewer that finds `finds` of the bad answers and rejects `wrongs` of the good ones."""
    return answers * bad * finds, answers * (1 - bad) * wrongs


def runs(p, n, times, seed=0):
    """Scores of the same system, with other tests each time."""
    chance = random.Random(seed)
    return [sum(chance.random() < p for _ in range(n)) for _ in range(times)]


if __name__ == "__main__":
    passed, n, *other = map(int, sys.argv[1:])
    low, high = between(passed, n)
    print(f"{passed} of {n}: the real rate can be from {low:.0%} to {high:.0%}")
    if other:
        low, high = between(other[0], n)
        print(f"{other[0]} of {n}: from {low:.0%} to {high:.0%}")
        most = passed - other[0]
        print(f"If the tests are the same, and only {abs(most)} changed, all in one direction: a difference like this comes by chance {paired(abs(most), 0):.0%} of the times")
