"""Hledání nejkratší cesty na 2D mřížce (gridu / v bludišti).

Skript ukazuje dva typické případy pathfindingu:

* **Část 1 – neohodnocené bludiště:** každý krok stojí stejně, proto na
  nejkratší cestu stačí BFS (prohledávání do šířky) s frontou ``deque``.
* **Část 2 – ohodnocená mapa terénu:** každá buňka má cenu průchodu,
  proto použijeme Dijkstrův algoritmus a A* s Manhattanskou heuristikou
  a porovnáme počet navštívených buněk i cenu nalezené cesty.

Spuštění::

    python bludiste_grid.py
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import heapq
import math

# Typové aliasy (Python 3.12 – klíčové slovo ``type``)
type Souradnice = tuple[int, int]  # (řádek, sloupec)
type Bludiste = list[str]  # každý řádek bludiště je jeden string
type Teren = list[list[int]]  # cena průchodu jednotlivými buňkami

# Čtyři směry pohybu zapsané jako posuny (dr, dc): nahoru, dolů, vlevo, vpravo.
# Pořadí směrů rozhoduje, kterou z více stejně dlouhých cest BFS najde první.
SMERY: tuple[Souradnice, ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))

# ---------------------------------------------------------------------------
# Společné pomocné funkce pro práci s mřížkou
# ---------------------------------------------------------------------------


def sousedi(pozice: Souradnice, radky: int, sloupce: int) -> list[Souradnice]:
    """Vrátí sousedy v 4 směrech, kteří leží uvnitř mřížky."""
    radek, sloupec = pozice
    return [
        (radek + dr, sloupec + dc)
        for dr, dc in SMERY
        if 0 <= radek + dr < radky and 0 <= sloupec + dc < sloupce
    ]


def rekonstruuj_cestu(
    predchudce: dict[Souradnice, Souradnice],
    start: Souradnice,
    cil: Souradnice,
) -> list[Souradnice]:
    """Poskládá cestu ze startu do cíle zpětným procházením předchůdců."""
    cesta: list[Souradnice] = [cil]
    while cesta[-1] != start:
        cesta.append(predchudce[cesta[-1]])
    cesta.reverse()
    return cesta


# ---------------------------------------------------------------------------
# Část 1: Neohodnocené bludiště – BFS
# ---------------------------------------------------------------------------

BLUDISTE: Bludiste = [
    "###########",
    "#S..#.....#",
    "#.#.#.###.#",
    "#.#...#...#",
    "#.#####.#.#",
    "#.......#.#",
    "#.#####.#.#",
    "#.....#.#C#",
    "###########",
]


def najdi(bludiste: Bludiste, znak: str) -> Souradnice:
    """Najde souřadnice prvního výskytu znaku (např. 'S' nebo 'C')."""
    for radek, obsah in enumerate(bludiste):
        sloupec = obsah.find(znak)
        if sloupec != -1:
            return (radek, sloupec)
    raise ValueError(f"V bludišti chybí znak {znak!r}.")


def bfs(
    bludiste: Bludiste,
    start: Souradnice,
    cil: Souradnice,
) -> list[Souradnice] | None:
    """Najde nejkratší cestu bludištěm pomocí BFS.

    Vrací seznam buněk od ``start`` po ``cil``, nebo ``None``, pokud cesta
    neexistuje. Stěny jsou znak ``#``, průchod ``.``.
    """
    radky, sloupce = len(bludiste), len(bludiste[0])

    fronta: deque[Souradnice] = deque([start])
    vzdalenost: dict[Souradnice, int] = {start: 0}
    predchudce: dict[Souradnice, Souradnice] = {}

    while fronta:
        aktualni = fronta.popleft()

        if aktualni == cil:
            return rekonstruuj_cestu(predchudce, start, cil)

        for soused in sousedi(aktualni, radky, sloupce):
            if bludiste[soused[0]][soused[1]] == "#":
                continue  # stěna
            if soused in vzdalenost:
                continue  # už jsme tu byli (BFS navštěvuje každou buňku jednou)

            vzdalenost[soused] = vzdalenost[aktualni] + 1
            predchudce[soused] = aktualni
            fronta.append(soused)

    return None


def vykresli_bludiste(
    bludiste: Bludiste,
    cesta: list[Souradnice] | None,
) -> str:
    """Vykreslí bludiště jako text a nalezenou cestu označí znakem 'o'."""
    mrizka = [list(radek) for radek in bludiste]
    if cesta is not None:
        for radek, sloupec in cesta[1:-1]:  # start a cíl necháme jako S a C
            mrizka[radek][sloupec] = "o"
    return "\n".join("".join(radek) for radek in mrizka)


# ---------------------------------------------------------------------------
# Část 2: Ohodnocená mapa terénu – Dijkstra a A*
# ---------------------------------------------------------------------------

# Cena průchodu buňkou (1 = levný terén, 9 = drahý terén). Buňky nejsou
# neprostupné, jen drahé – algoritmus se jim proto snaží vyhnout.
TEREN: Teren = [
    [1, 1, 1, 1, 1, 9, 1, 1, 1, 1],
    [1, 9, 9, 9, 1, 9, 1, 9, 9, 1],
    [1, 9, 1, 1, 1, 1, 1, 1, 9, 1],
    [1, 9, 1, 9, 9, 9, 9, 1, 9, 1],
    [1, 1, 1, 9, 1, 1, 1, 1, 9, 1],
    [9, 9, 1, 9, 1, 9, 9, 9, 9, 1],
    [1, 1, 1, 9, 1, 1, 1, 1, 1, 1],
    [1, 9, 9, 9, 9, 9, 9, 9, 9, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]


@dataclass
class Vysledek:
    """Výsledek hledání cesty v ohodnoceném terénu."""

    cena: int  # součet cen vstupních buněk (start se neplatí)
    cesta: list[Souradnice]
    navstiveno: int  # počet buněk vyjmutých z prioritní fronty


def manhattanska(a: Souradnice, b: Souradnice) -> int:
    """Manhattanská vzdálenost – odhad ceny cesty mezi dvěma buňkami.

    Pro pohyb po 4 směrech je to nejmenší možný počet kroků, který mezi
    buňkami existuje, takže heuristika nikdy nepřestřelí (je přípustná),
    pokud každý krok stojí alespoň 1.
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def dijkstra(teren: Teren, start: Souradnice, cil: Souradnice) -> Vysledek | None:
    """Dijkstrův algoritmus na mřížce s cenami průchodu buněk."""
    radky, sloupce = len(teren), len(teren[0])

    cena: dict[Souradnice, int] = {start: 0}
    predchudce: dict[Souradnice, Souradnice] = {}
    fronta: list[tuple[int, Souradnice]] = [(0, start)]
    uzavrene: set[Souradnice] = set()
    navstiveno = 0

    while fronta:
        aktualni_cena, aktualni = heapq.heappop(fronta)

        if aktualni in uzavrene:
            continue  # starší, dražší záznam pro tuto buňku
        uzavrene.add(aktualni)
        navstiveno += 1

        if aktualni == cil:
            return Vysledek(
                cena=aktualni_cena,
                cesta=rekonstruuj_cestu(predchudce, start, cil),
                navstiveno=navstiveno,
            )

        for soused in sousedi(aktualni, radky, sloupce):
            nova_cena = aktualni_cena + teren[soused[0]][soused[1]]
            if nova_cena < cena.get(soused, math.inf):
                cena[soused] = nova_cena
                predchudce[soused] = aktualni
                heapq.heappush(fronta, (nova_cena, soused))

    return None


