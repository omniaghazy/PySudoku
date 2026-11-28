"""Interactive terminal Sudoku game."""

from __future__ import annotations

import time
from collections.abc import Callable

from .board import Board
from .exceptions import InvalidBoardError
from .solver import Solver
from .verifier import Verifier


class Game:
    """Manage a player's interactive Sudoku session."""

    COMMANDS = (
        "move     Enter a value into a cell",
        "erase    Remove a value you entered",
        "undo     Undo the most recent successful operation",
        "hint     Suggest an empty cell without revealing its value",
        "board    Display the current Working Board",
        "progress Display game progress",
        "help     Display available commands",
        "quit     Exit the game",
    )

    def __init__(
        self,
        board: Board,
        input_fn: Callable[[str], str] | None = None,
        output_fn: Callable[[str], None] = print,
        clock: Callable[[], float] = time.perf_counter,
    ) -> None:
        """Create a game from a valid, solvable puzzle."""
        started_at = clock()
        if Solver(board).count_solutions(limit=1) == 0:
            raise InvalidBoardError(["The starting puzzle has no solution."])

        self.board = board.copy()
        self._puzzle = board.copy()
        self._input = input_fn if input_fn is not None else input
        self._output = output_fn
        self._clock = clock
        self._started_at = started_at
        self._history: list[tuple[int, int, int]] = []

    @staticmethod
    def board_map() -> str:
        """Return a static guide to box and local cell coordinates."""
        lines = ["Board Map (static coordinate guide)"]
        for band in range(3):
            boxes = [band * 3 + offset + 1 for offset in range(3)]
            lines.append(" | ".join(f"BOX {number}" for number in boxes))
            lines.append(" | ".join("Local columns: 1  2  3" for _ in boxes))
            for local_row in range(1, 4):
                lines.append(
                    " | ".join(
                        f"Local row {local_row}:  .  .  ." for _ in boxes
                    )
                )
            if band < 2:
                lines.append("")
        return "\n".join(lines)

    def play(self) -> None:
        """Display the boards and run the command loop until quit or completion."""
        self._output(self.board_map())
        self.display_working_board()
        if self.is_complete():
            self._announce_win()
            return

        while True:
            command = self._read_line("Command (help for options): ")
            if command is None:
                self._announce_quit()
                return
            command = command.strip().lower()
            if command == "move":
                self._handle_move()
            elif command == "erase":
                self._handle_erase()
            elif command == "undo":
                self.undo()
            elif command == "hint":
                self.show_hint()
            elif command == "board":
                self.display_working_board()
            elif command == "progress":
                self.show_progress()
            elif command == "help":
                self.show_help()
            elif command == "quit":
                self._announce_quit()
                return
            else:
                self._output("Unknown command. Type 'help' to see available commands.")

            if self.is_complete():
                self._announce_win()
                return

    def make_move(
        self, row: int, column: int, value: int, *, replace: bool = False
    ) -> bool:
        """Place a value if the cell is editable and no Sudoku rule is broken."""
        if not self._valid_cell(row, column):
            self._output("Invalid row or column. Coordinates must be from 1 to 9.")
            return False
        if type(value) is not int or not 1 <= value <= 9:
            self._output("Invalid value. Enter a number from 1 to 9.")
            return False
        if self.board.is_given(row, column):
            self._output("Original given cells cannot be modified.")
            return False

        previous = self.board.get(row, column)
        if previous and not replace:
            self._output(
                "This cell already contains your value. Confirm replacement first."
            )
            return False

        candidate = self.board.copy()
        candidate.set(row, column, value)
        conflicts = candidate.find_conflicts()
        if conflicts:
            self._output("Invalid move!")
            for conflict in conflicts:
                self._output(conflict)
            self._output("Please try again.")
            return False

        self._history.append((row, column, previous))
        self.board.set(row, column, value)
        self._output(f"Placed {value} in Row {row + 1}, Column {column + 1}.")
        self.display_working_board()
        return True

    def erase(self, row: int, column: int) -> bool:
        """Erase a player-entered value and preserve it for undo."""
        if not self._valid_cell(row, column):
            self._output("Invalid row or column. Coordinates must be from 1 to 9.")
            return False
        if self.board.is_given(row, column):
            self._output("Original given cells cannot be erased.")
            return False
        previous = self.board.get(row, column)
        if previous == 0:
            self._output("That cell is already empty.")
            return False
        self._history.append((row, column, previous))
        self.board.set(row, column, 0)
        self._output(f"Erased Row {row + 1}, Column {column + 1}.")
        self.display_working_board()
        return True

    def undo(self) -> bool:
        """Restore the cell value from the most recent successful operation."""
        if not self._history:
            self._output("Nothing to undo.")
            return False
        row, column, previous = self._history.pop()
        self.board.set(row, column, previous)
        self._output(f"Undid the change to Row {row + 1}, Column {column + 1}.")
        self.display_working_board()
        return True

    def show_hint(self) -> tuple[int, int] | None:
        """Suggest the current MRV cell without displaying candidate values."""
        cell = Solver(self.board).select_best_cell()
        if cell is None:
            self._output("No useful hint is available; the board may be at a dead end.")
            return None
        row, column = cell
        box = row // 3 * 3 + column // 3 + 1
        local_row = row % 3 + 1
        local_column = column % 3 + 1
        self._output(
            f"Hint:\nTry Box {box}, Row {local_row}, Column {local_column}."
        )
        return cell

    def progress(self) -> dict[str, int | float]:
        """Return current filled, empty, conflict, and elapsed-time counts."""
        filled = sum(value != 0 for row in self.board.grid for value in row)
        empty = 81 - filled
        return {
            "filled": filled,
            "empty": empty,
            "conflicts": len(self.board.find_conflicts()),
            "elapsed": max(0.0, self._clock() - self._started_at),
        }

    def show_progress(self) -> None:
        """Display current game progress."""
        progress = self.progress()
        self._output(
            "Game Progress\n"
            "-------------\n"
            f"Filled cells: {progress['filled']} / 81\n"
            f"Empty cells: {progress['empty']}\n"
            f"Conflicts: {progress['conflicts']}\n"
            f"Time elapsed: {self._format_elapsed(float(progress['elapsed']))}"
        )

    def is_complete(self) -> bool:
        """Return whether the grid is full, conflict-free, and clues are intact."""
        return Verifier(self._puzzle, self.board).verify().status == "VALID SOLUTION"

    def display_working_board(self) -> None:
        """Display the current puzzle and player-entered values."""
        lines = ["Working Board"]
        for row_index, row in enumerate(self.board.grid):
            if row_index in (3, 6):
                lines.append("------+-------+------")
            values = ["." if value == 0 else str(value) for value in row]
            lines.append(
                " ".join(values[:3])
                + " | "
                + " ".join(values[3:6])
                + " | "
                + " ".join(values[6:])
            )
        self._output("\n".join(lines))

    def show_help(self) -> None:
        """Display command names and their purpose."""
        self._output("Available commands:\n" + "\n".join(self.COMMANDS))
        self._output(
            "For move or erase, choose a box and its local row and column (1-3)."
        )

    def _handle_move(self) -> None:
        coordinates = self._prompt_coordinates()
        if coordinates is None:
            return
        row, column = coordinates
        if self.board.is_given(row, column):
            self._output("Original given cells cannot be modified.")
            return
        value = self._prompt_number("Enter Value (1-9): ", 1, 9)
        if value is None:
            return
        replace = False
        if self.board.get(row, column):
            answer = self._read_line(
                "This cell already contains your value. Replace it? (yes/no): "
            )
            if answer is None or answer.strip().lower() not in ("yes", "y"):
                self._output("Replacement cancelled.")
                return
            replace = True
        self.make_move(row, column, value, replace=replace)

    def _handle_erase(self) -> None:
        coordinates = self._prompt_coordinates()
        if coordinates is not None:
            self.erase(*coordinates)

    def _prompt_coordinates(self) -> tuple[int, int] | None:
        box = self._prompt_number("Choose Box (1-9): ", 1, 9)
        if box is None:
            return None
        local_row = self._prompt_number("Choose Row inside Box (1-3): ", 1, 3)
        if local_row is None:
            return None
        local_column = self._prompt_number(
            "Choose Column inside Box (1-3): ", 1, 3
        )
        if local_column is None:
            return None
        box_row = ((box - 1) // 3) * 3
        box_column = ((box - 1) % 3) * 3
        return box_row + local_row - 1, box_column + local_column - 1

    def _prompt_number(self, prompt: str, minimum: int, maximum: int) -> int | None:
        raw_value = self._read_line(prompt)
        if raw_value is None:
            return None
        try:
            value = int(raw_value)
        except ValueError:
            self._output(f"Enter a number from {minimum} to {maximum}.")
            return None
        if not minimum <= value <= maximum:
            self._output(f"Enter a number from {minimum} to {maximum}.")
            return None
        return value

    def _read_line(self, prompt: str) -> str | None:
        try:
            return self._input(prompt)
        except (EOFError, KeyboardInterrupt):
            return None

    @staticmethod
    def _valid_cell(row: int, column: int) -> bool:
        return (
            type(row) is int
            and type(column) is int
            and 0 <= row < 9
            and 0 <= column < 9
        )

    @staticmethod
    def _format_elapsed(elapsed: float) -> str:
        total_seconds = max(0, int(elapsed))
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{hours:02}:{minutes:02}:{seconds:02}"
        return f"{total_seconds // 60:02}:{seconds:02}"

    def _announce_quit(self) -> None:
        elapsed = self._format_elapsed(float(self.progress()["elapsed"]))
        self._output(f"Game ended. Time elapsed: {elapsed}")

    def _announce_win(self) -> None:
        self._output(
            "Congratulations! You solved the puzzle.\n"
            f"Completion time: {self._format_elapsed(self.progress()['elapsed'])}"
        )
