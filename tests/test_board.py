import unittest
from pathlib import Path

from pysudoku.board import Board
from pysudoku.exceptions import InvalidBoardFormatError


ROOT = Path(__file__).resolve().parents[1]


class TestBoard(unittest.TestCase):
    def test_empty_cells(self):
        grid = [
            [5, 3, 0],
            [6, 0, 0],
            [0, 8, 9],
        ]
        board = Board(grid)
        self.assertEqual(board.empty_cells(), [(0, 2), (1, 1), (1, 2), (2, 0)])

    def test_empty_cells_when_no_empty_cells(self):
        grid = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        self.assertEqual(Board(grid).empty_cells(), [])

    def test_compact_dotted_puzzle_matches_sample(self):
        compact = Board.from_file(ROOT / "tests" / "data" / "compact_puzzle.txt")
        sample = Board.from_file(ROOT / "data" / "puzzle.txt")
        self.assertEqual(compact.grid, sample.grid)

    def test_file_with_only_eight_rows_is_rejected(self):
        path = ROOT / "tests" / "data" / "eight_rows.txt"
        with self.assertRaisesRegex(InvalidBoardFormatError, "Expected 9 rows, found 8"):
            Board.from_file(path)

    def test_letter_in_row_is_rejected(self):
        path = ROOT / "tests" / "data" / "invalid_character.txt"
        with self.assertRaisesRegex(InvalidBoardFormatError, "invalid character 'x'"):
            Board.from_file(path)

    def test_parser_accepts_spaces_dividers_comments_and_dots(self):
        text = (
            "# puzzle\n"
            "5 3 0 | 0 7 0 | 0 0 0\n"
            "------+-------+------\n"
            + "\n".join(["0 0 0 0 0 0 0 0 0"] * 8)
        )
        board = Board.from_string(text)
        self.assertEqual(board.get(0, 0), 5)
        self.assertEqual(board.get(0, 2), 0)
        self.assertEqual(len(board.grid), 9)

    def test_conflicts_include_row_and_box(self):
        board = Board.from_file(ROOT / "data" / "puzzle.txt")
        grid = board.grid
        grid[0][3] = 5
        conflicts = Board(grid).find_conflicts()
        self.assertIn("Row 1: number 5 appears in columns 1 and 4.", conflicts)
        self.assertIn("Box 2: number 5 appears at (1, 4) and (2, 6).", conflicts)


if __name__ == "__main__":
    unittest.main()
        