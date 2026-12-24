"""A Nonogram (picross) solver - built from scratch - repeatedly
narrows down every row and column to the set of fillings still
consistent with both its own clue and whatever cells the other
direction has already pinned down, falling back to backtracking
only where that propagation alone can't finish the job.

## Generating a line's possible fillings

Given a clue like `(2, 1)` and a line length, every way to place
blocks of those lengths in order, separated by at least one gap, is
a candidate filling. This is generated once per line and then
narrowed down as the grid fills in - it never needs to be
regenerated, only filtered.

## Why propagation alone usually finishes the puzzle

Whenever every remaining candidate for a row agrees on what a
particular cell must be, that cell is settled - and settling it
immediately shrinks the candidate lists for whichever column
crosses it, which can in turn settle more cells in that column.
Repeating this cross-propagation between rows and columns until
nothing new is settled solves most real nonograms outright, since
each clue set is usually specific enough to interact meaningfully
with the perpendicular clues.

## Why backtracking is still needed sometimes

Some nonograms have more than one cell left undetermined even
after propagation reaches a fixpoint - typically because multiple
candidate fillings remain mutually consistent with everything known
so far, with no further forced deduction available. For those, the
solver picks one such cell, guesses a value, and recurses: if that
guess leads to a contradiction (some row or column candidate list
empties out), it backtracks and tries the other value.
"""

from __future__ import annotations

__all__ = ["line_possibilities", "solve"]


def line_possibilities(clue, length):
    """Returns every tuple of `0`/`1` of the given `length` that
    satisfies `clue` (a tuple of block lengths, in order, each
    separated by at least one `0`)."""
    if not clue or clue == (0,):
        return [tuple([0] * length)]

    results = []

    def place(block_index, position, current):
        if block_index == len(clue):
            results.append(tuple(current + [0] * (length - len(current))))
            return

        block_length = clue[block_index]
        remaining_blocks = clue[block_index + 1:]
        min_remaining = sum(remaining_blocks) + len(remaining_blocks)

        for start in range(position, length - block_length - min_remaining + 1):
            gap = start - position
            filled = current + [0] * gap + [1] * block_length
            next_position = start + block_length
            if block_index + 1 < len(clue):
                filled_with_gap = filled + [0]
                place(block_index + 1, next_position + 1, filled_with_gap)
            else:
                place(block_index + 1, next_position, filled)

    place(0, 0, [])
    return results


def _filter_and_settle(candidates, grid_line):
    """Filters `candidates` against the known values in
    `grid_line` (each `0`, `1` or `None`), then returns the filtered
    candidates and an updated line with any cell every remaining
    candidate agrees on now settled."""
    filtered = [
        cand for cand in candidates
        if all(grid_line[i] is None or grid_line[i] == cand[i] for i in range(len(grid_line)))
    ]
    if not filtered:
        return None, None

    new_line = list(grid_line)
    for i in range(len(grid_line)):
        if new_line[i] is None:
            values = {cand[i] for cand in filtered}
            if len(values) == 1:
                new_line[i] = values.pop()

    return filtered, new_line


def _propagate(grid, row_candidates, col_candidates, rows, cols):
    changed = True
    while changed:
        changed = False

        for r in range(rows):
            row_line = [grid[r][c] for c in range(cols)]
            filtered, new_line = _filter_and_settle(row_candidates[r], row_line)
            if filtered is None:
                return None, None, None
            row_candidates[r] = filtered
            if new_line != row_line:
                for c in range(cols):
                    grid[r][c] = new_line[c]
                changed = True

        for c in range(cols):
            col_line = [grid[r][c] for r in range(rows)]
            filtered, new_line = _filter_and_settle(col_candidates[c], col_line)
            if filtered is None:
                return None, None, None
            col_candidates[c] = filtered
            if new_line != col_line:
                for r in range(rows):
                    grid[r][c] = new_line[r]
                changed = True

    return grid, row_candidates, col_candidates


def solve(row_clues, col_clues):
    """Returns the solved grid (list of lists of `0`/`1`), or
    `None` if the clues are unsatisfiable."""
    rows, cols = len(row_clues), len(col_clues)
    row_candidates = [line_possibilities(clue, cols) for clue in row_clues]
    col_candidates = [line_possibilities(clue, rows) for clue in col_clues]
    grid = [[None] * cols for _ in range(rows)]

    return _solve_from(grid, row_candidates, col_candidates, rows, cols)


def _solve_from(grid, row_candidates, col_candidates, rows, cols):
    grid, row_candidates, col_candidates = _propagate(grid, row_candidates, col_candidates, rows, cols)
    if grid is None:
        return None

    if all(grid[r][c] is not None for r in range(rows) for c in range(cols)):
        return grid

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] is None:
                for guess in (0, 1):
                    guessed_grid = [row[:] for row in grid]
                    guessed_grid[r][c] = guess
                    guessed_row_candidates = [list(cands) for cands in row_candidates]
                    guessed_col_candidates = [list(cands) for cands in col_candidates]
                    result = _solve_from(guessed_grid, guessed_row_candidates, guessed_col_candidates, rows, cols)
                    if result is not None:
                        return result
                return None

    return None
