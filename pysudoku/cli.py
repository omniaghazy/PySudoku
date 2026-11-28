"""Command-line interface for solving and verifying Sudoku puzzles."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .board import Board
from .exceptions import InvalidBoardError, InvalidBoardFormatError, SudokuError
from .game import Game
from .solver import Solver
from .verifier import Verifier


def _build_parser() -> argparse.ArgumentParser:
    """Create the command parser and its required subcommands."""
    parser = argparse.ArgumentParser(prog="pysudoku")
    commands = parser.add_subparsers(dest="command", required=True)

    solve_parser = commands.add_parser("solve", help="solve and analyze a puzzle")
    solve_parser.add_argument("--file", required=True, type=Path, help="puzzle file")

    play_parser = commands.add_parser("play", help="play a Sudoku puzzle")
    play_parser.add_argument("--file", required=True, type=Path, help="puzzle file")

    verify_parser = commands.add_parser("verify", help="check a submitted solution")
    verify_parser.add_argument("--puzzle", required=True, type=Path, help="puzzle file")
    verify_parser.add_argument(
        "--submission", required=True, type=Path, help="player submission file"
    )
    return parser


def _load_board(path: Path) -> Board:
    """Read one board and translate file or parsing failures into Sudoku errors."""
    try:
        return Board.from_file(path)
    except FileNotFoundError:
        raise
    except UnicodeDecodeError as error:
        raise InvalidBoardFormatError(f"Could not decode {path} as UTF-8.") from error


def _solve(path: Path) -> int:
    """Execute the solve command and print the solution analysis."""
    print(f"[+] Loading puzzle from: {path}")
    try:
        board = _load_board(path)
    except FileNotFoundError as error:
        print(f"[!] File not found: {error.filename}")
        return 2
    except InvalidBoardFormatError as error:
        print(f"[!] Invalid board format: {error}")
        return 1

    print("[+] Validating board configuration...", end=" ")
    conflicts = board.find_conflicts()
    if conflicts:
        print("FAILED")
        for conflict in conflicts:
            print(f"[!] {conflict}")
        return 1
    print("OK")
    print("[+] Running Sudoku solver...")

    solver = Solver(board)
    try:
        solution_count = solver.count_solutions(limit=2)
    except (InvalidBoardError, SudokuError) as error:
        print(f"[!] {error}")
        return 1

    if solution_count == 0:
        print("\n[+] Solution analysis: NO SOLUTION (the clues contradict each other).")
        return 1

    solution = solver.solve()
    if solution is None:
        print("[!] Solver found no solution after counting one.")
        return 1
    print("\n=== SOLUTION FOUND ===")
    print(solution)
    if solution_count == 1:
        print("\n[+] Solution analysis: UNIQUE SOLUTION (exactly 1 solution exists).")
    else:
        print(
            "\n[+] Solution analysis: MULTIPLE SOLUTIONS "
            "(at least 2 solutions exist; one is shown above)."
        )
    return 0


def _verify(puzzle_path: Path, submission_path: Path) -> int:
    """Execute the verify command and print the grading report."""
    print(
        f"[+] Verifying submission: {submission_path} against puzzle: {puzzle_path}"
    )
    try:
        puzzle = _load_board(puzzle_path)
        submission = _load_board(submission_path)
    except FileNotFoundError as error:
        print(f"[!] File not found: {error.filename}")
        return 2
    except InvalidBoardFormatError as error:
        print(f"[!] Invalid board format: {error}")
        return 1

    report = Verifier(puzzle, submission).verify()
    print("\n=== VERIFICATION RESULT ===")
    print(f"Status: {report.status}")
    if report.problems:
        print(f"Problems found ({len(report.problems)}):")
        for problem in report.problems:
            print(f"  - {problem}")
    else:
        print("Problems found (0).")
    return 0 if report.status == "VALID SOLUTION" else 1


def _play(path: Path) -> int:
    """Validate a puzzle and start an interactive game."""
    try:
        board = _load_board(path)
        Game(board).play()
    except FileNotFoundError as error:
        print(f"[!] File not found: {error.filename}")
        return 2
    except InvalidBoardFormatError as error:
        print(f"[!] Invalid board format: {error}")
        return 1
    except InvalidBoardError as error:
        print(f"[!] Invalid puzzle: {error}")
        return 1
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Parse command-line arguments, run the selected command, and return its code."""
    parser = _build_parser()
    arguments = parser.parse_args(argv)
    if arguments.command == "solve":
        return _solve(arguments.file)
    if arguments.command == "verify":
        return _verify(arguments.puzzle, arguments.submission)
    if arguments.command == "play":
        return _play(arguments.file)
    parser.error("Unknown command.")
    return 2
