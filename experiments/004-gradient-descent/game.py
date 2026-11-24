# THE GAME: the rules, the answer key, and the data.
#
# A board is a string of 9 characters, 'X', 'O' or '.', read left to right, top to bottom:
#
#   0 1 2        'XX..O....'  is   X X .
#   3 4 5                          . O .
#   6 7 8                          . . .
#
# The network never sees X or O. It sees the board from the side of whoever is moving:
# each cell gets 3 switches (mine, theirs, empty) and exactly one is on. That's 27
# switches, 9 of them on. The network only answers "where should *I* play?"; the rules
# already know whether "I" is X or O.

import random
from functools import cache

import numpy as np

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
         (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
         (0, 4, 8), (2, 4, 6)]              # diagonals

SWITCH_COUNT = 27
CELLS = 9


# ---- the rules ----

def to_move(board):
    """X moves first, then they alternate, so equal counts means it's X's turn."""
    return 'X' if board.count('X') == board.count('O') else 'O'


def winner(board):
    for a, b, c in LINES:
        if board[a] != '.' and board[a] == board[b] == board[c]:
            return board[a]
    return None


def is_over(board):
    return winner(board) is not None or '.' not in board


def empty_cells(board):
    return [cell for cell in range(CELLS) if board[cell] == '.']


def play(board, cell):
    """The board after the player to move puts their mark on `cell`."""
    return board[:cell] + to_move(board) + board[cell + 1:]


def switches_for(board):
    """A board -> its 27 switches, from the side of the player to move.

    Switches 0..8 are "mine on cell 0..8", 9..17 "theirs", 18..26 "empty".
    """
    mine = to_move(board)
    switches = [0] * SWITCH_COUNT
    for cell, mark in enumerate(board):
        block = 2 if mark == '.' else 0 if mark == mine else 1
        switches[block * CELLS + cell] = 1
    return switches


# ---- the oracle: minimax, a perfect player ----

@cache
def value(board):
    """The best outcome the player to move can force: +1 win, 0 draw, -1 loss."""
    if winner(board):
        return -1   # the previous move won, so the player to move has lost
    if is_over(board):
        return 0    # full board, no winner
    return max(-value(play(board, cell)) for cell in empty_cells(board))


def best_moves(board):
    """Every move that keeps the best outcome. Often more than one counts as perfect."""
    outcomes = {cell: -value(play(board, cell)) for cell in empty_cells(board)}
    best = max(outcomes.values())
    return [cell for cell, outcome in outcomes.items() if outcome == best]


# ---- the data ----
#
# One example is a pair (x, y), exactly like Nielsen's handwritten digits:
#
#   X X .
#   . O .     O to move, must block:   x = 27 switches,  y = [0, 0, 1, 0, 0, 0, 0, 0, 0]
#   . . .
#
# When several moves are equally good, the 1 is split between them (two best -> 0.5 each).

class Example:
    def __init__(self, board):
        self.board = board
        self.best = best_moves(board)
        self.x = np.array(switches_for(board), dtype=float)
        self.y = np.array([1 / len(self.best) if cell in self.best else 0 for cell in range(CELLS)])


def make_examples():
    """Walk every game from the empty board; every position where someone moves is one example."""
    found, todo = set(), ['.' * CELLS]
    while todo:
        board = todo.pop()
        if board in found or is_over(board):
            continue
        found.add(board)
        todo += [play(board, cell) for cell in empty_cells(board)]
    return [Example(board) for board in sorted(found)]   # 4,520 of them


def split(examples, test_share, seed):
    """Shuffle, then hold some back. The network never learns from the test set, so it
    checks that it found the game, not memorised the answers."""
    examples = examples[:]
    random.Random(seed).shuffle(examples)
    cut = int(len(examples) * (1 - test_share))
    return examples[:cut], examples[cut:]
