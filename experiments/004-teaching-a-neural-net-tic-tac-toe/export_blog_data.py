# /// script
# dependencies = ["numpy"]
# ///
# THE BLOG'S NUMBERS: everything the post's widgets show, written to data/*.json.
#   uv run export_blog_data.py
#
# The portfolio's `npm run sync` copies these into the post, so the page never recomputes them.
#
#   training-curves.json   accuracy every epoch, for both nets (the same loops as the two train scripts)
#   one-layer-net.json     the nine neurons after 50 epochs, to play against
#   final-net.json         weights.npz (the 27 -> 18 -> 9 net), to play against and draw

import json
import random
from pathlib import Path

import numpy as np

from game import CELLS, SWITCH_COUNT, empty_cells, make_examples, split
from network import Network

HERE = Path(__file__).parent
OUT = HERE / 'data'


def rounded(array, digits=4):
    return np.round(np.asarray(array, dtype=float), digits).tolist()


def train_and_record(layer_sizes):
    """train.py's loop (seed 0, η = 3.0, batches of 10, 50 epochs), recording every epoch."""
    train, test = split(make_examples(), 0.2, 0)
    network = Network(layer_sizes, 0)
    randomness = random.Random(0)
    # drawn for both nets, like the train scripts: it moves `randomness` on before the first shuffle
    picks = [randomness.choice(empty_cells(example.board)) for example in test]
    baseline = sum(pick in example.best_moves for pick, example in zip(picks, test)) / len(test)
    rows = []

    def record(epoch):
        _, train_accuracy = network.evaluate(train)
        _, test_accuracy = network.evaluate(test)
        # 8 digits, so the page's one-decimal percentages round the same way as train.py's
        rows.append({'epoch': epoch, 'train': round(train_accuracy, 8), 'test': round(test_accuracy, 8)})

    record(0)
    for epoch in range(1, 51):
        randomness.shuffle(train)
        for start in range(0, len(train), 10):
            weight_slopes, bias_slopes = network.backprop(train[start:start + 10])
            network.nudge(weight_slopes, bias_slopes, 3.0)
        record(epoch)
    return network, baseline, rows


def main():
    OUT.mkdir(exist_ok=True)
    one_layer, baseline, one_rows = train_and_record([SWITCH_COUNT, CELLS])
    hidden, _, hidden_rows = train_and_record([SWITCH_COUNT, 18, CELLS])
    final = Network.load(HERE / 'weights.npz')
    assert all(np.allclose(a, b) for a, b in zip(hidden.weights + hidden.biases, final.weights + final.biases)), \
        'the curves and weights.npz are different nets: did train.py change?'

    files = {
        'training-curves.json': {'baseline': round(baseline, 8), 'oneLayer': one_rows, 'hidden': hidden_rows},
        'one-layer-net.json': {'W': rounded(one_layer.weights[0]), 'b': rounded(one_layer.biases[0])},
        'final-net.json': {'W1': rounded(final.weights[0]), 'b1': rounded(final.biases[0]),
                           'W2': rounded(final.weights[1]), 'b2': rounded(final.biases[1])},
    }
    for name, content in files.items():
        (OUT / name).write_text(json.dumps(content, ensure_ascii=False, separators=(',', ':')) + '\n')
        print(f'wrote data/{name}')


if __name__ == '__main__':
    main()
