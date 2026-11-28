"""Backtracking Sudoku solver with bounded solution counting."""

# from __future__ import annotations

from .board import Board
from .exceptions import InvalidBoardError, InvalidBoardFormatError


class Solver:
    """Solve a Sudoku board without modifying the input board."""

    def __init__(self, board: Board) -> None:
        """Create a solver for the provided puzzle."""
        self.board = board


    def solve(self) -> Board | None:
        """Return one solved copy of the puzzle, or None if no solution exists."""
        working, rows, columns, boxes = self._prepare()
        _, solution = self._search(working, rows, columns, boxes, limit=1)
        return solution

    def count_solutions(self, limit: int = 2) -> int:
        """Count solutions, stopping as soon as the requested limit is reached."""
        if limit < 1:
            raise ValueError("The solution-count limit must be at least 1.")
        working, rows, columns, boxes = self._prepare()
        count, _ = self._search(working, rows, columns, boxes, limit)
        return count

    def select_best_cell(self) -> tuple[int, int] | None:
        """Return the empty cell with the fewest candidates, or None if unavailable."""
        working, rows, columns, boxes = self._prepare()
        selection = self._find_best_cell(working, rows, columns, boxes)
        return selection[0] if selection is not None else None

    def _prepare(
        self,
    ) -> tuple[Board, list[set[int]], list[set[int]], list[set[int]]]:
        """Validate clues and build a private search copy with constraint sets."""
        grid = self.board.grid
        if len(grid) != 9 or any(len(row) != 9 for row in grid):
            raise InvalidBoardFormatError("Solving requires a 9 by 9 board.")
        conflicts = self.board.find_conflicts()
        if conflicts:
            raise InvalidBoardError(conflicts)

        rows = [set() for _ in range(9)]
        columns = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for row in range(9):
            for column in range(9):
                value = grid[row][column]
                if value:
                    rows[row].add(value)
                    columns[column].add(value)
                    boxes[row // 3 * 3 + column // 3].add(value)
        return self.board.copy(), rows, columns, boxes

    def _search(
        self,
        working: Board,
        rows: list[set[int]],
        columns: list[set[int]],
        boxes: list[set[int]],
        limit: int,
    ) -> tuple[int, Board | None]:
        """Run MRV backtracking, counting up to limit and retaining the first solution."""
        count = 0
        first_solution: Board | None = None

        
        def search() -> None:
            nonlocal count, first_solution
            if count >= limit:
                return
            selection = self._find_best_cell(working, rows, columns, boxes)
            if selection is None:
                if working.empty_cells():
                    return
                count += 1
                if first_solution is None:
                    first_solution = working.copy()
                return

            best_cell, best_candidates = selection
            row, column = best_cell
            box = row // 3 * 3 + column // 3
            for value in best_candidates:
                working.set(row, column, value)
                rows[row].add(value)
                columns[column].add(value)
                boxes[box].add(value)
                search()
                
                # Backtracking / Undo.
                boxes[box].remove(value)
                columns[column].remove(value)
                rows[row].remove(value)
                working.set(row, column, 0)
                if count >= limit:
                    return

        search()
        return count, first_solution

    @staticmethod
    def _find_best_cell(
        working: Board,
        rows: list[set[int]],
        columns: list[set[int]],
        boxes: list[set[int]],
    ) -> tuple[tuple[int, int], list[int]] | None:
        """Select the empty cell with the fewest legal candidates."""
        best_cell: tuple[int, int] | None = None
        best_candidates: list[int] | None = None
        for row, column in working.empty_cells():
            box = row // 3 * 3 + column // 3
            candidates = [
                value
                for value in range(1, 10)
                if value not in rows[row]
                and value not in columns[column]
                and value not in boxes[box]
            ]
            if not candidates:
                return None
            if best_candidates is None or len(candidates) < len(best_candidates):
                best_cell = (row, column)
                best_candidates = candidates
                if len(candidates) == 1:
                    break
        if best_cell is None or best_candidates is None:
            return None
        return best_cell, best_candidates
