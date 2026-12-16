"""Algoritmi traženja puta kroz lavirint: DFS, BFS i A*.

Svi algoritmi vraćaju SearchResult sa pronađenim putem, redoslijedom
posjećenih ćelija i brojem proširenih čvorova, kako bi se mogli porediti.

Vremenska složenost (V = broj prolaznih ćelija, E <= 4V = broj grana):
    DFS  O(V + E)        stek (LIFO)
    BFS  O(V + E)        red (FIFO), collections.deque
    A*   O(E log V)      prioritetni red (binarni hip), heapq
"""

from __future__ import annotations

import heapq
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Callable

from .maze import Cell, Maze


@dataclass
class SearchResult:
    algorithm: str
    path: list[Cell]
    visited_order: list[Cell] = field(repr=False)
    time_ms: float = 0.0

    @property
    def found(self) -> bool:
        return bool(self.path)

    @property
    def path_length(self) -> int:
        """Broj koraka (grana) na putu."""
        return max(len(self.path) - 1, 0)

    @property
    def nodes_expanded(self) -> int:
        return len(self.visited_order)


def _reconstruct(parent: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    """Rekonstruiše put prateći roditelje od cilja do starta. O(dužina puta)."""
    if goal not in parent:
        return []
    path = []
    node: Cell | None = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def dfs(maze: Maze) -> tuple[list[Cell], list[Cell]]:
    """Pretraga u dubinu, iterativno sa eksplicitnim stekom.

    Iterativna verzija se koristi namjerno: rekurzija bi u velikim
    lavirintima premašila Pythonovo ograničenje dubine rekurzije.
    DFS nalazi neki put, ali ne garantuje najkraći.
    """
    start, goal = maze.start, maze.goal
    parent: dict[Cell, Cell | None] = {start: None}
    stack = [start]
    order: list[Cell] = []
    while stack:
        node = stack.pop()
        order.append(node)
        if node == goal:
            break
        for nxt in maze.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                stack.append(nxt)
    return _reconstruct(parent, goal), order


def bfs(maze: Maze) -> tuple[list[Cell], list[Cell]]:
    """Pretraga u širinu. U grafu sa jednakim težinama grana nalazi najkraći put."""
    start, goal = maze.start, maze.goal
    parent: dict[Cell, Cell | None] = {start: None}
    queue = deque([start])
    order: list[Cell] = []
    while queue:
        node = queue.popleft()
        order.append(node)
        if node == goal:
            break
        for nxt in maze.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                queue.append(nxt)
    return _reconstruct(parent, goal), order


def manhattan(a: Cell, b: Cell) -> int:
    """Menhetn rastojanje: dopustiva heuristika za kretanje u 4 smjera."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(maze: Maze, heuristic: Callable[[Cell, Cell], int] | None = None
          ) -> tuple[list[Cell], list[Cell]]:
    """A* pretraga: f(n) = g(n) + h(n).

    g(n) je dužina najboljeg poznatog puta od starta do n, a h(n) procjena
    rastojanja od n do cilja. Uz dopustivu i konzistentnu heuristiku
    (Menhetn rastojanje) A* nalazi najkraći put, a obično proširi manje
    čvorova od BFS-a. Zastarjeli unosi u hipu se preskaču ("lazy deletion").
    Kada heuristika nije zadata, Menhetn rastojanje se računa direktno
    (bez poziva funkcije), što smanjuje konstantni faktor u Pythonu.
    """
    start, goal = maze.start, maze.goal
    gr, gc = goal
    g: dict[Cell, int] = {start: 0}
    parent: dict[Cell, Cell | None] = {start: None}
    counter = 0
    h0 = heuristic(start, goal) if heuristic else manhattan(start, goal)
    heap = [(h0, 0, counter, start)]
    closed: set[Cell] = set()
    order: list[Cell] = []
    push, pop = heapq.heappush, heapq.heappop
    while heap:
        node = pop(heap)[3]
        if node in closed:
            continue
        closed.add(node)
        order.append(node)
        if node == goal:
            break
        new_g = g[node] + 1
        for nxt in maze.neighbors(node):
            if nxt in closed or new_g >= g.get(nxt, new_g + 1):
                continue
            g[nxt] = new_g
            parent[nxt] = node
            counter += 1
            h = heuristic(nxt, goal) if heuristic else abs(nxt[0] - gr) + abs(nxt[1] - gc)
            push(heap, (new_g + h, -new_g, counter, nxt))
    return (_reconstruct(parent, goal) if goal in closed else []), order


ALGORITHMS: dict[str, Callable[[Maze], tuple[list[Cell], list[Cell]]]] = {
    "DFS": dfs,
    "BFS": bfs,
    "A*": astar,
}


def run(name: str, maze: Maze) -> SearchResult:
    """Pokreće algoritam po imenu i mjeri vrijeme izvršavanja."""
    func = ALGORITHMS[name]
    t0 = time.perf_counter()
    path, order = func(maze)
    elapsed = (time.perf_counter() - t0) * 1000
    return SearchResult(name, path, order, elapsed)
