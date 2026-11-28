import time
import unittest
from pathlib import Path

from pysudoku.board import Board
from pysudoku.exceptions import InvalidBoardError
from pysudoku.solver import Solver


ROOT = Path(__file__).resolve().parents[1]


class TestSolver(unittest.TestCase):
    def test_sample_has_unique_solution_and_expected_grid(self):
        puzzle = Board.from_file(ROOT / "data" / "puzzle.txt")
        solver = Solver(puzzle)
        self.assertEqual(solver.count_solutions(), 1)
        solution = solver.solve()
        self.assertIsNotNone(solution)
        expected = Board.from_file(ROOT / "data" / "solution.txt")
        self.assertEqual(solution.grid, expected.grid)

    def test_puzzle_with_two_removed_clues_has_multiple_solutions(self):
        puzzle = Board.from_file(ROOT / "data" / "multiple_solutions.txt")
        self.assertEqual(Solver(puzzle).count_solutions(), 2)

    def test_valid_but_unsolvable_board_has_no_solutions(self):
        puzzle = Board.from_file(ROOT / "data" / "unsolvable.txt")
        self.assertEqual(puzzle.find_conflicts(), [])
        solver = Solver(puzzle)
        self.assertEqual(solver.count_solutions(), 0)
        self.assertIsNone(solver.solve())

    def test_invalid_starting_board_is_refused(self):
        puzzle = Board.from_file(ROOT / "data" / "puzzle.txt")
        grid = puzzle.grid
        grid[0][3] = 5
        with self.assertRaises(InvalidBoardError) as context:
            Solver(Board(grid)).solve()
        self.assertIn("Row 1: number 5", context.exception.conflicts[0])
        self.assertTrue(
            any(
                conflict.startswith("Box 2: number 5")
                for conflict in context.exception.conflicts
            )
        )

    def test_empty_board_counts_two_solutions_quickly(self):
        empty = Board([[0] * 9 for _ in range(9)])
        start = time.perf_counter()
        self.assertEqual(Solver(empty).count_solutions(limit=2), 2)
        self.assertLess(time.perf_counter() - start, 1.0)

    def test_solving_does_not_change_original_board(self):
        puzzle = Board.from_file(ROOT / "data" / "puzzle.txt")
        original = puzzle.grid
        solution = Solver(puzzle).solve()
        self.assertIsNotNone(solution)
        self.assertEqual(puzzle.grid, original)
        self.assertGreater(len(puzzle.empty_cells()), 0)
        self.assertTrue(solution.is_given(0, 0))
        self.assertFalse(solution.is_given(0, 2))

    def test_count_limit_must_be_positive(self):
        puzzle = Board.from_file(ROOT / "data" / "puzzle.txt")
        with self.assertRaises(ValueError):
            Solver(puzzle).count_solutions(limit=0)


if __name__ == "__main__":
    unittest.main()
