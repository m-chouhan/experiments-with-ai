# 004 · Teach a network tic-tac-toe, with a hidden layer

> [003](../003-how-does-a-model-learn/) taught one neuron odd and even. That neuron can only make one
> straight cut, and "two pieces on the same line" isn't one cut. So this network adds a hidden layer.

## The whole idea, in one line

```
a2 = σ(W2 σ(W1 x + b1) + b2)      x = inputs, a2 = output
```

- `x` (the inputs): the board, as 27 switches (9 cells × mine / theirs / empty), seen from the side of the player to move.
- `σ(W1 x + b1)`: the hidden layer. 18 detectors, each looking at all 27 switches.
- `σ(W2 · + b2)`: the output layer. 9 neurons, one per cell. The move is the brightest empty cell.

The network never decides X or O. It answers "where should I play?", and the rules know whose turn it is.

## Run it

You need [uv](https://docs.astral.sh/uv/). It reads the numpy requirement at the top of `train.py` and
installs it the first time.

```bash
uv run train.py
```

It takes about 3 seconds. The result:

```
3616 training positions, 904 test positions, 675 weights and biases
baseline: a random empty cell is a best move 58.3% of the time

   before   loss 1.2900   train  54.6%   test  56.0%
  epoch 1   loss 0.2261   train  66.5%   test  67.9%
  ...
 epoch 50   loss 0.1028   train  92.9%   test  90.6%
```

It ends by saving the trained weights to `weights.npz`. Then play against it:

```bash
uv run play.py
```

The weights are committed, so `play.py` works without training first. A `.npz` is numpy's
standard zip of named arrays: `np.load("weights.npz")` gives you `W1` (18 × 27), `b1`, `W2` (9 × 18)
and `b2`.

"Test" means positions it never learned from. "Right" means its move is one of minimax's best moves.
The exact number depends on the random starting weights: expect about 89–91%.

## The loop

`train.py` follows these steps:

1. **make data:** every position where someone has to move (4,520), each with its inputs (27 switches) and its target (9 scores).
2. **split:** 80% to learn from, 20% held back.
3. **repeat:** take 10 examples, and `network.backprop` gives a slope for every weight (averaged over the 10). Then `network.nudge` moves each weight with `w ← w − η · slope`.
4. **test:** on the held-back positions, how often is its move a best move?

## Files

```
train.py      the loop above, the knobs, and saving weights.npz: HIDDEN, LEARNING_RATE, BATCH_SIZE, EPOCHS
train_single_layer.py  nine neurons, no hidden layer (27 -> 9): about 68%, stuck from epoch 1
play.py       you against the trained network, in the terminal
weights.npz   the trained 675 weights and biases (seed 0, 90.6% on the test set)
network.py    Nielsen's network.py, with numpy: feedforward, evaluate, nudge, backprop (the black box), save and load
game.py       the rules, board -> 27 switches, the minimax oracle, and every position -> (inputs, target)
LEARNINGS.md  where I got stuck on the way here, what cleared it, and the best links
raw-notes/    screenshots kept for quick reference
```

The even/odd version of this folder (one neuron, sigmoid, gradient descent) is in git history.
