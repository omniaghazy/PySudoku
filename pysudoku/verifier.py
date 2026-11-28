"""Compare a submitted Sudoku grid with its original puzzle."""

from __future__ import annotations

from dataclasses import dataclass

from .board import Board
from .exceptions import InvalidBoardFormatError


@dataclass
class VerificationReport:
    """Store a verification status and its ordered list of problems."""

    status: str
    problems: list[str]


class Verifier:
    """Grade a submission against the puzzle and Sudoku constraints."""

    def __init__(self, puzzle: Board, submission: Board) -> None:
        """Create a verifier for the puzzle and the player's submitted grid."""
        self.puzzle = puzzle
        self.submission = submission

    def verify(self) -> VerificationReport:
        """Report changed clues, empty cells, and duplicate digits in that order."""
        puzzle_grid = self.puzzle.grid
        submission_grid = self.submission.grid
        if any(len(grid) != 9 or any(len(row) != 9 for row in grid)
               for grid in (puzzle_grid, submission_grid)):
            raise InvalidBoardFormatError("Verification requires two 9 by 9 boards.")

        problems: list[str] = []
        for row in range(9):
            for column in range(9):
                given = puzzle_grid[row][column]
                submitted = submission_grid[row][column]
                if given and submitted != given:
                    problems.append(
                        f"Row {row + 1}, Column {column + 1}: value {submitted} "
                        f"overwrites the given number {given}."
                    )

        for row in range(9):
            for column in range(9):
                if submission_grid[row][column] == 0:
                    problems.append(f"Row {row + 1}, Column {column + 1}: cell is empty.")

        problems.extend(self.submission.find_conflicts())
        has_rule_error = any(
            "overwrites the given number" in problem
            or problem.startswith(("Row ", "Column ", "Box "))
            and "number " in problem
            for problem in problems
        )
        if has_rule_error:
            status = "INVALID SOLUTION"
        elif problems:
            status = "INCOMPLETE"
        else:
            status = "VALID SOLUTION"
        return VerificationReport(status=status, problems=problems)