def a_star(teren: Teren, start: Souradnice, cil: Souradnice) -> Vysledek | None:
    """A* na mřížce: Dijkstra řízený Manhattanskou heuristikou."""
    radky, sloupce = len(teren), len(teren[0])

    g_skore: dict[Souradnice, int] = {start: 0}
    predchudce: dict[Souradnice, Souradnice] = {}
    # Prioritní fronta řadí podle f = g + h; g slouží jen k rozbití shod.
    fronta: list[tuple[int, int, Souradnice]] = [
        (manhattanska(start, cil), 0, start)
    ]
    uzavrene: set[Souradnice] = set()
    navstiveno = 0

    while fronta:
        _, aktualni_g, aktualni = heapq.heappop(fronta)

        if aktualni in uzavrene:
            continue
        uzavrene.add(aktualni)
        navstiveno += 1

        if aktualni == cil:
            return Vysledek(
                cena=aktualni_g,
                cesta=rekonstruuj_cestu(predchudce, start, cil),
                navstiveno=navstiveno,
            )

        for soused in sousedi(aktualni, radky, sloupce):
            nove_g = aktualni_g + teren[soused[0]][soused[1]]
            if nove_g < g_skore.get(soused, math.inf):
                g_skore[soused] = nove_g
                predchudce[soused] = aktualni
                heapq.heappush(
                    fronta,
                    (nove_g + manhattanska(soused, cil), nove_g, soused),
                )

    return None


