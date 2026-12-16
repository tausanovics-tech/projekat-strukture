# Rješavanje problema lavirinta pomoću algoritama traženja DFS, BFS i A*

Projekat iz predmeta **Strukture podataka i algoritmi**, Univerzitet Donja Gorica.
Autor: Stefan Taušanović (25/040)

Program generiše slučajne lavirinte (ili ih učitava iz fajla), rješava ih pomoću
tri algoritma traženja i poredi ih po dužini pronađenog puta, broju proširenih
čvorova i vremenu izvršavanja.

| Algoritam | Struktura podataka | Vremenska složenost | Najkraći put |
|-----------|--------------------|---------------------|--------------|
| DFS       | stek (LIFO)        | O(V + E)            | ne           |
| BFS       | red (FIFO), `deque`| O(V + E)            | da           |
| A*        | binarni hip, `heapq` | O(E log V)        | da (Menhetn heuristika) |

## Pokretanje

Potreban je Python 3.10 ili noviji.

```bash
pip install -r requirements.txt

python main.py                                   # slučajni lavirint 41x41
python main.py --size 81 --loops 0.1 --seed 7 --slika rezultat.png
python main.py --fajl primjeri/mali.txt --tekst  # lavirint iz fajla, ispis u konzoli
python main.py --benchmark                       # mjerenja i grafikoni u rezultati/
python -m pytest                                 # testovi
```

Opcije:

- `--size` dimenzija lavirinta (neparan broj, podrazumijevano 41)
- `--seed` sjeme generatora, za ponovljive rezultate
- `--loops` udio uklonjenih unutrašnjih zidova (0 = savršen lavirint sa jednim putem, 0.1 = lavirint sa petljama)
- `--algoritmi` koje algoritme pokrenuti (`DFS BFS A*`)
- `--slika` čuva sliku poređenja algoritama
- `--tekst` ispisuje lavirint sa pronađenim putem (`*`) u konzoli

Format fajla lavirinta: `#` zid, `.` prolaz, `S` start, `G` cilj.

## Struktura projekta

```
lavirint/
  maze.py        predstavljanje lavirinta kao grafa, generisanje, učitavanje iz fajla
  algorithms.py  DFS, BFS, A*, mjerenje vremena
  visualize.py   crtanje lavirinta i rezultata (matplotlib)
  benchmark.py   eksperimentalno poređenje na lavirintima različitih veličina
tests/           automatski testovi (pytest)
primjeri/        primjer lavirinta u tekstualnom formatu
rezultati/       CSV sa mjerenjima i grafikoni
main.py          komandna linija
```

## Napomena o korišćenju AI alata

Kod i dokumentacija napisani su uz pomoć AI alata Claude (Anthropic), u skladu
sa zahtjevom predmeta da se korišćenje AI alata jasno naznači.
