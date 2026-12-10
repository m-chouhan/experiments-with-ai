# /// script
# dependencies = ["numpy"]
# ///
# THE LOOP: make data -> split -> (backprop, nudge) x many -> test.
#   uv run train.py

import random
from pathlib import Path

from game import CELLS, SWITCH_COUNT, empty_cells, make_examples, split
from network import Network

HIDDEN = 18           # how many neurons in the hidden layer
LEARNING_RATE = 3.0   # η, how big each nudge is (Nielsen's value for digits)
BATCH_SIZE = 10       # how many examples per nudge
EPOCHS = 50           # how many times to go through all the training examples
TEST_SHARE = 0.2      # how much to hold back for the test
SEED = 0
WEIGHTS_FILE = Path(__file__).parent / 'weights.npz'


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

network = Network([SWITCH_COUNT, HIDDEN, CELLS], SEED)
randomness = random.Random(SEED)
baseline = random_player_accuracy(test, randomness)
print(f'{len(train)} training positions, {len(test)} test positions, '
      f'{network.parameter_count()} weights and biases')
print(f'baseline: a random empty cell is a best move {baseline:.1%} of the time\n')
report('before')

# 3. repeat: backprop -> nudge
for epoch in range(1, EPOCHS + 1):
    randomness.shuffle(train)
    for start in range(0, len(train), BATCH_SIZE):
        batch = train[start:start + BATCH_SIZE]
        weight_slopes, bias_slopes = network.backprop(batch)       # black box
        network.nudge(weight_slopes, bias_slopes, LEARNING_RATE)
    test_accuracy = report(f'epoch {epoch}')

# 4. test: on positions it never learned from, is its move one of the best moves?
print(f'\nfinal test accuracy: {test_accuracy:.1%}   (random: {baseline:.1%})')

# 5. keep it: play.py loads these, and so can anyone with numpy: np.load('weights.npz')
network.save(WEIGHTS_FILE)
print(f'saved the {network.parameter_count()} weights and biases to {WEIGHTS_FILE.name}')
