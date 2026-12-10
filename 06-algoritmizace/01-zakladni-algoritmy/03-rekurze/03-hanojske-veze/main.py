"""Hanojské věže – rekurze a princip „rozděl a panuj“ (Python 3.12).

Skript doplňuje ``README.md``. Řeší klasickou úlohu: přenést ``n`` disků
z tyče ``A`` na tyč ``C`` za pomoci tyče ``B``, přičemž se přesouvá vždy jen
jeden disk a větší disk nesmí ležet na menším.

Rekurzivní rozklad pro ``n`` disků:

1. přenes ``n-1`` disků z ``odkud`` na ``pomoci``,
2. přenes největší disk z ``odkud`` na ``kam``,
3. přenes ``n-1`` disků z ``pomoci`` na ``kam``.

Počet tahů je ``2^n - 1`` – roste exponenciálně, takže 64 disků by při
jednom tahu za sekundu trvalo zhruba 585 miliard let.

Spuštění::

    python main.py
"""

from __future__ import annotations

type Tah = tuple[int, str, str]  # (číslo disku, odkud, kam)


def _presun(n: int, odkud: str, kam: str, pomoci: str, tahy: list[Tah]) -> None:
    """Přesune ``n`` nejmenších disků z ``odkud`` na ``kam`` a zapíše tahy.

    Disky na každé tyči jsou myšlené jako zásobník: nejmenší nahoře.
    Funkce nic nevrací, výsledné tahy pouze přidává do seznamu ``tahy``.
    """
    if n == 0:
        # Základní případ: není co přesouvat.
        return

    # 1. n-1 menších disků ustoupí na pomocnou tyč.
    _presun(n - 1, odkud, pomoci, kam, tahy)

    # 2. Největší disk jde rovnou na cíl – v tu chvíli je cíl prázdný.
    tahy.append((n, odkud, kam))

    # 3. n-1 disků z pomocné tyče na cíl; pomocná je teď původní tyč.
    _presun(n - 1, pomoci, kam, odkud, tahy)


def hanojske_veze(
    n: int,
    odkud: str = "A",
    kam: str = "C",
    pomoci: str = "B",
) -> list[Tah]:
    """Vrátí seznam tahů řešících Hanojské věže pro ``n`` disků.

    :param n: Počet disků (nezáporné celé číslo).
    :param odkud: Výchozí tyč.
    :param kam: Cílová tyč.
    :param pomoci: Pomocná tyč.
    :return: Seznam ntice ``(číslo disku, odkud, kam)`` v pořadí provedení.
    :raises ValueError: Pokud je ``n`` záporné.

    Rekurze se zanoří ``n + 1`` úrovní, takže pro ``n`` blízké limitu
    (výchozích 1000) skončí výjimkou ``RecursionError``.
    """
    if n < 0:
        raise ValueError(f"Počet disků musí být nezáporný, dostal jsem {n}.")

    tahy: list[Tah] = []
    _presun(n, odkud, kam, pomoci, tahy)
    return tahy


def pocet_tahu(n: int) -> int:
    """Vrátí teoretický počet tahů pro ``n`` disků, tedy ``2^n - 1``."""
    return 2**n - 1


def vykresli(tyce: dict[str, list[int]]) -> str:
    """Vrátí jednořádkový popis stavu tyčí; disky jsou vypsané odspodu.

    ``tyce["A"] = [3, 2, 1]`` znamená, že na tyči A leží dole disk 3,
    nad ním disk 2 a nahoře disk 1.
    """
    casti = [
        f"{nazev}: " + " ".join(str(disk) for disk in reversed(tyce[nazev]))
        for nazev in ("A", "B", "C")
    ]
    return " | ".join(casti)


def main() -> None:
    # --- 1. Výpis tahů pro malý počet disků --------------------------------
    n = 3
    tahy = hanojske_veze(n)
    print(f"Hanojské věže pro n = {n} (z A na C, pomocná tyč B):")
    for i, (disk, odkud, kam) in enumerate(tahy, start=1):
        print(f"  {i:>2}. disk {disk}: {odkud} -> {kam}")
    print(f"  celkem tahů: {len(tahy)}   (2^{n} - 1 = {pocet_tahu(n)})")

    # --- 2. Kontrola: simulace tahů na skutečných tyčích -------------------
    tyce: dict[str, list[int]] = {"A": list(range(n, 0, -1)), "B": [], "C": []}
    print("\nPrůběh (disky odspodu, největší vlevo):")
    print(f"  start   {vykresli(tyce)}")
    for i, (disk, odkud, kam) in enumerate(tahy, start=1):
        preneseny = tyce[odkud].pop()
        assert preneseny == disk, "algoritmus přesouvá jiný disk, než ohlásil"
        tyce[kam].append(preneseny)
        print(f"  tah {i:>2}  {vykresli(tyce)}")

    # --- 3. Počet tahů roste exponenciálně ---------------------------------
    print("\nPočet tahů v závislosti na n:")
    print(f"{'n':>3}  {'naměřeno':>12}  {'2^n - 1':>12}  {'souhlasí':>9}")
    for n in range(1, 11):
        pocet = len(hanojske_veze(n))
        print(
            f"{n:>3}  {pocet:>12,}  {pocet_tahu(n):>12,}"
            f"  {str(pocet == pocet_tahu(n)):>9}"
        )

    # --- 4. Co z toho plyne ------------------------------------------------
    print(f"\nPro 64 disků by bylo potřeba {pocet_tahu(64):,} tahů.")
    print("Při jednom tahu za sekundu je to asi 585 miliard let –")
    print("mnohonásobek stáří vesmíru. Exponenciální složitost nejde obejít.")
    print("\nPoznámka: rekurze se zanoří n + 1 úrovní, proto hanojske_veze(5000)")
    print("skončí výjimkou RecursionError (limit je ve výchozím stavu 1000).")


if __name__ == "__main__":
    main()
