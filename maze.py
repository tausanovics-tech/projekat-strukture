"""Predstavljanje lavirinta kao mreže (grafa) i generisanje slučajnih lavirinata.

Lavirint je pravougaona mreža ćelija. Svaka ćelija je ili zid ili prolaz.
Prolazne ćelije su čvorovi grafa, a dvije susjedne prolazne ćelije
(gore, desno, dolje, lijevo) povezane su granom težine 1.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

Cell = tuple[int, int]

WALL_CHAR = "#"
OPEN_CHAR = "."
START_CHAR = "S"
GOAL_CHAR = "G"

DIRECTIONS: tuple[Cell, ...] = ((-1, 0), (0, 1), (1, 0), (0, -1))


@dataclass
class Maze:
    """Lavirint zadat matricom zidova, početnom i ciljnom ćelijom."""

    walls: list[list[bool]]
    start: Cell
    goal: Cell

    @property
    def height(self) -> int:
        return len(self.walls)

    @property
    def width(self) -> int:
        return len(self.walls[0])

    def is_open(self, cell: Cell) -> bool:
        r, c = cell
        return 0 <= r < self.height and 0 <= c < self.width and not self.walls[r][c]

    def neighbors(self, cell: Cell) -> Iterator[Cell]:
        """Vraća prolazne susjede ćelije. Složenost O(1) po pozivu."""
        r, c = cell
        walls, h, w = self.walls, self.height, self.width
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and not walls[nr][nc]:
                yield (nr, nc)

    def open_cells(self) -> int:
        return sum(not cell for row in self.walls for cell in row)

    @classmethod
    def from_text(cls, text: str) -> "Maze":
        """Učitava lavirint iz teksta: '#' zid, '.' prolaz, 'S' start, 'G' cilj."""
        lines = [line.rstrip("\n") for line in text.strip().splitlines()]
        if not lines:
            raise ValueError("Prazan lavirint.")
        width = max(len(line) for line in lines)
        walls: list[list[bool]] = []
        start = goal = None
        for r, line in enumerate(lines):
            row = []
            for c, ch in enumerate(line.ljust(width, WALL_CHAR)):
                if ch == START_CHAR:
                    start = (r, c)
                elif ch == GOAL_CHAR:
                    goal = (r, c)
                elif ch not in (WALL_CHAR, OPEN_CHAR):
                    raise ValueError(f"Nepoznat znak '{ch}' u redu {r + 1}.")
                row.append(ch == WALL_CHAR)
            walls.append(row)
        if start is None or goal is None:
            raise ValueError("Lavirint mora imati start (S) i cilj (G).")
        return cls(walls, start, goal)

    @classmethod
    def from_file(cls, path: str | Path) -> "Maze":
        return cls.from_text(Path(path).read_text(encoding="utf-8"))

    def to_text(self, path: list[Cell] | None = None) -> str:
        on_path = set(path or [])
        lines = []
        for r in range(self.height):
            chars = []
            for c in range(self.width):
                if (r, c) == self.start:
                    chars.append(START_CHAR)
                elif (r, c) == self.goal:
                    chars.append(GOAL_CHAR)
                elif self.walls[r][c]:
                    chars.append(WALL_CHAR)
                elif (r, c) in on_path:
                    chars.append("*")
                else:
                    chars.append(OPEN_CHAR)
            lines.append("".join(chars))
        return "\n".join(lines)


def generate_maze(size: int, seed: int | None = None, loop_ratio: float = 0.0) -> Maze:
    """Generiše kvadratni lavirint dimenzije size x size (size mora biti neparan).

    Koristi se iterativni algoritam "recursive backtracker" (slučajni DFS),
    koji pravi savršen lavirint: između bilo koje dvije ćelije postoji tačno
    jedan put. Parametar loop_ratio (0 do 1) zatim uklanja dio unutrašnjih
    zidova, pa nastaju petlje i više mogućih puteva. Tek tada se vidi razlika
    između algoritama koji nalaze najkraći put (BFS, A*) i onih koji ne (DFS).
    Složenost generisanja: O(size^2).
    """
    if size < 5 or size % 2 == 0:
        raise ValueError("Dimenzija mora biti neparan broj >= 5.")
    rng = random.Random(seed)
    walls = [[True] * size for _ in range(size)]

    start: Cell = (1, 1)
    walls[1][1] = False
    stack = [start]
    while stack:
        r, c = stack[-1]
        candidates = [
            (r + 2 * dr, c + 2 * dc, r + dr, c + dc)
            for dr, dc in DIRECTIONS
            if 0 < r + 2 * dr < size - 1 and 0 < c + 2 * dc < size - 1
            and walls[r + 2 * dr][c + 2 * dc]
        ]
        if not candidates:
            stack.pop()
            continue
        nr, nc, wr, wc = rng.choice(candidates)
        walls[wr][wc] = False
        walls[nr][nc] = False
        stack.append((nr, nc))

    if loop_ratio > 0:
        removable = [
            (r, c)
            for r in range(1, size - 1)
            for c in range(1, size - 1)
            if walls[r][c]
            and ((r % 2 == 1 and c % 2 == 0) or (r % 2 == 0 and c % 2 == 1))
        ]
        rng.shuffle(removable)
        for r, c in removable[: int(len(removable) * loop_ratio)]:
            walls[r][c] = False

    return Maze(walls, start, (size - 2, size - 2))
