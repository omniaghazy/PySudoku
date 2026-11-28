"""Domain-specific exceptions raised by the Sudoku package."""


class SudokuError(Exception):
    """Base exception for Sudoku-specific errors."""


class InvalidBoardFormatError(SudokuError):
    """Raised when a puzzle file does not describe a valid 9 by 9 grid."""


class InvalidBoardError(SudokuError):
    """Raised when a starting board contains duplicate clues."""

    def __init__(self, conflicts: list[str]) -> None:
        """Store the conflicts and provide a readable combined exception message."""
        self.conflicts = conflicts
        super().__init__("\n".join(conflicts))
