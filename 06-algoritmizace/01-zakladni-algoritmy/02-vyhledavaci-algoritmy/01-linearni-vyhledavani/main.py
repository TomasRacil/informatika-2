"""Lineární vyhledávání v Pythonu 3.12.

Přepis C++ předlohy ``main.cpp`` z této složky. Ukazuje nejjednodušší způsob
hledání v kolekci: projdeme prvky jeden po druhém a porovnáme je s cílem.

Časová složitost: O(n) – v nejhorším případě (prvek není v poli) musíme
projít všechny prvky. Funguje i na neseřazených datech.

Spuštění::

    python main.py
"""

from __future__ import annotations

from collections.abc import Sequence


def linearni_vyhledavani[T](pole: Sequence[T], cil: T) -> int:
    """Hledá hodnotu ``cil`` v poli ``pole``.

    :param pole: Prohledávaná posloupnost (nemusí být seřazená).
    :param cil: Hledaná hodnota.
    :return: Index prvního výskytu ``cil``, nebo ``-1``, pokud není nalezen.

    Složitost: O(n) času, O(1) paměti navíc.
    """
    for i, prvek in enumerate(pole):
        if prvek == cil:
            return i  # Nalezeno! Vracíme index.
    return -1  # Nenalezeno.


def najdi_vsechny[T](pole: Sequence[T], cil: T) -> list[int]:
    """Vrátí seznam indexů všech výskytů ``cil`` (prázdný seznam = nenalezeno).

    Hodí se, když potřebujeme zjistit, kolikrát se hodnota v poli nachází –
    samotné ``pole.count(cil)`` sice počet zjistí, ale indexy ne.
    """
    return [i for i, prvek in enumerate(pole) if prvek == cil]


def main() -> None:
    data: list[int] = [4, 1, 8, 3, 42, 12, 5]
    cil1 = 42
    cil2 = 99

    print(f"Data: {data}")

    # Hledání prvku, který tam je
    vysledek1 = linearni_vyhledavani(data, cil1)
    if vysledek1 != -1:
        print(f"Hodnota {cil1} nalezena na indexu: {vysledek1}")
    else:
        print(f"Hodnota {cil1} nenalezena.")

    # Hledání prvku, který tam není
    vysledek2 = linearni_vyhledavani(data, cil2)
    if vysledek2 != -1:
        print(f"Hodnota {cil2} nalezena na indexu: {vysledek2}")
    else:
        print(f"Hodnota {cil2} nenalezena.")

    # --- Srovnání s vestavěnými prostředky Pythonu -------------------------
    print("\nVestavěné alternativy (obojí O(n)):")
    print(f"  {cil1} in data          -> {cil1 in data}")
    print(f"  data.index({cil1})       -> {data.index(cil1)}")

    # list.index() při neúspěchu VYHAZUJE výjimku ValueError (nevrací -1).
    try:
        data.index(cil2)
    except ValueError:
        print(f"  data.index({cil2})      -> ValueError (prvek v seznamu není)")

    # Duplicity: lineární hledání najde první výskyt, najdi_vsechny všechny.
    duplicity: list[int] = [7, 3, 7, 1, 7]
    print(f"\nDuplicity: {duplicity}")
    print(f"  první výskyt 7        -> index {linearni_vyhledavani(duplicity, 7)}")
    print(f"  všechny výskyty 7     -> indexy {najdi_vsechny(duplicity, 7)}")


if __name__ == "__main__":
    main()
