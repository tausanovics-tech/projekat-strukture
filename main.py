"""Komandna linija: rješavanje lavirinta pomoću DFS, BFS i A*.

Primjeri:
    python main.py
    python main.py --size 81 --loops 0.1 --seed 7 --slika rezultat.png
    python main.py --fajl primjeri/mali.txt --tekst
    python main.py --benchmark
"""

import argparse

from lavirint.algorithms import ALGORITHMS, run
from lavirint.maze import Maze, generate_maze


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Rješavanje lavirinta pomoću DFS, BFS i A*.")
    p.add_argument("--size", type=int, default=41, help="dimenzija (neparan broj), podrazumijevano 41")
    p.add_argument("--seed", type=int, default=None, help="sjeme generatora slučajnih brojeva")
    p.add_argument("--loops", type=float, default=0.0,
                   help="udio uklonjenih zidova (0 = savršen lavirint, npr. 0.1 = sa petljama)")
    p.add_argument("--fajl", help="učitaj lavirint iz tekstualnog fajla (#, ., S, G)")
    p.add_argument("--algoritmi", nargs="+", choices=list(ALGORITHMS), default=list(ALGORITHMS))
    p.add_argument("--slika", help="sačuvaj sliku poređenja (PNG)")
    p.add_argument("--tekst", action="store_true", help="ispiši lavirint sa putem u konzoli")
    p.add_argument("--benchmark", action="store_true", help="pokreni eksperimentalna mjerenja")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if args.benchmark:
        from lavirint.benchmark import main as bench
        bench()
        return

    maze = Maze.from_file(args.fajl) if args.fajl else generate_maze(args.size, args.seed, args.loops)
    print(f"Lavirint {maze.height}x{maze.width}, prolaznih ćelija: {maze.open_cells()}\n")
    print(f"{'Algoritam':<10}{'Put (koraci)':>14}{'Prošireno':>12}{'Vrijeme (ms)':>15}")
    results = []
    for name in args.algoritmi:
        res = run(name, maze)
        results.append(res)
        length = res.path_length if res.found else "nema puta"
        print(f"{name:<10}{length:>14}{res.nodes_expanded:>12}{res.time_ms:>15.3f}")
        if args.tekst:
            print(maze.to_text(res.path), end="\n\n")

    if args.slika:
        from lavirint.visualize import save_comparison
        save_comparison(maze, results, args.slika)
        print(f"\nSlika sačuvana: {args.slika}")


if __name__ == "__main__":
    main()
