# Classic Bingo

A two-player, turn-based 5x5 Bingo game built in Python with both a standalone terminal version and a Pygame graphical interface.

## Overview
Each player receives a uniquely shuffled 5x5 grid containing the integers 1 to 25. Players take turns choosing an unmarked number, which is then marked simultaneously on both boards. There are 12 winning lines per board (5 rows, 5 columns, 2 diagonals). The first player to complete 5 lines wins. If both players reach 5 lines on the same move, or if all 25 numbers are used with no winner, the game ends in a draw.

## Project Structure
- `terminal_game.py` - Standalone terminal version kept simple for direct play and studying the core logic.
- `game.py` - GUI backend engine managing arena generation, atomic marking, win evaluation, and the System AI.
- `gui.py` - Pygame desktop interface with Light/Dark themes and fair hot-seat gameplay.
- `blueprint.txt` - Original design document, rules, data structures, and validation plan.
- `notes.txt` - Short summary of the marking and main game loop algorithms.

## Features
- **Game Modes:** Local 2-player multiplayer (hot-seat) and Play with System (human vs. computer).
- **Fair Play Design:** Only the active player's board and BINGO progress are visible during a turn. Multiplayer uses a handoff screen between turns to prevent peeking, and both boards are revealed at game over.
- **Fair Smart AI:** In System mode, the computer selects numbers by prioritizing lines closest to completion using only its own board, never reading Player 1's layout or markings.
- **Dual Theme:** Switch between Light mode (white canvas, black borders) and Dark mode (obsidian canvas, graphite tiles, white unmarked numbers) from any screen.
- **Desktop Controls:** Fixed 960x720 draggable window with built-in Minimize, Close, and Theme toggle controls.
- **Validation:** Rejects inactive-game inputs, booleans, non-integers, out-of-range numbers, and duplicate selections without mutating game state.

## Requirements
- Python 3.x
- `pygame-ce` (required only for `gui.py`; `terminal_game.py` uses only the Python standard library)

```bash
pip install pygame-ce
```

## How to Run
Run the Pygame GUI:
```bash
python gui.py
```

Run the standalone terminal version:
```bash
python terminal_game.py
```
