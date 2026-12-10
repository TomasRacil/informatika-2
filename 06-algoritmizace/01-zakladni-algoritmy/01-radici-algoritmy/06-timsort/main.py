"""Výuková implementace Timsortu v Pythonu 3.12.

Timsort je hybridní stabilní řadicí algoritmus, který v CPythonu pohání
``sorted()`` i ``list.sort()``. Navrhl ho Tim Peters v roce 2002 a kombinuje
tři myšlenky:

* **insertion sort** pro krátké úseky – na malých polích je nejrychlejší,
* **merge sort** pro slévání delších úseků – zaručuje O(n log n),
* **detekci přirozených runů** – částečně seřazená data zpracuje téměř
  lineárně.

Implementace se drží struktury referenční verze z CPythonu
(``Objects/listobject.c``), ale je záměrně zjednodušená: chybí *galloping
mode* a pomocné pole pro slévání se alokuje při každém merge. Slouží
k pochopení algoritmu, ne k produkčnímu nasazení – v praxi vždy používejte
``sorted()`` nebo ``list.sort()``.

Spuštění::

    python main.py
"""

from __future__ import annotations

import random
import time
from collections.abc import Callable

# Nad touto délkou pole už Timsort nedělá jeden velký insertion sort, ale
# rozdělí vstup na runy o délce 32–64 prvků.
PRAH_PRO_MINRUN: int = 64


# ---------------------------------------------------------------------------
# 1. Jednotlivé kroky Timsortu
# ---------------------------------------------------------------------------


def vypocitej_minrun(n: int) -> int:
    """Vypočítá délku minimálního runu pro pole o ``n`` prvcích.

    Pro ``n < 64`` vrátí přímo ``n`` – celé pole se pak setřídí jediným
    insertion sortem. Jinak vezme nejvyšších šest bitů čísla ``n`` (tedy
    hodnotu 32–64) a pokud byly zahozené bity nenulové, přičte jedničku.
    Tím je zajištěno, že ``n / minrun`` je mocnina dvojky nebo těsně pod ní:
    počet runů je pak mocnina dvojky a slévání probíhá vyváženě.

    Příklad::

        >>> vypocitej_minrun(1000)
        63
    """
    if n < PRAH_PRO_MINRUN:
        return n

    r = 0
    while n >= PRAH_PRO_MINRUN:
        r |= n & 1
        n >>= 1
    return n + r


def _najdi_prirozeny_run(pole: list[int], start: int) -> int:
    """Najde přirozený run začínající na indexu ``start``.

    Run je maximální úsek, který je buď **neklesající** (``<=``), nebo
    **přísně klesající** (``>``). Striktní nerovnost u klesajícího runu není
    náhoda: kdyby se rovnost počítala jako klesání, otočením úseku by se
    změnilo pořadí stejných prvků a algoritmus by přestal být stabilní.

    Klesající run se na místě otočí, takže výsledkem je vždy vzestupný úsek.

    Args:
        pole: Prohledávané pole (klesající run se v něm modifikuje).
        start: Index, na kterém má run začínat.

    Returns:
        Index **za** posledním prvkem runu (horní mez pro slicing).
    """
    n = len(pole)
    if start >= n - 1:
        return n

    konec = start + 1
    if pole[konec] < pole[start]:
        # Přísně klesající run – najdeme jeho konec a otočíme ho.
        while konec < n and pole[konec] < pole[konec - 1]:
            konec += 1
        pole[start:konec] = pole[start:konec][::-1]
    else:
        # Neklesající run – rovnost prvků ho nepřerušuje.
        while konec < n and pole[konec] >= pole[konec - 1]:
            konec += 1
    return konec


def _insertion_sort_rozsah(
    pole: list[int], left: int, right: int, zacatek_neserazeneho: int
) -> None:
    """Doplní krátký run na délku ``minrun`` pomocí insertion sortu.

    Předpokládá, že ``pole[left:zacatek_neserazeneho]`` je již vzestupně
    seřazený přirozený run a že ``right`` je horní mez rozsahu, který má mít
    délku alespoň ``minrun``. Prvky od ``zacatek_neserazeneho`` do ``right``
    se do seřazené části vkládají standardním insertion sortem.

    Args:
        pole: Řazené pole.
        left: Začátek rozsahu (včetně).
        right: Konec rozsahu (bez tohoto indexu).
        zacatek_neserazeneho: První index, který ještě není seřazený.
    """
    for i in range(zacatek_neserazeneho, right):
        klic = pole[i]
        j = i - 1
        while j >= left and pole[j] > klic:
            pole[j + 1] = pole[j]
            j -= 1
        pole[j + 1] = klic


