# /// script
# dependencies = ["numpy"]
# ///
# PLAY IT: you against the trained network. It loads weights.npz, so run train.py first.
#   uv run play.py
#
# The network's move is the same rule `evaluate` uses: the brightest empty cell.

from pathlib import Path

import numpy as np

from game import (CELLS, empty_cells, is_over, play, switches_for, to_move, winner)
from network import Network

WEIGHTS_FILE = Path(__file__).parent / 'weights.npz'


def show(board, output=None):
    """The board, with the free cells numbered. If we have the network's output, show it too."""
    print()
    for row in range(3):
        cells = [board[row * 3 + col] if board[row * 3 + col] != '.' else str(row * 3 + col)
                 for col in range(3)]
        line = '  ' + ' '.join(cells)
        if output is not None:
            line += '        ' + '  '.join(f'{output[row * 3 + col]:.2f}' for col in range(3))
        print(line)
    print()


def network_move(network, board):
    output = network.feedforward(np.array(switches_for(board), dtype=float))
    move = max(empty_cells(board), key=lambda cell: output[cell])
    return move, output


def ask_cell(board):
    while True:
        answer = input('your move (0-8): ').strip()
        if answer.isdigit() and int(answer) in empty_cells(board):
            return int(answer)
        print('  pick one of the free cells:', empty_cells(board))


def main():
    if not WEIGHTS_FILE.exists():
        raise SystemExit('no weights.npz yet: run `uv run train.py` first')
    network = Network.load(WEIGHTS_FILE)

    mine = input('play X (you go first) or O? [X/O] ').strip().upper() or 'X'
    board = '.' * CELLS
    while not is_over(board):
        if to_move(board) == mine:
            show(board)
            board = play(board, ask_cell(board))
        else:
            move, output = network_move(network, board)
            print(f"network plays {move}   (its 9 numbers are on the right)")
            board = play(board, move)
            show(board, output)

    show(board)
    result = winner(board)
    print('you win!' if result == mine else 'the network wins.' if result else "a draw.")


if __name__ == '__main__':
    main()
