import unittest
from pathlib import Path

from pysudoku.board import Board
from pysudoku.exceptions import InvalidBoardError
from pysudoku.game import Game
from pysudoku.solver import Solver


ROOT = Path(__file__).resolve().parents[1]


class TestGame(unittest.TestCase):
    def setUp(self):
        self.puzzle = Board.from_file(ROOT / "data" / "puzzle.txt")
        self.messages = []
        self.game = Game(self.puzzle, output_fn=self.messages.append)

    def test_valid_move_and_given_cell_protection(self):
        self.assertTrue(self.game.make_move(0, 2, 4))
        self.assertEqual(self.game.board.get(0, 2), 4)
        self.assertFalse(self.game.make_move(0, 0, 4))
        self.assertEqual(self.game.board.get(0, 0), 5)
        self.assertFalse(self.game.make_move(-1, 0, 1))
        self.assertFalse(self.game.erase(9, 0))

    def test_row_column_and_box_conflicts_are_rejected(self):
        self.assertFalse(self.game.make_move(0, 2, 5))
        self.assertTrue(any("Row 1" in message for message in self.messages))
        self.messages.clear()
        self.assertFalse(self.game.make_move(0, 2, 8))
        self.assertTrue(any("Column 3" in message for message in self.messages))
        self.messages.clear()
        self.assertFalse(self.game.make_move(0, 2, 9))
        self.assertTrue(any("Box 1" in message for message in self.messages))
        self.assertEqual(self.game.board.get(0, 2), 0)

    def test_overwrite_requires_confirmation_and_can_be_undone(self):
        self.assertTrue(self.game.make_move(0, 2, 4))
        self.assertFalse(self.game.make_move(0, 2, 1))
        self.assertEqual(self.game.board.get(0, 2), 4)
        self.assertTrue(self.game.make_move(0, 2, 1, replace=True))
        self.assertTrue(self.game.undo())
        self.assertEqual(self.game.board.get(0, 2), 4)

    def test_undo_after_normal_move_restores_empty_cell(self):
        self.assertTrue(self.game.make_move(0, 2, 4))
        self.assertTrue(self.game.undo())
        self.assertEqual(self.game.board.get(0, 2), 0)

    def test_erase_and_given_cell_protection(self):
        self.game.make_move(0, 2, 4)
        self.assertTrue(self.game.erase(0, 2))
        self.assertEqual(self.game.board.get(0, 2), 0)
        self.assertTrue(self.game.undo())
        self.assertEqual(self.game.board.get(0, 2), 4)
        self.assertFalse(self.game.erase(0, 0))
        self.assertTrue(self.game.erase(0, 2))
        self.assertFalse(self.game.erase(0, 2))

    def test_interactive_overwrite_confirmation(self):
        answers = iter(
            (
                "move", "1", "1", "3", "4",
                "move", "1", "1", "3", "1", "no",
                "move", "1", "1", "3", "1", "yes",
                "undo", "quit",
            )
        )
        game = Game(
            self.puzzle,
            input_fn=lambda prompt: next(answers),
            output_fn=self.messages.append,
        )
        game.play()
        self.assertEqual(game.board.get(0, 2), 4)
        self.assertIn("Replacement cancelled.", self.messages)

    def test_box_and_local_coordinates_map_to_board_indices(self):
        answers = iter(("move", "5", "3", "3", "1", "quit"))
        game = Game(
            self.puzzle,
            input_fn=lambda prompt: next(answers),
            output_fn=self.messages.append,
        )
        game.play()
        self.assertEqual(game.board.get(5, 5), 1)

    def test_undo_without_history(self):
        self.assertFalse(self.game.undo())
        self.assertIn("Nothing to undo.", self.messages)

    def test_hint_uses_mrv_without_modifying_board(self):
        best_cell = Solver(self.game.board).select_best_cell()
        grid = self.game.board.grid
        self.assertEqual(self.game.show_hint(), best_cell)
        self.assertEqual(self.game.board.grid, grid)
        self.assertTrue(
            any(message.startswith("Hint:\nTry Box ") for message in self.messages)
        )
        self.assertFalse(
            any("candidate" in message.lower() for message in self.messages)
        )

    def test_progress_and_elapsed_timer(self):
        moments = iter((10.0, 15.0))
        game = Game(
            self.puzzle,
            output_fn=self.messages.append,
            clock=lambda: next(moments),
        )
        progress = game.progress()
        self.assertEqual(progress["filled"], 30)
        self.assertEqual(progress["empty"], 51)
        self.assertEqual(progress["conflicts"], 0)
        self.assertEqual(progress["elapsed"], 5.0)

    def test_completion_requires_full_conflict_free_board(self):
        solution = Board.from_file(ROOT / "data" / "solution.txt")
        game = Game(self.puzzle, output_fn=self.messages.append)
        self.assertFalse(game.is_complete())
        game.board = Board.from_state(solution.grid, self.puzzle.grid)
        self.assertTrue(game.is_complete())
        wrong_grid = solution.grid
        wrong_grid[0][0] = 3
        game.board = Board.from_state(wrong_grid, self.puzzle.grid)
        self.assertFalse(game.is_complete())

    def test_invalid_starting_puzzle_is_rejected(self):
        unsolvable = Board.from_file(ROOT / "data" / "unsolvable.txt")
        with self.assertRaises(InvalidBoardError):
            Game(unsolvable, output_fn=self.messages.append)
        invalid_grid = self.puzzle.grid
        invalid_grid[0][2] = 5
        with self.assertRaises(InvalidBoardError):
            Game(Board(invalid_grid), output_fn=self.messages.append)

    def test_invalid_input_does_not_end_command_loop(self):
        answers = iter(("unknown", "move", "x", "quit"))
        game = Game(
            self.puzzle,
            input_fn=lambda prompt: next(answers),
            output_fn=self.messages.append,
        )
        game.play()
        self.assertTrue(any("Unknown command" in message for message in self.messages))
        self.assertTrue(
            any(
                "Enter a number from 1 to 9." in message
                for message in self.messages
            )
        )


if __name__ == "__main__":
    unittest.main()
