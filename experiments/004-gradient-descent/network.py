# THE NETWORK: Nielsen's network.py, with numpy doing the maths.
#
#   a1 = σ(W1 x  + b1)      the hidden layer: each neuron looks at all 27 switches
#   a2 = σ(W2 a1 + b2)      the output layer: 9 cells, each looks at every hidden neuron
#
# Or in one line:  a2 = σ(W2 σ(W1 x + b1) + b2)     (x = the inputs, a2 = the output)
#
# layer_sizes = [27, 18, 9] gives self.weights = [W1, W2] and self.biases = [b1, b2].
# W1 is 18 × 27: row j is hidden neuron j's 27 weights. W2 is 9 × 18.
# In numpy, W @ a is "W times a": every row's weighted sum, all at once.

import numpy as np

from game import empty_cells


def sigmoid(z):
    """The squash: any number -> 0..1, on every entry."""
    return 1 / (1 + np.exp(-z))


class Network:
    def __init__(self, layer_sizes, seed):
        # Random, not 0: if every hidden neuron started the same, they'd get the same nudge
        # forever and stay copies of each other.
        random_numbers = np.random.default_rng(seed)
        self.weights = []
        self.biases = []
        for layer in range(1, len(layer_sizes)):     # every layer except the input
            inputs = layer_sizes[layer - 1]          # numbers coming in from the layer before
            neurons = layer_sizes[layer]             # neurons in this layer
            self.weights.append(random_numbers.standard_normal((neurons, inputs)))
            self.biases.append(random_numbers.standard_normal(neurons))

    # ---- save / load: a .npz is a zip of plain numpy arrays, np.load("weights.npz") opens it ----

    def save(self, path):
        arrays = {}
        for layer, (W, b) in enumerate(zip(self.weights, self.biases), start=1):
            arrays[f'W{layer}'] = W
            arrays[f'b{layer}'] = b
        np.savez(path, **arrays)

    @classmethod
    def load(cls, path):
        saved = np.load(path)
        layers = len(saved.files) // 2
        weights = [saved[f'W{layer}'] for layer in range(1, layers + 1)]
        biases = [saved[f'b{layer}'] for layer in range(1, layers + 1)]
        network = cls([weights[0].shape[1]] + [W.shape[0] for W in weights], seed=0)
        network.weights, network.biases = weights, biases
        return network

    def parameter_count(self):
        return sum(W.size + b.size for W, b in zip(self.weights, self.biases))

    def feedforward(self, inputs):
        activation = inputs
        for W, b in zip(self.weights, self.biases):
            activation = sigmoid(W @ activation + b)
        return activation

    def evaluate(self, examples):
        """Average loss ½ Σ (output - target)², and how often its move
        is one of the oracle's best moves."""
        total_loss = correct = 0
        for example in examples:
            output = self.feedforward(example.inputs)
            total_loss += 0.5 * np.sum((output - example.target) ** 2)
            move = max(empty_cells(example.board), key=lambda cell: output[cell])
            correct += move in example.best_moves
        return total_loss / len(examples), correct / len(examples)

    def nudge(self, weight_slopes, bias_slopes, learning_rate):
        """w <- w - η · slope, for every weight and bias."""
        for layer in range(len(self.weights)):
            self.weights[layer] -= learning_rate * weight_slopes[layer]    # W <- W - η · slope
            self.biases[layer] -= learning_rate * bias_slopes[layer]       # b <- b - η · slope

    # ---- BACKPROP: the black box. Safe to skip. ----
    #
    # For a batch: "if I nudged this weight up a little, would the loss go up or down, and
    # by how much?" That's the slope, for every weight and bias, averaged over the batch, in
    # the same shape as self.weights and self.biases.
    #
    # If you do open it: it's the even/odd nudge, run backwards, one layer at a time.
    #   output blame  = miss × how much the output could still move
    #   earlier blame = Σ (later blame × the weight connecting them) × how much it could move
    #   slope         = blame × the input that came in          (the old "miss × switch")

    def backprop(self, batch):
        weight_slopes = [np.zeros_like(W) for W in self.weights]
        bias_slopes = [np.zeros_like(b) for b in self.biases]

        for example in batch:
            activations = [example.inputs]                  # forward, keeping every layer
            for W, b in zip(self.weights, self.biases):
                activations.append(sigmoid(W @ activations[-1] + b))

            output = activations[-1]
            blame = (output - example.target) * output * (1 - output)
            for layer in reversed(range(len(self.weights))):     # backward, last layer first
                layer_input = activations[layer]
                bias_slopes[layer] += blame
                weight_slopes[layer] += np.outer(blame, layer_input)
                blame = (self.weights[layer].T @ blame) * layer_input * (1 - layer_input)

        weight_slopes = [slope / len(batch) for slope in weight_slopes]
        bias_slopes = [slope / len(batch) for slope in bias_slopes]
        return weight_slopes, bias_slopes
