import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from pysudoku.cli import main


ROOT = Path(__file__).resolve().parents[1]


class TestPlayCommand(unittest.TestCase):
    def test_play_command_starts_game_and_quits_cleanly(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["quit"]), redirect_stdout(output):
            result = main(["play", "--file", str(ROOT / "data" / "puzzle.txt")])
        self.assertEqual(result, 0)
        self.assertIn("Board Map", output.getvalue())
        self.assertIn("Working Board", output.getvalue())
        self.assertIn("Game ended.", output.getvalue())
        self.assertIn("Time elapsed:", output.getvalue())

    def test_play_rejects_unsolvable_puzzle_before_starting(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = main(["play", "--file", str(ROOT / "data" / "unsolvable.txt")])
        self.assertEqual(result, 1)
        self.assertIn("Invalid puzzle", output.getvalue())
        self.assertNotIn("Board Map", output.getvalue())

    def test_play_wins_immediately_for_a_solved_puzzle(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = main(["play", "--file", str(ROOT / "data" / "solution.txt")])
        self.assertEqual(result, 0)
        self.assertIn("Congratulations!", output.getvalue())
        self.assertIn("Completion time:", output.getvalue())


if __name__ == "__main__":
    unittest.main()
