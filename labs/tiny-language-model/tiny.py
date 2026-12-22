"""A language model that you can read: it counts which word follows, and uses the counts to write.

python3 tiny.py "the kettle has a"
"""
import collections
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).parent


# 1. Pieces: a model reads numbers, so the text is divided and each piece has a number


def learn_pieces(text, merges):
    """Start with letters, and join many times the pair that appears most. Return the list of joins."""
    words = collections.Counter(tuple(word) + ("_",) for word in text.split())  # "_" marks the end of a word
    joins = []
    for _ in range(merges):
        pairs = collections.Counter()
        for word, times in words.items():
            for pair in zip(word, word[1:]):
                pairs[pair] += times
        if not pairs:
            break
        best = max(pairs, key=lambda pair: (pairs[pair], pair))
        joins.append(best)
        words = collections.Counter({join(word, best): times for word, times in words.items()})
    return joins


def join(word, pair):
    result = []
    for piece in word:
        if result and (result[-1], piece) == pair:
            result[-1] += piece
        else:
            result.append(piece)
    return tuple(result)


def cut(word, joins):
    """Divide a word with the joins that were learned, also if it never appeared in the text."""
    pieces = tuple(word) + ("_",)
    for pair in joins:
        pieces = join(pieces, pair)
    return list(pieces)


# 2. Train: count what comes after each context


def train(text, context=2):
    """For each group of `context` words, count the next one. These counts are all that the model knows."""
    counts = collections.defaultdict(collections.Counter)
    for line in text.splitlines():
        words = ["<start>"] * context + line.split()
        for i in range(context, len(words)):
            counts[tuple(words[i - context:i])][words[i]] += 1
    return {"context": context, "counts": counts}


def next_words(model, text):
    """The probability of each next word. It looks only at the last words: the rest is out of its context."""
    words = ["<start>"] * model["context"] + text.split()
    counts = model["counts"].get(tuple(words[len(words) - model["context"]:]), {})
    total = sum(counts.values())
    return {word: times / total for word, times in sorted(counts.items(), key=lambda item: -item[1])}


# 3. Write: choose a word, add it, and ask again


def choose(options, temperature, random):
    """Temperature 0 takes the most probable. A higher one gives more opportunities to the others."""
    if temperature == 0:
        return max(options, key=options.get)
    weights = [probability ** (1 / temperature) for probability in options.values()]
    return random.choices(list(options), weights)[0]


def write(model, text="", temperature=0, seed=1, limit=20):
    chooser = random.Random(seed)
    while len(text.split()) < limit:
        options = next_words(model, text)
        if not options:  # it never saw this context
            break
        text = f"{text} {choose(options, temperature, chooser)}".strip()
        if text.endswith("."):
            break
    return text


if __name__ == "__main__":
    model = train((HERE / "text.txt").read_text())
    start = sys.argv[1] if len(sys.argv) > 1 else "the"
    print(next_words(model, start))
    for seed in range(5):
        print(" ", write(model, start, temperature=1, seed=seed))
