"""Sudoku board storage, parsing, validation, and display."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Sequence

from .exceptions import InvalidBoardFormatError


class Board:
    """Represent a Sudoku grid and remember which cells were originally given."""
    
    


    def __init__(self,grid: Sequence[Sequence[int]],*,_givens: Sequence[Sequence[int]] | None = None,) -> None:
        """Create a board from rows of integers, where zero represents an empty cell."""
        self._grid = [list(row) for row in grid]      #(Working Copy)
        self._validate_grid(self._grid)
        given_grid = self._grid if _givens is None else _givens   #(Original Reference)
        self._givens = [list(row) for row in given_grid]
        if len(self._givens) != len(self._grid) or any(
            len(given_row) != len(row)
            for given_row, row in zip(self._givens, self._grid)
        ):
            raise InvalidBoardFormatError("The given-cell grid must match the board.")    #(exception)







    @staticmethod 
    def _validate_grid(grid: Sequence[Sequence[int]]) -> None:
        """Reject ragged rows and values outside the Sudoku cell range."""
        if not grid:
            raise InvalidBoardFormatError("The board has no rows.")
        expected_width = len(grid[0])
        for row_number, row in enumerate(grid, start=1):
            if len(row) != expected_width:
                raise InvalidBoardFormatError(
                    f"Row {row_number} has {len(row)} cells, expected {expected_width}."
                )
            for value in row:
                if type(value) is not int or not 0 <= value <= 9:
                    raise InvalidBoardFormatError(
                        f"Row {row_number} contains invalid cell value {value!r}."
                    )






    @classmethod
    def from_state(
        cls,
        grid: Sequence[Sequence[int]],
        givens: Sequence[Sequence[int]],
    ) -> Board:
        """Create a board while retaining a separate snapshot of its original clues."""
        return cls(grid, _givens=givens)





    @classmethod
    def from_file(cls, path: str | Path) -> Board:
        """Read and parse a board from a UTF-8 text file."""
        return cls.from_string(Path(path).read_text(encoding="utf-8"))


    @classmethod
    def from_string(cls, text: str) -> Board:
        """Parse nine rows of nine digits or dots, ignoring whitespace and dividers."""
        rows: list[list[int]] = []
        for line_number, line in enumerate(text.splitlines(), start=1):
            # remove whitespaces from left and Right  
            stripped = line.strip()
            
            # which line is important 
            if not stripped or stripped.startswith("#"):
                # not important : ignore
                continue

            cleaned = "".join(character for character in line if character not in "|-+")
            if not cleaned.strip():
                continue

            tokens = cleaned.split()
            if len(tokens) == 9 and any(len(token) != 1 for token in tokens):
                raise InvalidBoardFormatError(
                    f"Row {line_number} contains a cell with more than one character."
                )

            cells: list[int] = []
            for character in cleaned:
                if character.isspace():
                    continue
                if character == ".":
                    cells.append(0)
                elif character in "0123456789":
                    cells.append(int(character))
                else:
                    raise InvalidBoardFormatError(
                        f"Row {line_number} contains invalid character {character!r}."
                    )

            if len(cells) != 9:
                raise InvalidBoardFormatError(
                    f"Row {line_number} has {len(cells)} cells, expected 9."
                )
            rows.append(cells)

        if len(rows) != 9:
            raise InvalidBoardFormatError(f"Expected 9 rows, found {len(rows)}.")
        return cls(rows)




















    @property
    def grid(self) -> list[list[int]]:
        """Return a defensive copy of the current grid."""
        return [row.copy() for row in self._grid]

    def get(self, row: int, column: int) -> int:
        """Return the value at a zero-based row and column."""
        return self._grid[row][column]

    def set(self, row: int, column: int, value: int) -> None:
        """Set a cell to a digit from zero through nine."""
        if type(value) is not int or not 0 <= value <= 9:
            raise ValueError("A Sudoku cell value must be an integer from 0 to 9.")
        self._grid[row][column] = value

    def is_given(self, row: int, column: int) -> bool:
        """Return whether the cell was non-empty when this board was created."""
        return self._givens[row][column] != 0

    def empty_cells(self) -> list[tuple[int, int]]:
        """Return the zero-based coordinates of all empty cells."""
        return [
            (row_index, column_index)
            for row_index, row in enumerate(self._grid)
            for column_index, value in enumerate(row)
            if value == 0
        ]

    def find_conflicts(self) -> list[str]:
        """Describe repeated non-zero digits in rows, columns, and 3x3 boxes."""
        if len(self._grid) != 9 or any(len(row) != 9 for row in self._grid):
            raise InvalidBoardFormatError("Conflict checking requires a 9 by 9 board.")

        conflicts: list[str] = []
        for row_index, row in enumerate(self._grid):
            conflicts.extend(
                self._unit_conflicts(
                    row,
                    f"Row {row_index + 1}",
                    "column",
                )
            )

        for column_index in range(9):
            column = [self._grid[row][column_index] for row in range(9)]
            conflicts.extend(
                self._unit_conflicts(
                    column,
                    f"Column {column_index + 1}",
                    "row",
                )
            )

        for box_row in range(3):
            for box_column in range(3):
                box_number = box_row * 3 + box_column + 1
                positions: dict[int, list[tuple[int, int]]] = defaultdict(list)
                for row in range(box_row * 3, box_row * 3 + 3):
                    for column in range(box_column * 3, box_column * 3 + 3):
                        value = self._grid[row][column]
                        if value:
                            positions[value].append((row + 1, column + 1))
                for value, cells in positions.items():
                    if len(cells) > 1:
                        formatted = " and ".join(
                            f"({row}, {column})" for row, column in cells
                        )
                        conflicts.append(
                            f"Box {box_number}: number {value} appears at {formatted}."
                        )
        return conflicts







    @staticmethod
    def _unit_conflicts(
        values: Sequence[int],
        unit_name: str,
        coordinate_name: str,
    ) -> list[str]:
        """Format repeated values and their positions within one row or column."""
        positions: dict[int, list[int]] = defaultdict(list)
        for coordinate, value in enumerate(values, start=1):
            if value:
                positions[value].append(coordinate)

        conflicts: list[str] = []
        for value, coordinates in positions.items():
            if len(coordinates) > 1:
                if len(coordinates) == 2:
                    locations = f"{coordinates[0]} and {coordinates[1]}"
                else:
                    locations = f"{', '.join(map(str, coordinates[:-1]))} and {coordinates[-1]}"
                conflicts.append(
                    f"{unit_name}: number {value} appears in "
                    f"{coordinate_name}s {locations}."
                )
        return conflicts

    def copy(self) -> Board:
        """Return an independent copy that retains the original given-cell map."""
        return self.from_state(self._grid, self._givens)

    def __str__(self) -> str:
        """Render a 9 by 9 grid with visual 3 by 3 separators."""
        if len(self._grid) != 9 or any(len(row) != 9 for row in self._grid):
            return "\n".join(" ".join(map(str, row)) for row in self._grid)

        lines: list[str] = []
        for row_index, row in enumerate(self._grid):
            if row_index in (3, 6):
                lines.append("------+-------+------")
            lines.append(
                " ".join(map(str, row[:3]))
                + " | "
                + " ".join(map(str, row[3:6]))
                + " | "
                + " ".join(map(str, row[6:]))
            )
        return "\n".join(lines)
