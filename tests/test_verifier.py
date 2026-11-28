import unittest
from pathlib import Path

from pysudoku.board import Board
from pysudoku.verifier import Verifier


ROOT = Path(__file__).resolve().parents[1]


class TestVerifier(unittest.TestCase):
    def setUp(self):
        self.puzzle = Board.from_file(ROOT / "data" / "puzzle.txt")
        self.solution = Board.from_file(ROOT / "data" / "solution.txt")

    def test_sample_submission_reports_all_four_problems(self):
        submission = Board.from_file(ROOT / "data" / "player_submission.txt")
        report = Verifier(self.puzzle, submission).verify()
        self.assertEqual(report.status, "INVALID SOLUTION")
        self.assertEqual(len(report.problems), 4)
        self.assertEqual(
            report.problems,
            [
                "Row 9, Column 1: cell is empty.",
                "Row 2: number 8 appears in columns 3 and 9.",
                "Column 3: number 8 appears in rows 2 and 3.",
                "Box 1: number 8 appears at (2, 3) and (3, 3).",
            ],
        )

    def test_correct_solution_is_valid(self):
        report = Verifier(self.puzzle, self.solution).verify()
        self.assertEqual(report.status, "VALID SOLUTION")
        self.assertEqual(report.problems, [])

    def test_empty_non_given_cell_is_incomplete(self):
        grid = self.solution.grid
        grid[0][2] = 0
        report = Verifier(self.puzzle, Board(grid)).verify()
        self.assertEqual(report.status, "INCOMPLETE")
        self.assertEqual(report.problems, ["Row 1, Column 3: cell is empty."])

    def test_changed_given_is_reported_first(self):
        grid = self.solution.grid
        grid[0][0] = 3
        report = Verifier(self.puzzle, Board(grid)).verify()
        self.assertEqual(report.status, "INVALID SOLUTION")
        self.assertEqual(
            report.problems[0],
            "Row 1, Column 1: value 3 overwrites the given number 5.",
        )


if __name__ == "__main__":
    unittest.main()
