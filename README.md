# Snake Apple Game (Python)

A classic Snake game built with Python's built-in `tkinter`, so there is nothing to install. It runs on a 20×20 grid (a 600×600 board) in a fixed-size, non-resizable window.

## Play

```bash
git clone https://github.com/aungzayyanaing/snake-game.git
cd snake-game
python3 snake.py
```

On Windows, run `python snake.py` instead.

- **Move:** Arrow keys or WASD. You cannot turn directly back on yourself.
- **Pause:** P or Esc (pauses while you are playing; press P again to resume). The game also pauses automatically if the window loses focus, so switching away will not end your run; press P to resume when you come back.
- **Restart after game over:** R

The game starts as soon as it opens: the snake begins with 3 segments in the centre of the board, moving right. Eat the green apple to grow by one segment and score a point. A new apple appears on a random free square each time. The snake starts at 140 ms per move and gets 3 ms faster with each apple, down to 70 ms. Hitting a wall or your own tail ends the game; the game-over screen shows your score, and you can press R to play again. If you fill the whole board so no free square remains for a new apple, you win instead: the screen shows `YOU WIN!` with your score, and R restarts the same way. Your current score and best score are shown below the board as `Score: X  Best: Y`, and a new best score is saved in `highscore.txt` when you beat it. The snake is red on Saturday and Sunday, blue on Monday to Friday.

## Scope

This is a single-window game with no start menu, levels, sound, or multiplayer — it starts moving as soon as it opens.

## Requirements

Python 3.10 or newer with `tkinter` (part of Python's standard library). No other packages are needed.

On some Linux distributions `tkinter` is not installed with Python by default. If running the game gives `ModuleNotFoundError: No module named 'tkinter'`, install it with your distribution's package manager — for example, `sudo apt install python3-tk` on Debian or Ubuntu — then run `python3 snake.py` again.

## Troubleshooting

- If the game will not start and Python reports that `tkinter` is missing, install it as described under Requirements above; the game itself needs no other package.
- To reset your best score, close the game first, then delete `highscore.txt` next to `snake.py` (deleting it while the game is open does not work: the game writes its best score back when it closes). The game treats a missing file as a best score of 0, and creates a new file the next time you set a best score.

## Files

- `snake.py` — the whole game, one file
- `highscore.txt` — created when you set a new best score (not committed)
- `.gitignore` — keeps `highscore.txt` and Python bytecode out of the repo
- `LICENSE` — the project's MIT License
- `DAILY_LOG.md` — dated daily check-in notes for the project


