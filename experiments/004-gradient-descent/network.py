# THE NETWORK: Nielsen's network.py, with numpy doing the maths.
#
#   a1 = σ(W1 x  + b1)      the hidden layer: each neuron looks at all 27 switches
#   a2 = σ(W2 a1 + b2)      the output layer: 9 cells, each looks at every hidden neuron
#
# Or in one line:  a2 = σ(W2 σ(W1 x + b1) + b2)
#
# sizes = [27, 18, 9] gives self.weights = [W1, W2] and self.biases = [b1, b2].
# W1 is 18 × 27: row j is hidden neuron j's 27 weights. W2 is 9 × 18.
# In numpy, W @ a is "W times a": every row's weighted sum, all at once.

import numpy as np

from game import empty_cells


def sigmoid(z):
    """The squash: any number -> 0..1, on every entry."""
    return 1 / (1 + np.exp(-z))


class Network:
    def __init__(self, sizes, seed):
        # Random, not 0: if every hidden neuron started the same, they'd get the same nudge
        # forever and stay copies of each other.
        rng = np.random.default_rng(seed)
        self.sizes = sizes
        self.weights = [rng.standard_normal((n_out, n_in)) for n_in, n_out in zip(sizes, sizes[1:])]
        self.biases = [rng.standard_normal(n_out) for n_out in sizes[1:]]

    def feedforward(self, a):
        for W, b in zip(self.weights, self.biases):
            a = sigmoid(W @ a + b)
        return a

    def evaluate(self, examples):
        """Average loss ½ Σ (a2 - y)², and how often its move (the brightest empty cell)
        is one of the oracle's best moves."""
        loss = right = 0
        for e in examples:
            a = self.feedforward(e.x)
            loss += 0.5 * np.sum((a - e.y) ** 2)
            right += max(empty_cells(e.board), key=lambda cell: a[cell]) in e.best
        return loss / len(examples), right / len(examples)

    def nudge(self, nabla_w, nabla_b, step):
        """w <- w - step · slope, for every weight and bias."""
        self.weights = [W - step * dW for W, dW in zip(self.weights, nabla_w)]
        self.biases = [b - step * db for b, db in zip(self.biases, nabla_b)]

    # ---- BACKPROP: the black box. Safe to skip. ----
    #
    # For a batch: "if I nudged this weight up a little, would the loss go up or down, and
    # by how much?" That's the slope, for every weight and bias, summed over the batch, in
    # the same shape as self.weights and self.biases.
    #
    # If you do open it: it's the even/odd nudge, run backwards, one layer at a time.
    #   output blame  = miss × how much the output could still move
    #   earlier blame = Σ (later blame × the weight connecting them) × how much it could move
    #   slope         = blame × the input that came in          (the old "miss × switch")

    def backprop(self, batch):
        nabla_w = [np.zeros_like(W) for W in self.weights]
        nabla_b = [np.zeros_like(b) for b in self.biases]

        for e in batch:
            activations = [e.x]                                  # forward, keeping every layer
            for W, b in zip(self.weights, self.biases):
                activations.append(sigmoid(W @ activations[-1] + b))

            a = activations[-1]
            blame = (a - e.y) * a * (1 - a)
            for l in reversed(range(len(self.weights))):         # backward, last layer first
                a_in = activations[l]
                nabla_b[l] += blame
                nabla_w[l] += np.outer(blame, a_in)
                blame = (self.weights[l].T @ blame) * a_in * (1 - a_in)

        return nabla_w, nabla_b
