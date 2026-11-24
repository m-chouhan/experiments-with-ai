# /// script
# dependencies = ["numpy"]
# ///
# THE LOOP: make data -> split -> (backprop, nudge) x many -> test.
#   uv run train.py

import random

from game import CELLS, SWITCH_COUNT, empty_cells, make_examples, split
from network import Network

HIDDEN = 18           # how many neurons in the hidden layer
LEARNING_RATE = 3.0   # how big each nudge is (Nielsen's value for digits)
BATCH_SIZE = 10       # how many examples per nudge
EPOCHS = 30           # how many times to go through all the training examples
TEST_SHARE = 0.2      # how much to hold back for the test
SEED = 0


def report(label):
    loss, train_accuracy = net.evaluate(train)
    _, test_accuracy = net.evaluate(test)
    print(f'{label:>9}   loss {loss:.4f}   train {train_accuracy:6.1%}   test {test_accuracy:6.1%}')
    return test_accuracy


# 1. make data: every position -> (x: 27 switches, y: 9 targets)
examples = make_examples()

# 2. split: most to learn from, some held back
train, test = split(examples, TEST_SHARE, SEED)

net = Network([SWITCH_COUNT, HIDDEN, CELLS], SEED)
rng = random.Random(SEED)
baseline = sum(rng.choice(empty_cells(e.board)) in e.best for e in test) / len(test)
print(f'{len(train)} training positions, {len(test)} test positions, '
      f'{sum(a * b + b for a, b in zip(net.sizes, net.sizes[1:]))} weights and biases')
print(f'baseline: a random empty cell is a best move {baseline:.1%} of the time\n')
report('before')

# 3. repeat: backprop -> nudge
for epoch in range(1, EPOCHS + 1):
    rng.shuffle(train)
    for start in range(0, len(train), BATCH_SIZE):
        batch = train[start:start + BATCH_SIZE]
        nabla_w, nabla_b = net.backprop(batch)                    # black box: a slope for every weight
        net.nudge(nabla_w, nabla_b, LEARNING_RATE / len(batch))   # w <- w - η · slope
    test_accuracy = report(f'epoch {epoch}')

# 4. test: on positions it never learned from, is its move one of the best moves?
print(f'\nfinal test accuracy: {test_accuracy:.1%}   (random: {baseline:.1%})')
