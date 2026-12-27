"""
Snake Apple Game - Python + tkinter (no extra packages needed).

How to play:
    python3 snake.py
    Arrow keys or WASD to move, P or Esc to pause, R to restart after game over.
    Eat the green apple to grow and score. Don't hit the walls or yourself!
The snake's colour follows the day you play: red on Saturday and
Sunday, blue on Monday to Friday.

Controls are the whole game: one apple at a time, the snake gets
a little faster with every apple, and your best score is saved
in highscore.txt next to this file.
"""

from __future__ import annotations

import datetime
import os
import random
import tkinter as tk
from pathlib import Path

CELL = 30
COLS = 20
ROWS = 20
WIDTH = CELL * COLS
HEIGHT = CELL * ROWS
START_DELAY = 140  # ms between moves, shrinks as you eat
MIN_DELAY = 70

BG = "#0f1a12"
GRID = "#16241b"
APPLE = "#22c55e"
TEXT = "#e7f5e9"


def theme_colors(weekday: int) -> tuple[str, str]:
    """Snake colours by day of the week (Monday=0, Sunday=6).

    Weekends (Saturday, Sunday) are red, weekdays (Monday-Friday)
    are blue, so the snake you see depends on the day you play.
    """
    if weekday >= 5:
        return "#ef4444", "#dc2626"
    return "#3b82f6", "#2563eb"


def load_highscore() -> int:
    try:
        return max(0, int(Path(__file__).with_name("highscore.txt").read_text().strip()))
    except (OSError, ValueError):
        return 0


def save_highscore(score: int) -> int:
    # Another running copy may have saved a higher best since this one
    # loaded it; re-read the file so a lower score never overwrites it.
    score = max(score, load_highscore())
     # Write a temp file and replace atomically: truncating
    # in place could lose the best to a crash or a
    # concurrent read of the empty file.
    path = Path(__file__).with_name("highscore.txt")
    tmp_path = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        tmp_path.write_text(str(score))
        os.replace(tmp_path, path)
    except OSError:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
    return score


class SnakeGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Snake Apple Game")
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG,
                                highlightthickness=0)
        self.canvas.pack()
        self.score_label = tk.Label(
            root, text="", font=("Helvetica", 14, "bold"),
            bg=BG, fg=TEXT)
        self.score_label.pack(fill="x")
        self.highscore = load_highscore()
        self.reset()
        self._action_keys_down = set()  # keys currently held down (auto-repeat guard)
        self._tick_id = None
        root.bind("<Up>", lambda e: self._press_turn(e, 0, -1))
        root.bind("<Down>", lambda e: self._press_turn(e, 0, 1))
        root.bind("<Left>", lambda e: self._press_turn(e, -1, 0))
        root.bind("<Right>", lambda e: self._press_turn(e, 1, 0))
        root.bind("w", lambda e: self._press_turn(e, 0, -1))
        root.bind("s", lambda e: self._press_turn(e, 0, 1))
        root.bind("a", lambda e: self._press_turn(e, -1, 0))
        root.bind("d", lambda e: self._press_turn(e, 1, 0))
        root.bind("W", lambda e: self._press_turn(e, 0, -1))
        root.bind("S", lambda e: self._press_turn(e, 0, 1))
        root.bind("A", lambda e: self._press_turn(e, -1, 0))
        root.bind("D", lambda e: self._press_turn(e, 1, 0))
        for key, action in (("p", self.toggle_pause), ("r", self.restart)):
            root.bind(key, lambda e, a=action: self._press_action(e, a))
            root.bind(key.upper(), lambda e, a=action: self._press_action(e, a))
            root.bind(f"<KeyRelease-{key}>", self._release_action)
            root.bind(f"<KeyRelease-{key.upper()}>", self._release_action)
        for key in ("Up", "Down", "Left", "Right", "w", "a", "s", "d", "W", "A", "S", "D"):
            root.bind(f"<KeyRelease-{key}>", self._release_action)
        root.bind("<Escape>", lambda e: self._press_action(e, self.pause_game)); root.bind("<KeyRelease-Escape>", self._release_action); root.bind("<FocusOut>", lambda e: self.pause_on_focus_loss())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.draw()
        self._tick_id = self.root.after(self.delay, self.tick)

    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.pending = []  # queued turns, applied one per step
        self.score = 0
        self.delay = START_DELAY
        self.alive = True
        self.paused = False
        self.apple = self.spawn_apple()

    def spawn_apple(self):
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in self.snake]
        return random.choice(free) if free else None

    def turn(self, dx, dy):
        # Queue turns (up to two) so two quick 90-degree turns within
        # one step are both honored, one per step, instead of the
        # second being dropped. Never reverse into yourself, and
        # ignore repeats of the last queued turn (key auto-repeat).
        last = self.pending[-1] if self.pending else self.direction
        if (not self.paused and (dx, dy) != last and (dx, dy) != (-last[0], -last[1])
                and len(self.pending) < 2):
            self.pending.append((dx, dy))

    def _press_turn(self, event, dx, dy):
        # Ignore auto-repeat: a held direction key must not queue a
        # second turn after another key has turned the snake.
        key = event.keysym.lower()
        if key not in self._action_keys_down and not event.state & 0x4C:  # Ctrl/Alt/Cmd/Super+key is not a game key
            self._action_keys_down.add(key)
            self.turn(dx, dy)

    def _press_action(self, event, action):
        # Holding P/R fires auto-repeat KeyPress events; act only on
        # the first press until release, so holding P cannot flip
        # pause on and off (direction keys already ignore repeats).
        key = event.keysym.lower()
        if key not in self._action_keys_down and not event.state & 0x4C:  # Ctrl/Alt/Cmd/Super+key is not a game key
            self._action_keys_down.add(key)
            action()

    def _release_action(self, event):
        self._action_keys_down.discard(event.keysym.lower())

    def pause_game(self):
        # Escape pauses only; P resumes (as documented), so pressing
        # Escape while already paused must not resume the game.
        if not self.paused:
            self.toggle_pause()

    def toggle_pause(self):
        if self.alive:
            self.paused = not self.paused
            if self.paused:
                self._cancel_tick()
            else:
                # Schedule a fresh full step interval (see _cancel_tick).
                self._tick_id = self.root.after(self.delay, self.tick)
            self.draw()

    def pause_on_focus_loss(self):
        # Keys go to the focused window, so pause rather than let the
        # snake run into a wall while the player cannot steer it.
        # Press P to resume once the window has focus again.
        # A key released while unfocused sends no KeyRelease here,
        # so forget held P/R keys or the next press would be ignored.
        self._action_keys_down.clear()
        if self.alive and not self.paused:
            self.paused = True
            self._cancel_tick()
            self.draw()

    def on_close(self):
        # Retry saving a best score whose earlier save failed (or
        # whose file was removed mid-session) before closing, so it
        # is not lost when the player quits before game over.
        # save_highscore() keeps the higher stored score, so this
        # cannot overwrite a better score from another copy.
        try:
            if self.highscore > load_highscore():
                save_highscore(self.highscore)
        finally:
            self.root.destroy()

    def restart(self):
        if not self.alive:
            # Refresh best saved by another copy so Best is not stale.
            self.highscore = max(self.highscore, load_highscore())
            self.reset()
            self.draw()
            self._tick_id = self.root.after(self.delay, self.tick)

    def step(self):
        if not self.alive or self.paused:
            return
        if self.pending:
            self.direction = self.pending.pop(0)
        hx, hy = self.snake[0]
        dx, dy = self.direction
        head = (hx + dx, hy + dy)
        x, y = head
        if not (0 <= x < COLS and 0 <= y < ROWS) or head in self.snake[:-1]:
            self.alive = False
            stored = load_highscore()
            self.highscore = max(self.highscore, self.score, stored)
            if self.highscore > stored:  # retry if saving this best failed earlier
                self.highscore = save_highscore(self.highscore)
            return
        self.snake.insert(0, head)
        if head == self.apple:
            self.score += 1
            if self.score > self.highscore:
                self.highscore = self.score
                self.highscore = save_highscore(self.highscore)
            self.delay = max(MIN_DELAY, self.delay - 3)
            self.apple = self.spawn_apple()
            if self.apple is None:
                self.alive = False
                stored = load_highscore()
                self.highscore = max(self.highscore, self.score, stored)
                if self.highscore > stored:  # retry if saving this best failed earlier
                    self.highscore = save_highscore(self.highscore)
        else:
            self.snake.pop()

    def draw(self):
        c = self.canvas
        c.delete("all")
        for x in range(COLS):
            for y in range(ROWS):
                if (x + y) % 2 == 0:
                    c.create_rectangle(x * CELL, y * CELL,
                                       (x + 1) * CELL, (y + 1) * CELL,
                                       fill=GRID, outline="")
        if self.apple:
            ax, ay = self.apple
            c.create_oval(ax * CELL + 4, ay * CELL + 4,
                          (ax + 1) * CELL - 4, (ay + 1) * CELL - 4,
                          fill=APPLE, outline="")
            c.create_rectangle(ax * CELL + 13, ay * CELL + 1,
                               ax * CELL + 17, ay * CELL + 7,
                               fill="#22c55e", outline="")
        snake_head, snake_body = theme_colors(datetime.date.today().weekday())
        for i, (x, y) in enumerate(self.snake):
            color = snake_head if i == 0 else snake_body
            pad = 2 if i == 0 else 4
            c.create_rectangle(x * CELL + pad, y * CELL + pad,
                               (x + 1) * CELL - pad, (y + 1) * CELL - pad,
                               fill=color, outline="")
        self.score_label.config(
            text=f"Score: {self.score}   Best: {self.highscore}")
        if self.paused:
            c.create_text(WIDTH // 2, HEIGHT // 2, text="PAUSED - press P",
                          fill=TEXT, font=("Helvetica", 20, "bold"))
        if not self.alive:
            c.create_text(WIDTH // 2, HEIGHT // 2 - 20,
                          text="YOU WIN!" if self.apple is None else "GAME OVER", fill=TEXT,
                          font=("Helvetica", 28, "bold"))
            c.create_text(WIDTH // 2, HEIGHT // 2 + 20,
                          text=f"Score: {self.score}  -  press R to restart",
                          fill=TEXT, font=("Helvetica", 14))

    def _cancel_tick(self):
        # Cancel the pending step instead of letting the timer keep
        # cycling while paused. Otherwise resuming could move the
        # snake almost immediately, before the player -- who cannot
        # queue a turn while paused -- has a chance to steer.
        if self._tick_id is not None:
            self.root.after_cancel(self._tick_id)
            self._tick_id = None

    def tick(self):
        self._tick_id = None
        if not self.paused:
            self.step()
            self.draw()
        if self.alive and not self.paused:
            self._tick_id = self.root.after(self.delay, self.tick)



if __name__ == "__main__":
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()
