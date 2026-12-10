"""Fibonacciho posloupnost – naivní rekurze vs. memoizace (Python 3.12).

Skript doplňuje ``README.md`` a ukazuje, proč je naivní rekurzivní výpočet
Fibonacciho čísel nepoužitelný a jak ho spraví dekorátor
``@functools.cache``:

* ``fibonacci(n)`` – doslovný přepis definice, složitost O(2^n),
* ``fibonacci_cached(n)`` – stejný předpis s pamětí výsledků, O(n),
* ``fibonacci_iterativni(n)`` – cyklus v O(n) čase a O(1) paměti.

Spuštění::

    python main.py

Pozor: naivní verze se používá jen do ``n = 30``. Pro ``n = 40`` už běží
desítky sekund a pro ``n = 50`` prakticky neskončí.
"""

from __future__ import annotations

import functools
import statistics
import time
from collections.abc import Callable


def fibonacci(n: int) -> int:
    """Vrátí ``n``-tý člen Fibonacciho posloupnosti – **naivně rekurzivně**.

    :param n: Index členu, ``n >= 0``.
    :return: ``fib(0) = 0``, ``fib(1) = 1``, dál součet dvou předchozích.
    :raises ValueError: Pokud je ``n`` záporné.

    Složitost je exponenciální, O(2^n): strom volání se větví a stejné
    hodnoty se počítají mnohokrát. Už ``fib(30)`` stojí přes 2,5 milionu
    volání funkcí.
    """
    if n < 0:
        raise ValueError(f"Fibonacciho číslo je definováno pro n >= 0, dostal jsem {n}.")
    if n < 2:
        # Základní případy: fib(0) = 0, fib(1) = 1.
        return n
    # Rekurzivní krok: fib(n) = fib(n-1) + fib(n-2)
    return fibonacci(n - 1) + fibonacci(n - 2)


@functools.cache
def fibonacci_cached(n: int) -> int:
    """Stejný předpis jako :func:`fibonacci`, ale s **memoizací**.

    ``@functools.cache`` (Python 3.9+) je zkratka pro
    ``@lru_cache(maxsize=None)``: výsledek pro každé ``n`` se uloží a při
    dalším volání se vrátí z paměti. Každé ``n`` se tak spočítá jen jednou
    a složitost spadne z O(2^n) na O(n).

    Cache je globální pro celý proces, proto se v benchmarku maže metodou
    ``fibonacci_cached.cache_clear()``. Hloubka rekurze zůstává ``n`` –
    memoizace zrychluje, ale ``RecursionError`` neodstraní.
    """
    if n < 2:
        return n
    return fibonacci_cached(n - 1) + fibonacci_cached(n - 2)


def fibonacci_iterativni(n: int) -> int:
    """Vrátí ``n``-tý člen posloupnosti **cyklem** – O(n) času, O(1) paměti.

    Tohle je varianta, kterou byste měli použít v praxi: nepotřebuje
    zásobník, takže zvládne i ``n = 100_000``.
    """
    if n < 0:
        raise ValueError(f"Fibonacciho číslo je definováno pro n >= 0, dostal jsem {n}.")
    predchozi, aktualni = 0, 1
    for _ in range(n):
        predchozi, aktualni = aktualni, predchozi + aktualni
    return predchozi


def zmer_cas(funkce: Callable[[], object], opakovani: int = 3) -> float:
    """Vrátí medián doby běhu ``funkce`` v sekundách (``time.perf_counter``)."""
    casy: list[float] = []
    for _ in range(opakovani):
        start = time.perf_counter()
        funkce()
        casy.append(time.perf_counter() - start)
    return statistics.median(casy)


def na_cas(sekundy: float) -> str:
    """Převede sekundy na čitelný řetězec (µs / ms / s)."""
    if sekundy < 1e-3:
        return f"{sekundy * 1e6:.1f} µs"
    if sekundy < 1:
        return f"{sekundy * 1e3:.1f} ms"
    return f"{sekundy:.2f} s"


def main() -> None:
    # --- 1. Malé hodnoty: všechny tři varianty musí souhlasit --------------
    print("Prvních 15 členů Fibonacciho posloupnosti (index 0..14):")
    for n in range(15):
        print(
            f"  fib({n:>2}) = {fibonacci(n):>3}"
            f"   cache: {fibonacci_cached(n):>3}"
            f"   cyklus: {fibonacci_iterativni(n):>3}"
        )

    # --- 2. Jak roste čas naivní rekurze -----------------------------------
    print("\nMěření (medián ze 3 běhů):")
    print(f"{'n':>3}  {'naivní rekurze':>15}  {'s @cache':>10}  {'zrychlení':>12}")
    for n in (20, 25, 30):
        def s_cache(n: int = n) -> int:
            # Cache mažeme uvnitř měřené funkce, aby se nepočítalo s teplou
            # pamětí z předchozího běhu.
            fibonacci_cached.cache_clear()
            return fibonacci_cached(n)

        t_naivni = zmer_cas(lambda n=n: fibonacci(n))
        t_cache = zmer_cas(s_cache)
        print(
            f"{n:>3}  {na_cas(t_naivni):>15}  {na_cas(t_cache):>10}"
            f"  {t_naivni / t_cache:>10,.0f}×"
        )

    # --- 3. Co dělá cache: statistika zásahů -------------------------------
    fibonacci_cached.cache_clear()
    hodnota = fibonacci_cached(100)
    info = fibonacci_cached.cache_info()
    print(f"\nfib(100) s cache = {hodnota}")
    print(f"  cache_info(): {info}")
    print("  misses = kolikrát se hodnota skutečně počítala,")
    print("  hits   = kolikrát se vrátila hotová hodnota z paměti.")

    # --- 4. Velké n: cache ano, ale hloubka rekurze zůstává ----------------
    print(f"\nfib(90) s cache = {fibonacci_cached(90)}")
    print("  (naivní verze by stejnou hodnotu počítala prakticky nekonečně dlouho)")
    print("  Pozor: memoizace nesnižuje hloubku rekurze – fib(n) se zanoří n úrovní.")
    try:
        fibonacci_cached(1200)
    except RecursionError as chyba:
        print(f"  fibonacci_cached(1200) -> RecursionError: {chyba}")
    print("  Řešením je cyklus: fibonacci_iterativni(1200) = "
          f"{fibonacci_iterativni(1200)}")
    print("  (stejná hodnota, žádný zásobník, žádný limit)")


if __name__ == "__main__":
    main()
