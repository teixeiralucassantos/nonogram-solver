from nonogram_solver import line_possibilities, solve


def _extract_clue(line):
    clue = []
    run = 0
    for value in line:
        if value == 1:
            run += 1
        else:
            if run:
                clue.append(run)
            run = 0
    if run:
        clue.append(run)
    return tuple(clue) if clue else (0,)


def _validate(grid, row_clues, col_clues):
    if grid is None:
        return False
    rows, cols = len(grid), len(grid[0])
    for r in range(rows):
        if _extract_clue(grid[r]) != row_clues[r]:
            return False
    for c in range(cols):
        column = [grid[r][c] for r in range(rows)]
        if _extract_clue(column) != col_clues[c]:
            return False
    return True


class TestLinePossibilities:
    def test_a_two_and_one_clue_on_a_five_cell_line_has_exactly_three_placements(self):
        possibilities = line_possibilities((2, 1), 5)
        expected = {
            (1, 1, 0, 1, 0),
            (1, 1, 0, 0, 1),
            (0, 1, 1, 0, 1),
        }
        assert set(possibilities) == expected

    def test_a_fully_filled_clue_has_exactly_one_placement(self):
        assert line_possibilities((3,), 3) == [(1, 1, 1)]

    def test_an_empty_clue_is_all_zeros(self):
        assert line_possibilities((0,), 3) == [(0, 0, 0)]


class TestBasicSolving:
    def test_a_plus_sign_picture_is_solved_by_propagation_alone(self):
        row_clues = [(1,), (1,), (5,), (1,), (1,)]
        col_clues = [(1,), (1,), (5,), (1,), (1,)]
        grid = solve(row_clues, col_clues)
        assert _validate(grid, row_clues, col_clues)

    def test_an_ambiguous_grid_is_solved_via_the_backtracking_fallback(self):
        """A 2x2 grid where each row and column wants exactly one
        filled cell has more than one consistent filling, so
        propagation alone cannot settle every cell - the
        backtracking fallback must find a valid one."""
        row_clues = [(1,), (1,)]
        col_clues = [(1,), (1,)]
        grid = solve(row_clues, col_clues)
        assert _validate(grid, row_clues, col_clues)


class TestUnsolvablePuzzles:
    def test_mismatched_row_and_column_totals_are_unsolvable(self):
        assert solve([(5,)], [(1,)]) is None
