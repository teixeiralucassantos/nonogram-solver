# nonogram-solver

A Nonogram (picross) solver - built entirely from scratch -
repeatedly narrows down every row and column to the fillings still
consistent with both its own clue and whatever cells the other
direction has already pinned down, falling back to backtracking
only where propagation alone can't finish.

## Decisions worth knowing

- **Generating a line's possible fillings once**: given a clue and
  a line length, every way to place its blocks in order (separated
  by at least one gap) is generated once and then only ever
  filtered down as the grid fills in.
- **Cross-propagation between rows and columns**: whenever every
  remaining candidate for a row agrees on a cell's value, that cell
  is settled - which immediately shrinks the candidate list for
  whichever column crosses it, often triggering further settled
  cells there too. Repeating to a fixpoint solves most real
  nonograms outright.
- **Backtracking as a fallback, not the main strategy**: some
  nonograms (and some artificially small or ambiguous test cases)
  have cells propagation alone can't determine, because multiple
  candidate fillings remain mutually consistent. The solver guesses
  one such cell's value and recurses, backtracking on contradiction.

## Usage

```python
from nonogram_solver import solve

row_clues = [(1,), (1,), (5,), (1,), (1,)]
col_clues = [(1,), (1,), (5,), (1,), (1,)]
solve(row_clues, col_clues)   # a 5x5 grid of 0/1, or None
```

## Tests

`pytest` (6 tests, including hand-verified line generation and an
ambiguous 2x2 grid solved only via the backtracking fallback) plus
an end-to-end demo: a 5x5 X-pattern picture and clues with no
possible filling.

- `test_a_two_and_one_clue_on_a_five_cell_line_has_exactly_three_placements`
  is a hand-verifiable ground truth - every one of the 3 valid
  placements for clue `(2, 1)` on a 5-cell line, confirmed by
  enumeration rather than trusting the generator's own logic.

## Known limitations

- A clue set with multiple valid grid fillings (ambiguous puzzles,
  which real well-designed nonograms avoid but artificial or very
  small ones don't) returns *some* valid solution, not necessarily
  a unique or "intended" one - there's no way to prefer one over
  another without additional information.
- The backtracking fallback's worst case is exponential in the
  number of undetermined cells after propagation - fine for the
  puzzle sizes this project targets, but a nonogram that resists
  propagation heavily and is also large could be slow to solve.
