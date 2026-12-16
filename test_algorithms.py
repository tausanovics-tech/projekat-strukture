import pytest

from lavirint.algorithms import ALGORITHMS, run
from lavirint.maze import Maze, generate_maze

MALI = """
#########
#S..#...#
#.#.#.#.#
#.#...#.#
#.#####.#
#.......#
#######G#
"""

ZATVOREN = """
#####
#S#G#
#####
"""


def is_valid_path(maze: Maze, path) -> bool:
    if not path or path[0] != maze.start or path[-1] != maze.goal:
        return False
    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        if abs(r1 - r2) + abs(c1 - c2) != 1 or not maze.is_open((r2, c2)):
            return False
    return True


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_pronalazi_ispravan_put(name):
    maze = Maze.from_text(MALI)
    res = run(name, maze)
    assert is_valid_path(maze, res.path)


def test_bfs_i_astar_nalaze_najkraci_put():
    maze = Maze.from_text(MALI)
    assert run("BFS", maze).path_length == 11
    assert run("A*", maze).path_length == 11


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_nema_puta(name):
    res = run(name, Maze.from_text(ZATVOREN))
    assert not res.found and res.path_length == 0


@pytest.mark.parametrize("seed", range(10))
def test_slucajni_lavirinti(seed):
    maze = generate_maze(41, seed=seed, loop_ratio=0.1)
    results = {name: run(name, maze) for name in ALGORITHMS}
    for res in results.values():
        assert is_valid_path(maze, res.path)
    assert results["A*"].path_length == results["BFS"].path_length
    assert results["DFS"].path_length >= results["BFS"].path_length
    assert results["A*"].nodes_expanded <= results["BFS"].nodes_expanded


def test_savrsen_lavirint_ima_jedinstven_put():
    maze = generate_maze(31, seed=3)
    lengths = {run(name, maze).path_length for name in ALGORITHMS}
    assert len(lengths) == 1


def test_neispravna_dimenzija():
    with pytest.raises(ValueError):
        generate_maze(20)