def _merge_runs(pole: list[int], left: int, mid: int, right: int) -> None:
    """Stabilně slije dva sousední runy ``pole[left:mid]`` a ``pole[mid:right]``.

    Při rovnosti se bere prvek z levého runu (``<=``) – přesně to od
    stabilního slévání očekáváme.
    """
    leva = pole[left:mid]
    prava = pole[mid:right]

    i = j = 0
    k = left

    while i < len(leva) and j < len(prava):
        if leva[i] <= prava[j]:
            pole[k] = leva[i]
            i += 1
        else:
            pole[k] = prava[j]
            j += 1
        k += 1

    while i < len(leva):
        pole[k] = leva[i]
        i += 1
        k += 1

    while j < len(prava):
        pole[k] = prava[j]
        j += 1
        k += 1


def _udrzuj_invariant(pole: list[int], zasobnik: list[tuple[int, int]]) -> None:
    """Udržuje Timsort invariant na zásobníku runů a podle něj slévá.

    Zásobník obsahuje dvojice ``(start, delka)``. Timsort vyžaduje, aby pro
    každé tři poslední runy platilo::

        delka[-3] > delka[-2] + delka[-1]
        delka[-2] > delka[-1]

    Díky tomu se slévají podobně dlouhé runy a nevznikají nevyvážené
    mezivýsledky (ty by zhoršily složitost). Poruší-li nový run pravidlo,
    slije se s kratším ze sousedů a kontrola se opakuje.

    Poznámka: Python 3.11+ nahradil toto pravidlo algoritmem **Powersort**,
    který volí pořadí slévání podle binární struktury vstupu.
    """
    while len(zasobnik) > 1:
        n = len(zasobnik) - 2
        levy = zasobnik[n]
        pravy = zasobnik[n + 1]

        if (n > 0 and zasobnik[n - 1][1] <= levy[1] + pravy[1]) or (
            n > 1 and zasobnik[n - 2][1] <= zasobnik[n - 1][1] + levy[1]
        ):
            # Pravidlo je porušeno – slijeme menší z dvojic (n-1, n) a (n, n+1).
            if zasobnik[n - 1][1] < pravy[1]:
                n -= 1
        elif levy[1] <= pravy[1]:
            # Na zásobníku jsou jen dva runy a levý je kratší.
            pass
        else:
            break

        start, delka = zasobnik[n]
        stred = start + delka
        konec = stred + zasobnik[n + 1][1]
        _merge_runs(pole, start, stred, konec)
        zasobnik[n] = (start, delka + zasobnik[n + 1][1])
        zasobnik.pop(n + 1)


# ---------------------------------------------------------------------------
# 2. Timsort
# ---------------------------------------------------------------------------


def timsort(pole: list[int]) -> None:
    """Setřídí ``pole`` vzestupně na místě výukovým Timsortem.

    Algoritmus postupně prochází pole, z každého místa vytáhne přirozený run,
    krátké runy doplní insertion sortem na ``minrun`` a hotové runy ukládá
    na zásobník, který průběžně slévá. Na konci zásobník dolije do jediného
    setříděného pole.

    Časová složitost: O(n) na seřazeném vstupu, O(n log n) průměrně
    i v nejhorším případě.
    Stabilita: stabilní (klesající runy se otáčejí jen tehdy, jsou-li
    přísně klesající, a slévání bere při rovnosti zleva).
    Prostor: O(n) pro pomocná pole při slévání a O(log n) pro zásobník.
    """
    n = len(pole)
    if n < 2:
        return

    minrun = vypocitej_minrun(n)
    zasobnik: list[tuple[int, int]] = []

    start = 0
    while start < n:
        konec = _najdi_prirozeny_run(pole, start)
        if konec - start < minrun:
            # Run je kratší než minrun – prodloužíme ho a doseřadíme.
            novy_konec = min(start + minrun, n)
            _insertion_sort_rozsah(pole, start, novy_konec, konec)
            konec = novy_konec
        zasobnik.append((start, konec - start))
        _udrzuj_invariant(pole, zasobnik)
        start = konec

    # Zbytek zásobníku slijeme od vrcholu: runy jsou setříděné a sousedí,
    # takže stačí opakovaně slévat poslední dva.
    while len(zasobnik) > 1:
        start, delka = zasobnik[-2]
        stred = start + delka
        konec = stred + zasobnik[-1][1]
        _merge_runs(pole, start, stred, konec)
        zasobnik[-2] = (start, delka + zasobnik[-1][1])
        zasobnik.pop()


# ---------------------------------------------------------------------------
# 3. Srovnávací implementace a pomocné funkce
# ---------------------------------------------------------------------------


def merge_sort(pole: list[int], left: int = 0, right: int | None = None) -> None:
    """Klasický rekurzivní merge sort – referenční soupeř pro benchmark.

    Slévání používá stejnou funkci ``_merge_runs`` jako Timsort, takže rozdíl
    v čase jde na vrub pouze detekci runů a zásobníku.
    """
    if right is None:
        right = len(pole)
    if right - left < 2:
        return
    mid = left + (right - left) // 2
    merge_sort(pole, left, mid)
    merge_sort(pole, mid, right)
    _merge_runs(pole, left, mid, right)


