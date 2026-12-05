// The fixed position suite, shared by eval.ts and symmetry.ts.

import type { Game, Mark } from './game.ts';

// A live position: a 9-char board ('X' / 'O' / '.') and whose turn it is.
export const position = (cells: string, turn: Mark): Game => ({
    board: [...cells].map((c) => (c === 'X' || c === 'O' ? c : null)),
    turn, winner: null, over: false,
});

// Twelve positions, X to move, generated and vetted so each is discriminating:
// its optimal set is a strict subset of the legal moves.
export const POSITIONS = [
    position('X.OXOO.X.', 'X'),
    position('XOXX.O..O', 'X'),
    position('OX.OX....', 'X'),
    position('XX..O..O.', 'X'),
    position('...OO.XX.', 'X'),
    position('O...O.XX.', 'X'),
    position('..XO.O..X', 'X'),
    position('X....XO.O', 'X'),
    position('.X.XO..O.', 'X'),
    position('XXOO.....', 'X'),
    position('OXX....O.', 'X'),
    position('O....X...', 'X'),
];
