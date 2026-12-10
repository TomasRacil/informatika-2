"""Faktoriál – rekurzivní a iterativní výpočet (Python 3.12).

Skript doplňuje ``README.md`` a ukazuje tři věci:

1. rekurzivní zápis faktoriálu (základní případ + rekurzivní krok),
2. stejný výpočet cyklem a porovnání času i výsledků,
3. chování rekurze na hranici zásobníku – ``sys.getrecursionlimit()``,
   ``sys.setrecursionlimit()`` a výjimku ``RecursionError``.

Spuštění::

    python main.py
"""

from __future__ import annotations

import statistics
import sys
import time
from collections.abc import Callable


def faktorial(n: int) -> int:
    """Vrátí ``n!`` spočítaný **rekurzivně**.

    :param n: Nezáporné celé číslo.
    :return: Součin ``1 * 2 * ... * n``; pro ``n = 0`` vrací ``1``.
    :raises ValueError: Pokud je ``n`` záporné.
    :raises RecursionError: Pokud se rekurze zanoří hlouběji než limit.

    Rekurze se zanoří přesně ``n + 1`` úrovní, takže s výchozím limitem
    1000 selže už u ``n = 1000``.
    """
    if n < 0:
        raise ValueError(f"Faktoriál není definován pro záporné číslo ({n}).")

    if n <= 1:
        # Základní případ: 0! = 1! = 1 – tady rekurze končí.
        return 1

    # Rekurzivní krok: n! = n * (n-1)!
    return n * faktorial(n - 1)


def faktorial_iterativni(n: int) -> int:
    """Vrátí ``n!`` spočítaný **cyklem** – bez rekurze, v O(1) paměti navíc.

    :param n: Nezáporné celé číslo.
    :return: Součin ``1 * 2 * ... * n``; pro ``n = 0`` vrací ``1``.
    :raises ValueError: Pokud je ``n`` záporné.
    """
    if n < 0:
        raise ValueError(f"Faktoriál není definován pro záporné číslo ({n}).")

    vysledek = 1
    for i in range(2, n + 1):
        vysledek *= i
    return vysledek


def zmer_cas(funkce: Callable[[], object], opakovani: int = 5) -> float:
    """Vrátí medián doby běhu ``funkce`` v sekundách.

    Měří se ``time.perf_counter()`` a bere medián z několika běhů, aby
    výsledek nezkreslil jeden zásah plánovače procesů.
    """
    casy: list[float] = []
    for _ in range(opakovani):
        start = time.perf_counter()
        funkce()
        casy.append(time.perf_counter() - start)
    return statistics.median(casy)


def zjisti_dostupnou_hloubku() -> int:
    """Změří, kolik zanořených volání se ještě vejde do limitu rekurze.

    Funkce se volá tak dlouho, dokud interpret nevyhodí ``RecursionError``.
    Čítač v uzávěru si pamatuje, v jaké hloubce k tomu došlo – hodnota je
    vždy o několik málo volání menší než ``sys.getrecursionlimit()``,
    protože část zásobníku už zabírá spuštěný program.
    """
    hloubka = 0

    def sonda() -> None:
        nonlocal hloubka
        hloubka += 1
        sonda()

    try:
        sonda()
    except RecursionError:
        return hloubka


def main() -> None:
    # --- 1. Stejný výsledek dvěma způsoby ---------------------------------
    print("Faktoriál pro n = 0..10:")
    print(f"{'n':>3}  {'rekurzivně':>12}  {'iterativně':>12}")
    for n in range(11):
        print(f"{n:>3}  {faktorial(n):>12,}  {faktorial_iterativni(n):>12,}")

    # --- 2. Srovnání času --------------------------------------------------
    n = 800
    t_rek = zmer_cas(lambda: faktorial(n), opakovani=50)
    t_it = zmer_cas(lambda: faktorial_iterativni(n), opakovani=50)

    print(f"\nVýpočet {n}! (medián z 50 běhů):")
    print(f"  rekurze:  {t_rek * 1e6:8.1f} µs")
    print(f"  cyklus:   {t_it * 1e6:8.1f} µs")
    print(f"  rekurze je {t_rek / t_it:4.1f}× pomalejší – platí se režie volání funkcí.")

    # --- 3. Limit rekurze --------------------------------------------------
    limit = sys.getrecursionlimit()
    print(f"\nLimit rekurze: sys.getrecursionlimit() = {limit}")
    print(f"  reálně dosažitelná hloubka: {zjisti_dostupnou_hloubku()} volání")
    print("  (limit platí pro celý zásobník, část už zabírá spuštěný skript)")

    velke_n = 1200
    print(f"\nRekurzivní {velke_n}! s limitem {limit}:")
    try:
        faktorial(velke_n)
    except RecursionError as chyba:
        print(f"  RecursionError: {chyba}")
    else:
        print("  bez chyby – limit je vyšší, než jsme čekali")

    # Dočasné zvýšení limitu. POZOR: příliš vysoká hodnota (statisíce) může
    # vyčerpat paměť a shodit celý interpret – Python pak nevyhodí
    # RecursionError, ale proces spadne. Proto limit vždy vracíme zpět.
    novy_limit = 2500
    sys.setrecursionlimit(novy_limit)
    try:
        vysledek = faktorial(velke_n)
        print(f"  po sys.setrecursionlimit({novy_limit}): hotovo, "
              f"{velke_n}! má {len(str(vysledek))} číslic")
    finally:
        sys.setrecursionlimit(limit)

    print(f"  limit vrácen na {sys.getrecursionlimit()}")
    print(f"  iterativní {velke_n}! má stejný počet číslic: "
          f"{len(str(faktorial_iterativni(velke_n)))}, ale žádný limit neřeší.")


if __name__ == "__main__":
    main()
