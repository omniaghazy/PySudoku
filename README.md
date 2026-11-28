# PySudoku
![Sudoku Game](Omnia_Mohamed.png)
PySudoku is a Python Sudoku engine for parsing puzzles, finding and counting
solutions, checking submissions, and playing Sudoku in the terminal. It uses
the Python standard library and includes an interactive game developed as a
feature for the ITI Discussion Day.

## Features

### Sudoku engine

- Parse and validate 9 × 9 Sudoku boards.
- Find solutions with recursive backtracking.
- Use the Minimum Remaining Values (MRV) heuristic to select the next cell.
- Count solutions up to a requested limit; the default distinguishes no
  solution, a unique solution, and multiple solutions.
- Verify submissions for changed clues, empty cells, and repeated values in
  rows, columns, and boxes.
- Report invalid board formats and conflicting clues with clear errors.

### Interactive Terminal Sudoku Game

The `play` command starts a manual game. It displays a static box-coordinate
map separately from the live Working Board and supports:

- Choosing a cell by box number and local row and column.
- Placing values after checking row, column, and box conflicts.
- Protecting original clues from edits and erasures.
- Confirming before replacing a value entered by the player.
- Erasing player-entered values and undoing the most recent successful
  operation.
- Requesting an MRV-based cell hint without revealing a candidate or solution
  value.
- Viewing filled and empty cell counts, conflicts, and elapsed time.
- Detecting a completed valid solution and showing the completion time.

## Project structure

```text
pysudoku-project/
├── README.md
├── data/
│   ├── multiple_solutions.txt
│   ├── player_submission.txt
│   ├── puzzle.txt
│   ├── solution.txt
│   └── unsolvable.txt
├── pysudoku/
│   ├── __init__.py
│   ├── __main__.py
│   ├── board.py
│   ├── cli.py
│   ├── exceptions.py
│   ├── game.py
│   ├── solver.py
│   └── verifier.py
└── tests/
    ├── data/
    │   ├── compact_puzzle.txt
    │   ├── eight_rows.txt
    │   └── invalid_character.txt
    ├── test_board.py
    ├── test_cli.py
    ├── test_game.py
    ├── test_solver.py
    └── test_verifier.py
```

| Module | Responsibility |
| --- | --- |
| `board.py` | Stores, parses, copies, displays, and checks Sudoku boards; tracks original given cells. |
| `solver.py` | Solves puzzles and counts solutions with MRV-guided backtracking. |
| `verifier.py` | Compares a submission with its puzzle and reports its status and problems. |
| `game.py` | Manages the interactive terminal session, moves, hints, progress, and undo. |
| `cli.py` | Defines and runs the `solve`, `verify`, and `play` commands. |
| `exceptions.py` | Defines Sudoku-specific exceptions. |
| `__main__.py` | Enables launching the CLI with `python -m pysudoku`. |
| `tests/` | Contains unit tests for the board, solver, verifier, game, and CLI. |
| `data/` | Contains sample puzzles, a solution, and a sample submission. |


## Requirements

- Python 3.10 or newer.
- No third-party packages; runtime and tests use the Python standard library.
- No package installation step is required.

## Installation and setup

Clone the repository using its actual URL when available:

```bash
git clone <repository-url> pysudoku-project
cd pysudoku-project
```

Create and activate a virtual environment on Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, activate it with:

```bash
source .venv/bin/activate
```

There are no dependencies to install. Once Python is available, run the
commands below from the project root.

## Usage

### Solve a puzzle

```bash
python -m pysudoku solve --file data/puzzle.txt
```

The solver prints one solution and reports whether the puzzle has no solution,
one solution, or at least two solutions.

### Verify a submission

```bash
python -m pysudoku verify --puzzle data/puzzle.txt --submission data/player_submission.txt```

The verifier prints a status and any changed clues, empty cells, or duplicate
values. `data/player_submission.txt` is an example submission containing
problems, so it is useful for seeing a non-valid report.

### Play interactively

```bash
python -m pysudoku play --file data/puzzle.txt
```

### Run the test suite

```bash
python -m unittest discover -s tests -v
```

`solve` and `play` require `--file`. `verify` requires both `--puzzle` and
`--submission`. Invalid or unsolvable puzzles and unsuccessful verification
return exit code `1`; missing files and invalid command arguments return exit
code `2`.

## Interactive game guide

Start the game with `python -m pysudoku play --file data/puzzle.txt`. The
**Board Map** appears first as a static coordinate reference. It shows boxes
1–9 and the local row and column numbers (1–3) within each box; it does not
change as you play. The separate **Working Board** shows the puzzle and your
current entries.

To enter a move, type `move`, then choose the box, local row, local column, and
value when prompted. For example, Box 1, local Row 1, local Column 3 maps to
board Row 1, Column 3:

```text
Command (help for options): move
Choose Box (1-9): 1
Choose Row inside Box (1-3): 1
Choose Column inside Box (1-3): 3
Enter Value (1-9): 4
```

The chosen value is accepted only if it does not conflict with a value already
in that row, column, or box. A conflict is reported and the board is left
unchanged. Invalid commands and out-of-range or non-numeric entries are also
reported without ending the game. Original clues cannot be changed or erased.
If you select a cell containing one of your values, the game asks for
replacement confirmation; answering `no` cancels the move.

| Command | Action |
| --- | --- |
| `move` | Enter a value in a selected cell. |
| `erase` | Remove a player-entered value from a selected cell. |
| `undo` | Restore the previous value from the most recent successful move or erase. |
| `hint` | Suggest an empty cell using MRV; no value is revealed. |
| `board` | Display the current Working Board. |
| `progress` | Display filled and empty cells, conflict count, and elapsed time. |
| `help` | Display the available commands and coordinate guidance. |
| `quit` | Exit the game and display elapsed time. |

Hints use the current board state. If no useful cell can be selected, the game
reports that a hint is unavailable. Progress time includes the time spent
playing. The game recognizes a win when the board is full, has no duplicate
values, and preserves every original clue; it then displays a congratulatory
message and completion time.

## Input file format

A puzzle file must contain exactly nine rows of nine cells. Use digits `1`–`9`
for clues and `0` or `.` for empty cells. Cells can be written together or
separated by whitespace. The parser ignores blank lines, full comment lines
beginning with `#`, and visual divider characters `|`, `-`, and `+`.

For example:

```text
# Sample puzzle
5 3 0 | 0 7 0 | 0 0 0
6 0 0 | 1 9 5 | 0 0 0
0 9 8 | 0 0 0 | 0 6 0
------+-------+------
8 0 0 | 0 6 0 | 0 0 3
4 0 0 | 8 0 3 | 0 0 1
7 0 0 | 0 2 0 | 0 0 6
------+-------+------
0 6 0 | 0 0 0 | 2 8 0
0 0 0 | 4 1 9 | 0 0 5
0 0 0 | 0 8 0 | 0 7 9
```

Dots can be used in place of zeroes for empty cells. Comments must occupy a
line beginning with `#`; inline comments are not part of the supported format.

## Testing

Run all tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The suite covers board parsing and conflict detection, solver behavior and
solution counting, submission verification, interactive game operations and
edge cases, and CLI integration.

## Demo video

[Watch the PySudoku Interactive Game Demo](https://drive.google.com/file/d/17LSygbiFkuE-41Wx-VTq8MiC1Je9IwHr/view?usp=sharing)

Replace the placeholder with the video link when it is available. The
demonstration is intended to showcase the interactive terminal game, its main
commands, and an edge case.

## Author and project information

Developed as part of the ITI AI Track, AI-Mans 47 (2026).
