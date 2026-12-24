"""Learning from examples, in NumPy: first a line with two weights, and then a small neural network.

pip install numpy
python3 learn.py

The deliveries are invented, and made by code, so we know the rule that each model has to discover.
"""
import numpy as np


# --- 1. A line: how many minutes does a delivery take? ---

def deliveries(count, seed):
    """The rule that the model does not see: 12 minutes to prepare, 4 for each km, and some luck."""
    luck = np.random.default_rng(seed)
    km = luck.uniform(0.5, 10, count)
    return km, 12 + 4 * km + luck.normal(0, 3, count)


def train_line(km, minutes, step, rounds):
    """Two weights, that start at 0. In each round they move a little, against the error. It returns each position."""
    base, per_km = 0.0, 0.0
    path = [(base, per_km, float(np.mean(minutes ** 2)))]
    for _ in range(rounds):
        wrong = base + per_km * km - minutes            # positive: the guess was too high
        base -= step * 2 * np.mean(wrong)               # how much each weight added to the error,
        per_km -= step * 2 * np.mean(wrong * km)        # and one step the other way
        path.append((float(base), float(per_km), float(np.mean((base + per_km * km - minutes) ** 2))))
    return path


# --- 2. A neural network: will this parcel arrive late? ---

def parcels(count, seed, far=5, surprise=0.08):
    """The rule that the model does not see: a light parcel goes by bike, and is late if it is far.
    A heavy one goes by van, which visits the far streets first, and is late if it is near.
    And 8% of the results change, because of things that the data does not have, such as rain. `far` is the distance from which a bike is late."""
    luck = np.random.default_rng(seed)
    x = luck.uniform(0, 10, (count, 2))                 # km, kg
    late = np.where(x[:, 1] < 5, x[:, 0] > far, x[:, 0] <= 5)
    return x, late ^ (luck.random(count) < surprise)


class Network:
    """Inputs, one row of neurons, and one output. With 0 neurons, it is only a weighted sum."""

    def __init__(self, neurons, inputs=2, seed=0):
        luck = np.random.default_rng(seed)
        self.neurons = neurons
        last = neurons or inputs
        self.w1, self.b1 = luck.normal(0, 1, (inputs, neurons)), luck.normal(0, 1, neurons)
        self.w2, self.b2 = luck.normal(0, 1, last) / np.sqrt(last), 0.0

    @property
    def size(self):
        return self.w1.size + self.b1.size + self.w2.size + 1 if self.neurons else self.w2.size + 1

    def forward(self, x):
        """From the numbers of a parcel to the probability of late."""
        x = (np.asarray(x, float) - 5) / 3              # similar sizes around 0 help the training
        row = np.maximum(0, x @ self.w1 + self.b1) if self.neurons else x   # each neuron: a weighted sum, and nothing below 0
        return x, row, 1 / (1 + np.exp(-np.clip(row @ self.w2 + self.b2, -30, 30)))

    def predict(self, x):
        return self.forward(x)[2]

    def error(self, x, late):
        """Low if it gave a high probability to what happened."""
        p = np.clip(self.predict(x), 1e-9, 1 - 1e-9)
        return float(-np.mean(np.where(late, np.log(p), np.log(1 - p))))

    def right(self, x, late):
        return float(np.mean((self.predict(x) > .5) == late))

    def train(self, x, late, rounds=2000, step=0.02, look=None, every=100):
        """The same idea as the line. The error goes back through the network, so each weight knows its part.
        Each weight adapts the size of its own step: this method is called Adam."""
        names, seen = ("w1", "b1", "w2", "b2") if self.neurons else ("w2", "b2"), []
        mean, size = {n: 0.0 for n in names}, {n: 0.0 for n in names}
        for r in range(rounds + 1):
            if look and r % every == 0:
                seen.append(look(r, self))
            inputs, row, p = self.forward(x)
            wrong = (p - late) / len(late)                              # the output: too high, or too low
            part = {"w2": row.T @ wrong, "b2": wrong.sum()}
            if self.neurons:
                back = np.outer(wrong, self.w2) * (row > 0)             # the part of each neuron
                part |= {"w1": inputs.T @ back, "b1": back.sum(0)}
            for n in names:
                mean[n] = .9 * mean[n] + .1 * part[n]
                size[n] = .999 * size[n] + .001 * part[n] ** 2
                setattr(self, n, getattr(self, n) - step * (mean[n] / (1 - .9 ** (r + 1))) / (np.sqrt(size[n] / (1 - .999 ** (r + 1))) + 1e-8))
        return seen


if __name__ == "__main__":
    km, minutes = deliveries(40, 1)
    base, per_km, error = train_line(km, minutes, 0.01, 3000)[-1]
    print(f"The line learned: {base:.1f} minutes, and {per_km:.1f} for each km. The rule was 12 and 4.")
    x, late = parcels(400, 1)
    new, new_late = parcels(2000, 2)
    for neurons in (0, 2, 8):
        n = Network(neurons)
        n.train(x, late)
        print(f"{neurons} neurons, {n.size} weights: right in {n.right(x, late):.0%} of the learned parcels, and {n.right(new, new_late):.0%} of the new ones")