def serad_vestavenym(pole: list[int]) -> None:
    """Adaptér, aby měl ``sorted()`` stejnou signaturu jako ostatní funkce."""
    pole[:] = sorted(pole)


def vypis_runy(pole: list[int]) -> None:
    """Vypíše přirozené runy, které by Timsort na vstupu našel."""
    kopie = pole.copy()
    start = 0
    while start < len(kopie):
        konec = _najdi_prirozeny_run(kopie, start)
        print(f"  run [{start:>2}, {konec:>2})  {kopie[start:konec]}")
        start = konec
    print(f"  -> po otočení sestupných runů: {kopie}")


def over_vzorky() -> None:
    """Ověří Timsort proti ``sorted()`` na okrajových i běžných vstupech."""
    rng = random.Random(42)
    vzorky: dict[str, list[int]] = {
        "prázdné pole": [],
        "jednoprvkové pole": [42],
        "náhodné pole": [rng.randrange(10_000) for _ in range(1_000)],
        "seřazené pole": list(range(500)),
        "opačně seřazené pole": list(range(500, 0, -1)),
        "duplicity": [7, 3, 7, 1, 7, 3, 1, 7, 3],
    }

    for nazev, vzorek in vzorky.items():
        kopie = vzorek.copy()
        timsort(kopie)
        assert kopie == sorted(vzorek), f"Timsort selhal: {nazev}"
        print(f"  OK  {nazev:<24} n = {len(vzorek):>4}")


def _priprav_skoro_serazena(
    n: int, pocet_prohozeni: int, rng: random.Random
) -> list[int]:
    """Vrátí seřazené pole, ve kterém je náhodně prohozeno pár dvojic."""
    pole = list(range(n))
    for _ in range(pocet_prohozeni):
        i = rng.randrange(n)
        j = rng.randrange(n)
        pole[i], pole[j] = pole[j], pole[i]
    return pole


def zmer(
    funkce: Callable[[list[int]], None], data: list[int], opakovani: int = 3
) -> float:
    """Změří nejlepší z ``opakovani`` běhů ``funkce`` na nové kopii vstupu."""
    nejlepsi = float("inf")
    for _ in range(opakovani):
        kopie = data.copy()
        start = time.perf_counter()
        funkce(kopie)
        nejlepsi = min(nejlepsi, time.perf_counter() - start)
    return nejlepsi


def benchmark_skoro_serazene(n: int = 5_000) -> None:
    """Porovná Timsort, merge sort a ``sorted()`` na téměř seřazených datech."""
    rng = random.Random(42)
    data = _priprav_skoro_serazena(n, n // 50, rng)
    ocekavane = sorted(data)

    kandidati: list[tuple[str, Callable[[list[int]], None]]] = [
        ("Timsort (Python)", timsort),
        ("Merge sort", merge_sort),
        ("sorted() (C)", serad_vestavenym),
    ]

    casy: list[tuple[str, float]] = []
    for nazev, funkce in kandidati:
        kontrola = data.copy()
        funkce(kontrola)
        assert kontrola == ocekavane, f"{nazev}: algoritmus seřadil data špatně!"
        casy.append((nazev, zmer(funkce, data)))

    zaklad = casy[-1][1]
    print(f"\nTéměř seřazený vstup: n = {n}, prohozeno {n // 50} dvojic")
    print("-" * 56)
    print(f"{'Algoritmus':<22}{'Cas [s]':>12}{'Relativne':>12}")
    print("-" * 56)
    for nazev, cas in casy:
        print(f"{nazev:<22}{cas:>12.5f}{cas / zaklad:>11.1f}x")
    print("-" * 56)
    print("Timsort využije dlouhé přirozené runy a provede jen pár slévání,")
    print("kdežto merge sort má vždy plných O(n log n) práce.")


# ---------------------------------------------------------------------------
# 4. main
# ---------------------------------------------------------------------------


def main() -> None:
    print("=" * 68)
    print("TIMSORT – VÝUKOVÁ IMPLEMENTACE".center(68))
    print("=" * 68)

    vzor = [3, 5, 8, 9, 7, 4, 1, 2, 6, 10, 12, 11]
    print("\n1) Přirozené runy na vzorovém poli")
    print(f"   vstup:  {vzor}")
    print(f"   minrun pro n = {len(vzor)}: {vypocitej_minrun(len(vzor))}")
    vypis_runy(vzor)

    print("\n2) Ověření proti sorted()")
    over_vzorky()

    print("\n3) Srovnání na téměř seřazených datech")
    benchmark_skoro_serazene()


if __name__ == "__main__":
    main()
