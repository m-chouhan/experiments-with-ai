# /// script
# dependencies = ["numpy"]
# ///
# A SINGLE LAYER: nine neurons, one per cell, each looking at all 27 switches.
#   uv run train_single_layer.py
#
#   output = σ(W x + b)      x = the 27 switches, output = 9 scores, one per cell
#
# The loop: make data -> split -> (backprop, nudge) x many -> test.

import random

from game import CELLS, SWITCH_COUNT, empty_cells, make_examples, split
from network import Network

LEARNING_RATE = 3.0   # η, how big each nudge is (Nielsen's value for digits)
BATCH_SIZE = 10       # how many examples per nudge
EPOCHS = 50           # how many times to go through all the training examples
TEST_SHARE = 0.2      # how much to hold back for the test
SEED = 0


def report(label):
    loss, train_accuracy = network.evaluate(train)
    _, test_accuracy = network.evaluate(test)
    print(f'{label:>9}   loss {loss:.4f}   train {train_accuracy:6.1%}   test {test_accuracy:6.1%}')
    return test_accuracy


def random_player_accuracy(examples, randomness):
    """How often a player picking a random empty cell lands on a best move."""
    picks = [randomness.choice(empty_cells(example.board)) for example in examples]
    hits = [pick in example.best_moves for pick, example in zip(picks, examples)]
    return sum(hits) / len(examples)


# 1. make data: every position -> (inputs: 27 switches, target: 9 scores)
examples = make_examples()

# 2. split: most to learn from, some held back
train, test = split(examples, TEST_SHARE, SEED)

network = Network([SWITCH_COUNT, CELLS], SEED)     # 27 switches in, 9 cells out
randomness = random.Random(SEED)
baseline = random_player_accuracy(test, randomness)
print(f'{len(train)} training positions, {len(test)} test positions, '
      f'{network.parameter_count()} weights and biases')
print(f'baseline: a random empty cell is a best move {baseline:.1%} of the time\n')
report('before')

# 3. repeat: backprop -> nudge
#    Each neuron knows its own miss, so its slope is just miss × switch, like Part 02.
for epoch in range(1, EPOCHS + 1):
    randomness.shuffle(train)
    for start in range(0, len(train), BATCH_SIZE):
        batch = train[start:start + BATCH_SIZE]
        weight_slopes, bias_slopes = network.backprop(batch)
        network.nudge(weight_slopes, bias_slopes, LEARNING_RATE)
    test_accuracy = report(f'epoch {epoch}')

# 4. test: on positions it never learned from, is its move one of the best moves?
print(f'\nfinal test accuracy: {test_accuracy:.1%}   (random: {baseline:.1%})')
