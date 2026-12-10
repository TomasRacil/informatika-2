"""Binární vyhledávání v Pythonu 3.12.

Přepis C++ předlohy ``main.cpp`` z této složky. Ukazuje tři varianty téhož
algoritmu:

1. **iterativní** – klasická smyčka ``while left <= right``,
2. **rekurzivní** – stejná myšlenka zapsaná jako rekurze (hloubka O(log n)),
3. **vestavěnou** – modul :mod:`bisect` ze standardní knihovny.

Podmínkou je **seřazené pole**. Složitost je O(log n): pro miliardu prvků
stačí přibližně 30 porovnání.

Spuštění::

    python main.py
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right, insort
from collections.abc import Sequence
from typing import Any, Protocol


class Srovnatelny(Protocol):
    """Minimální protokol pro hodnoty, které umíme porovnávat pomocí ``<``."""

    def __lt__(self, other: Any, /) -> bool: ...


def binarni_vyhledavani[T: Srovnatelny](pole: Sequence[T], cil: T) -> int:
    """Hledá ``cil`` v SEŘAZENÉM poli ``pole`` (iterativně).

    :param pole: Prohledávaná posloupnost – musí být vzestupně seřazená!
    :param cil: Hledaná hodnota.
    :return: Index prvku ``cil``, nebo ``-1``, pokud není nalezen.

    Složitost: O(log n) času, O(1) paměti navíc.
    """
    left = 0
    right = len(pole) - 1

    while left <= right:
        # (left + right) // 2 může v jiných jazycích přetéct; v Pythonu
        # celá čísla neomezeně rostou, ale zápis níže je zvyk z C/C++.
        middle = left + (right - left) // 2

        # 1. Shoda
        if pole[middle] == cil:
            return middle  # Nalezeno!

        # 2. Cíl je v pravé polovině
        if pole[middle] < cil:
            left = middle + 1
        # 3. Cíl je v levé polovině
        else:
            right = middle - 1

    return -1  # Nenalezeno, intervaly se překřížily


def _binarni_rekurze[T](pole: Sequence[T], cil: T, left: int, right: int) -> int:
    """Pomocná rekurzivní funkce pro interval ``pole[left:right+1]``."""
    if left > right:
        return -1  # Prázdný interval -> prvek tam není.

    middle = left + (right - left) // 2

    if pole[middle] == cil:
        return middle
    if pole[middle] < cil:
        return _binarni_rekurze(pole, cil, middle + 1, right)
    return _binarni_rekurze(pole, cil, left, middle - 1)


def binarni_vyhledavani_rekurzivne[T](pole: Sequence[T], cil: T) -> int:
    """Rekurzivní varianta binárního vyhledávání se stejným rozhraním.

    Rekurze se zanoří nejvýše ``log2(n) + 1`` úrovní, takže se nebojíme
    překročení limitu rekurze (``sys.getrecursionlimit()`` je 1000).
    """
    return _binarni_rekurze(pole, cil, 0, len(pole) - 1)


def pocet_vyskytu[T](serazene: Sequence[T], cil: T) -> int:
    """Vrátí počet výskytů ``cil`` v seřazené posloupnosti – O(log n).

    ``bisect_left`` vrátí index prvního prvku ``>= cil``, ``bisect_right``
    index prvního prvku ``> cil``. Jejich rozdíl je počet výskytů.
    """
    return bisect_right(serazene, cil) - bisect_left(serazene, cil)


def main() -> None:
    # POZOR: Data musí být seřazená!
    data: list[int] = [1, 3, 4, 5, 8, 12, 42, 55, 67, 89, 101]
    cil1 = 42
    cil2 = 99

    print(f"Data: {data}")

    # Hledání prvku, který tam je
    vysledek1 = binarni_vyhledavani(data, cil1)
    if vysledek1 != -1:
        print(f"Hodnota {cil1} nalezena na indexu: {vysledek1}")
    else:
        print(f"Hodnota {cil1} nenalezena.")

    # Hledání prvku, který tam není
    vysledek2 = binarni_vyhledavani(data, cil2)
    if vysledek2 != -1:
        print(f"Hodnota {cil2} nalezena na indexu: {vysledek2}")
    else:
        print(f"Hodnota {cil2} nenalezena.")

    # --- Stejný výsledek ze všech tří variant -----------------------------
    print("\nKontrola: iterativní / rekurzivní / bisect_left")
    for cil in (cil1, cil2):
        it = binarni_vyhledavani(data, cil)
        re = binarni_vyhledavani_rekurzivne(data, cil)
        bl = bisect_left(data, cil)
        nalezeno = bl < len(data) and data[bl] == cil
        print(
            f"  cil={cil:<4} iterativne={it:<4} rekurzivne={re:<4} "
            f"bisect_left={bl:<3} (nalezeno: {nalezeno})"
        )

    # --- Modul bisect: vkládací pozice a duplicity ------------------------
    print("\nModul bisect:")
    pozice = bisect_left(data, cil2)
    print(f"  bisect_left(data, {cil2})  -> {pozice}  (vkládací pozice, prvek tam není)")
    print(f"  bisect_right(data, {cil1}) -> {bisect_right(data, cil1)}  (za případné duplicity)")

    duplicity: list[int] = [1, 2, 2, 2, 3, 5]
    levy = bisect_left(duplicity, 2)
    pravy = bisect_right(duplicity, 2)
    print(f"\n  duplicity: {duplicity}")
    print(f"  výskyty 2: indexy {levy}..{pravy - 1}, celkem {pocet_vyskytu(duplicity, 2)}")

    # insort = bisect + insert: vloží prvek na správné místo v seřazeném seznamu
    serazeny: list[int] = [1, 3, 5, 7]
    insort(serazeny, 4)
    print(f"\n  insort([1, 3, 5, 7], 4) -> {serazeny}")

    # --- Co se stane na NESEŘAZENÉM poli ----------------------------------
    nesezazene: list[int] = [42, 1, 8, 3]
    print(
        f"\n  Na neseřazeném poli {nesezazene} algoritmus selže: "
        f"výsledek = {binarni_vyhledavani(nesezazene, 3)} (nesprávně, 3 je na indexu 3)."
    )


if __name__ == "__main__":
    main()
