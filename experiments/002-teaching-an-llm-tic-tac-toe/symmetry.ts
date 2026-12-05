// Symmetry experiment: is the model's weakness about *planning*, or about
// *reading the board*? Every position has 8 strategically identical versions
// (4 rotations × optional mirror). The game doesn't change, only where the
// lines land in the prompt: a row is 3 adjacent cells, a column is spread out.
// If the model really sees the grid, its optimal-rate holds across all 8. If
// it's reading a flat sequence, it should slip when rows turn into columns.

import { writeFileSync } from 'node:fs';
import { askModel } from './llm.ts';
import { bestMoves, grade } from './minimax.ts';
import { LINES, legalMoves, type Game } from './game.ts';
import { POSITIONS } from './positions.ts';

try { process.loadEnvFile(); } catch { /* key may already be in the env */ }

const MODEL = 'gemini-3.5-flash-lite';

// Per orientation. 12 positions × 8 orientations × 3 trials = 288 calls (~25
// min). With 3 trials one answer moves a cell's rate by 33%, so read single
// cells as noise and trust the averages; raise this if you have the quota.
const TRIALS = 3;

// Gemini's free tier allows ~15 requests/minute.
const DELAY_MS = 4500;
const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

// Each transform says, for a cell (row, col) of the NEW board, which (row, col)
// of the original board it came from.
const TRANSFORMS: Record<string, (r: number, c: number) => [number, number]> = {
    'identity':       (r, c) => [r, c],
    'rotate 90':      (r, c) => [2 - c, r],
    'rotate 180':     (r, c) => [2 - r, 2 - c],
    'rotate 270':     (r, c) => [c, 2 - r],
    'mirror L-R':     (r, c) => [r, 2 - c],
    'mirror T-B':     (r, c) => [2 - r, c],
    'transpose':      (r, c) => [c, r],
    'anti-transpose': (r, c) => [2 - c, 2 - r],
};

// source[i] = the original cell that lands on cell i. It also maps a move made
// on the transformed board back to the original's coordinates.
const sourceCells = (t: (r: number, c: number) => [number, number]): number[] =>
    Array.from({ length: 9 }, (_, i) => {
        const [r, c] = t(Math.floor(i / 3), i % 3);
        return 3 * r + c;
    });

const transformed = (game: Game, source: number[]): Game =>
    ({ ...game, board: source.map((from) => game.board[from]) });

// The lines that matter right now: two of one mark plus an empty cell, a win
// to take or a threat to block. Labelled by the type of line they lie on, so
// we can ask "does it do worse when the key line is a column?"
const lineType = (line: readonly number[]): string => {
    const i = LINES.indexOf(line as typeof LINES[number]);
    return i < 3 ? 'row' : i < 6 ? 'column' : 'diagonal';
};

const keyLines = (game: Game): string => {
    const types = new Set(LINES
        .filter((line) => {
            const held = line.map((cell) => game.board[cell]).filter((m) => m !== null);
            return held.length === 2 && held[0] === held[1];
        })
        .map(lineType));
    return types.size === 0 ? 'none' : [...types].sort().join(' + ');
};

const pct = (x: number): string => `${Math.round(100 * x)}%`;
const sameSet = (a: number[], b: number[]) => a.length === b.length && a.every((x) => b.includes(x));

interface Trial { position: number; orientation: string; keyLines: string; cell: number | null; originalCell: number | null; result: string; }

const run = async () => {
    const orientations = Object.entries(TRANSFORMS).map(([name, t]) => ({ name, source: sourceCells(t) }));

    // Sanity check before spending any API calls: a symmetry must carry the
    // optimal-move SET along with it. If this fails, the transforms are wrong.
    for (const game of POSITIONS) {
        for (const { name, source } of orientations) {
            const mappedBack = bestMoves(transformed(game, source)).map((cell) => source[cell]);
            if (!sameSet(mappedBack, bestMoves(game))) throw new Error(`transform "${name}" doesn't preserve optimal moves`);
        }
    }

    const total = POSITIONS.length * orientations.length * TRIALS;
    console.log(`${POSITIONS.length} positions × ${orientations.length} orientations × ${TRIALS} trials = ${total} calls (~${Math.ceil(total * DELAY_MS / 60_000)} min)`);

    const trials: Trial[] = [];
    let n = 0;
    for (const [p, original] of POSITIONS.entries()) {
        console.log(`\n#${p + 1}  ${original.board.map((m) => m ?? '.').join('')}   optimal {${bestMoves(original).join(', ')}}`);

        for (const { name, source } of orientations) {
            const game = transformed(original, source);
            const lines = keyLines(game);
            const played: string[] = [];
            for (let trial = 1; trial <= TRIALS; trial++) {
                n++;
                try {
                    const { output } = await askModel(MODEL, game);
                    const result = grade(game, output.cell);
                    // Map back so answers from different orientations are comparable.
                    // A different cell isn't inconsistency if it's also optimal; the
                    // grade, not the cell, is what we compare.
                    const originalCell = source[output.cell] ?? null;
                    trials.push({ position: p + 1, orientation: name, keyLines: lines, cell: output.cell, originalCell, result });
                    played.push(`${originalCell}${result === 'optimal' ? '✓' : result === 'illegal' ? '!' : '✗'}`);
                } catch (error) {
                    // A failed call is missing data, not a wrong answer, so it's left out of the rates.
                    played.push('—');
                    console.log(`    call failed (${(error as Error).message})`);
                }
                await sleep(DELAY_MS);
            }
            console.log(`  ${name.padEnd(15)} ${lines.padEnd(18)} played (original coords): ${played.join(' ')}   [${n}/${total}]`);
        }
    }

    // Optimal-rate within each group, with n so tiny groups are easy to spot.
    const summarise = (title: string, key: (t: Trial) => string) => {
        console.log(`\n${title}`);
        const groups = Map.groupBy(trials, key);
        for (const [label, ts] of [...groups].sort(([a], [b]) => a.localeCompare(b))) {
            const optimal = ts.filter((t) => t.result === 'optimal').length;
            console.log(`  ${label.padEnd(18)} ${pct(optimal / ts.length).padStart(4)}   (${optimal}/${ts.length})`);
        }
    };

    summarise('optimal-rate by orientation (same positions, just turned):', (t) => t.orientation);
    summarise('optimal-rate by key line type (row vs column is the grid test):', (t) => t.keyLines);

    // Per position: does the rate swing between orientations? A big spread on a
    // position means the model's answer depends on the layout, not the game.
    console.log('\nper position, optimal-rate in each orientation:');
    console.log(`  ${''.padEnd(4)} ${orientations.map((o) => o.name.slice(0, 6).padStart(7)).join('')}`);
    for (let p = 1; p <= POSITIONS.length; p++) {
        const row = orientations.map(({ name }) => {
            const ts = trials.filter((t) => t.position === p && t.orientation === name);
            return (ts.length ? pct(ts.filter((t) => t.result === 'optimal').length / ts.length) : '—').padStart(7);
        });
        console.log(`  #${String(p).padEnd(3)} ${row.join('')}`);
    }

    // Raw trials too, so the blog (or a later analysis) can slice it differently.
    const random = POSITIONS.map((g) => bestMoves(g).length / legalMoves(g).length);
    writeFileSync(new URL('./data/symmetry-results.json', import.meta.url), JSON.stringify({
        _source: 'Symmetry experiment (symmetry.ts): each eval position in all 8 rotations/reflections.',
        model: MODEL, trials: TRIALS, randomOptimalRateByPosition: random, results: trials,
    }, null, 2));
    console.log('\nraw trials written to data/symmetry-results.json');
};

run();