def vykresli_teren(teren: Teren, cesta: list[Souradnice]) -> str:
    """Vykreslí ceny terénu; buňky na nalezené cestě označí znakem '*'."""
    na_ceste = set(cesta)
    radky: list[str] = []
    for radek, ceny in enumerate(teren):
        bunky = [
            " *" if (radek, sloupec) in na_ceste else f"{cena:2d}"
            for sloupec, cena in enumerate(ceny)
        ]
        radky.append(" ".join(bunky))
    return "\n".join(radky)


# ---------------------------------------------------------------------------
# Ukázkový běh
# ---------------------------------------------------------------------------


def main() -> None:
    print("=" * 55)
    print("ČÁST 1: Neohodnocené bludiště – BFS")
    print("=" * 55)

    start = najdi(BLUDISTE, "S")
    cil = najdi(BLUDISTE, "C")
    cesta = bfs(BLUDISTE, start, cil)

    if cesta is None:
        print("Cesta z S do C neexistuje.")
    else:
        print(f"Start: {start}, cíl: {cil}")
        print(f"Nejmenší počet kroků: {len(cesta) - 1}")
        print()
        print(vykresli_bludiste(BLUDISTE, cesta))

    print()
    print("=" * 55)
    print("ČÁST 2: Ohodnocená mapa terénu – Dijkstra vs. A*")
    print("=" * 55)

    start_teren: Souradnice = (0, 0)
    cil_teren: Souradnice = (len(TEREN) - 1, len(TEREN[0]) - 1)

    vysledek_dijkstra = dijkstra(TEREN, start_teren, cil_teren)
    vysledek_a_star = a_star(TEREN, start_teren, cil_teren)

    if vysledek_dijkstra is None or vysledek_a_star is None:
        print("Cesta neexistuje.")
        return

    print(f"Start: {start_teren}, cíl: {cil_teren}")
    print("Cena cesty = součet cen vstupních buněk (start se neplatí).\n")
    print(f"{'Algoritmus':<12}{'Cena cesty':>12}{'Navštívené buňky':>20}")
    print("-" * 44)
    print(
        f"{'Dijkstra':<12}{vysledek_dijkstra.cena:>12}"
        f"{vysledek_dijkstra.navstiveno:>20}"
    )
    print(
        f"{'A*':<12}{vysledek_a_star.cena:>12}"
        f"{vysledek_a_star.navstiveno:>20}"
    )

    rozdil = vysledek_dijkstra.navstiveno - vysledek_a_star.navstiveno
    if rozdil > 0:
        usetreno = 100.0 * rozdil / vysledek_dijkstra.navstiveno
        print(
            f"\nA* prozkoumal o {usetreno:.0f} % buněk méně "
            "a našel stejně drahou cestu."
        )
    elif rozdil == 0:
        print("\nOba algoritmy prozkoumaly stejný počet buněk při stejné ceně.")
    else:
        print("\nA* prozkoumal více buněk, ale cena cesty je stejná.")

    # Kontrola správnosti: cena musí odpovídat součtu cen buněk na cestě
    # a oba algoritmy musí najít stejně drahou (tj. optimální) cestu.
    assert vysledek_dijkstra.cena == sum(
        TEREN[radek][sloupec] for radek, sloupec in vysledek_dijkstra.cesta[1:]
    )
    assert vysledek_a_star.cena == vysledek_dijkstra.cena

    print("\nCesta nalezená Dijkstrou (* = cesta, čísla = cena průchodu):")
    print(vykresli_teren(TEREN, vysledek_dijkstra.cesta))


if __name__ == "__main__":
    main()
