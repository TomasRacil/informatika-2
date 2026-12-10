"""Problém N dam – backtracking (Python 3.12).

Skript doplňuje ``README.md``. Na šachovnici ``n x n`` hledá všechna
rozestavení ``n`` dam tak, aby se žádné dvě navzájem neohrožovaly – tedy
nesdílely řádek, sloupec ani diagonálu.

Backtracking znamená „zkus volbu, rekurzivně pokračuj, a když to nevyjde,
vezmi volbu zpět“:

1. dámy umisťujeme po řádcích, takže konflikt řádku nemůže nastat,
2. pro každý sloupec ověříme, zda tam dámu lze postavit,
3. pokud ano, zapíšeme ji a rekurzí řešíme další řádek,
4. po návratu z rekurze dámu odebereme (``pop``) a zkoušíme další sloupec.

Pro ``n = 4`` existují 2 řešení, pro ``n = 8`` celkem 92 řešení.

Spuštění::

    python main.py
"""

from __future__ import annotations

import string
import time


def je_bezpecne(umisteni: list[int], radek: int, sloupec: int) -> bool:
    """Ověří, zda lze dámu postavit na ``sloupec`` v řádku ``radek``.

    :param umisteni: Již umístěné dámy; ``umisteni[r]`` je sloupec dámy
        v řádku ``r``. Obsahuje jen řádky ``0 .. radek-1``.
    :param radek: Řádek, kam chceme dámu postavit.
    :param sloupec: Zkoušený sloupec.
    :return: ``True``, pokud dámu žádná z dosud umístěných dam neohrožuje.

    Řádek kontrolovat nemusíme (dámy plníme po řádcích), stačí sloupec
    a obě diagonály. Pro dámu na ``(r, s)`` a novou na ``(radek, sloupec)``
    leží na stejné diagonále právě tehdy, když
    ``abs(s - sloupec) == radek - r``.
    """
    for r, s in enumerate(umisteni):
        if s == sloupec:
            return False  # stejný sloupec
        if abs(s - sloupec) == radek - r:
            return False  # stejná diagonála
    return True


def res_n_dam(n: int) -> list[list[int]]:
    """Vrátí **všechna** řešení problému ``n`` dam.

    :param n: Velikost šachovnice (``n >= 1``).
    :return: Seznam řešení; každé řešení je seznam délek ``n``, kde
        ``reseni[radek]`` je sloupec dámy v tomto řádku.
    :raises ValueError: Pokud je ``n`` menší než 1.

    Časová složitost je v nejhorším případě exponenciální, ale díky
    prořezávání (neplatná částečná rozestavení se dál nerozvíjejí) je
    prakticky zvládnutelná řádově do ``n = 12``.
    """
    if n < 1:
        raise ValueError(f"Šachovnice musí mít aspoň 1 řádek, dostal jsem {n}.")

    reseni: list[list[int]] = []
    umisteni: list[int] = []  # umisteni[radek] = sloupec dámy

    def backtrack(radek: int) -> None:
        """Doplní dámy do řádků ``radek .. n-1``; volá se rekurzivně."""
        if radek == n:
            # Všechny řádky obsazené – máme platné řešení.
            reseni.append(umisteni.copy())
            return

        for sloupec in range(n):
            if not je_bezpecne(umisteni, radek, sloupec):
                continue  # slepá ulička, tuto volbu přeskočíme

            umisteni.append(sloupec)      # 1. zkus volbu
            backtrack(radek + 1)          # 2. rekurze na zbytek šachovnice
            umisteni.pop()                # 3. krok zpět (undo)

    backtrack(0)
    return reseni


def vykresli_sachovnici(damy: list[int]) -> str:
    """Vykreslí šachovnici jako text; ``damy[radek]`` je sloupec dámy.

    Prázdná políčka jsou ``.``, dámy ``D``. Řádky jsou číslované od 1,
    sloupce písmeny ``a``, ``b``, ``c``, ...
    """
    n = len(damy)
    if n > len(string.ascii_lowercase):
        raise ValueError("Vykreslení podporuje nejvýše 26 sloupců.")

    radky = ["    " + " ".join(string.ascii_lowercase[:n])]
    for radek in range(n):
        bunky = " ".join("D" if damy[radek] == sloupec else "." for sloupec in range(n))
        radky.append(f"{radek + 1:>3} {bunky}")
    return "\n".join(radky)


def main() -> None:
    # --- 1. Všechna řešení pro n = 4 --------------------------------------
    n = 4
    reseni = res_n_dam(n)
    print(f"Problém {n} dam: nalezeno {len(reseni)} řešení.")
    print("(seznam udává sloupec dámy pro řádky 1..4, indexováno od 0)\n")

    for i, damy in enumerate(reseni, start=1):
        print(f"Řešení {i}: {damy}")
        print(vykresli_sachovnici(damy))
        print()

    # --- 2. Počet řešení pro n = 1..8 -------------------------------------
    print("Počet řešení a doba výpočtu pro n = 1..8:")
    for n in range(1, 9):
        start = time.perf_counter()
        pocet = len(res_n_dam(n))
        cas = time.perf_counter() - start
        print(f"  n = {n}: {pocet:>3} řešení   ({cas * 1000:6.2f} ms)")

    # --- 3. Výslovně pro n = 8 --------------------------------------------
    pocet_8 = len(res_n_dam(8))
    print(f"\nPočet všech řešení pro n = 8: {pocet_8}")
    print("  (z toho 12 tříd souměrnosti – zrcadlení a rotace dávají stejná řešení)")
    print("\nPoznámka: n = 2 a n = 3 řešení nemají, i když se to na první")
    print("pohled nezdá – backtracking to zjistí projitím všech možností.")


if __name__ == "__main__":
    main()
