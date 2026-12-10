"""Benchmark řadicích algoritmů v Pythonu 3.12.

Skript změří dobu běhu šesti učebnicových řadicích algoritmů – včetně
výukového Timsortu napsaného v čistém Pythonu – a vestavěného ``sorted()``
(Timsort v C) na náhodných seznamech celých čísel. Zvlášť pak ukáže řazení
téměř seřazených dat, kde Timsort vynikne proti merge sortu i quick sortu.
Na závěr předvede řazení s parametrem ``key=`` a ``reverse=True`` na seznamu
datových tříd, slovníků a n-tic.

Spuštění::

    python main.py

Poznámka k měření: každý algoritmus nejprve ověříme proti ``sorted()``
(aby benchmark neměřil rychlý, ale špatný kód) a poté ho spustíme vícekrát
na vždy nové kopii vstupu. Do tabulky zapisujeme nejlepší naměřený čas,
který je nejméně zatížený šumem operačního systému.
"""

from __future__ import annotations

import random
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from operator import itemgetter

RANDOM_SEED: int = 42


# ---------------------------------------------------------------------------
# 1. Implementace řadicích algoritmů
# ---------------------------------------------------------------------------


def selection_sort(pole: list[int]) -> None:
    """Třídění výběrem (selection sort).

    V každém průchodu najde minimum zbytku pole a prohodí ho na začátek
    neseřazené části.

    Časová složitost: O(n^2) ve všech případech (nezáleží na vstupu).
    Stabilita: nestabilní (prohození na dálku mění pořadí stejných prvků).
    Prostor: O(1), řadí na místě.
    """
    n = len(pole)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            if pole[j] < pole[min_idx]:
                min_idx = j
        if min_idx != i:
            pole[i], pole[min_idx] = pole[min_idx], pole[i]


def bubble_sort(pole: list[int]) -> None:
    """Bublinkové třídění (bubble sort) s optimalizací předčasného konce.

    Porovnává sousední prvky a prohazuje je, dokud se v celém průchodu nic
    nezměnilo.

    Časová složitost: O(n^2) průměrně i v nejhorším případě, O(n) na již
    seřazeném vstupu (díky příznaku ``prohozeno``).
    Stabilita: stabilní (prohazuje jen striktně větší levý prvek).
    Prostor: O(1), řadí na místě.
    """
    n = len(pole)
    for i in range(n - 1):
        prohozeno = False
        for j in range(n - 1 - i):
            if pole[j] > pole[j + 1]:
                pole[j], pole[j + 1] = pole[j + 1], pole[j]
                prohozeno = True
        if not prohozeno:
            break


def insertion_sort(pole: list[int]) -> None:
    """Třídění vkládáním (insertion sort).

    Bere postupně prvky z neseřazené části a vkládá je na správné místo
    v části již seřazené (posouváním větších prvků doprava).

    Časová složitost: O(n^2) průměrně a v nejhorším případě, O(n) na téměř
    seřazeném vstupu.
    Stabilita: stabilní (podmínka ``>`` nepřesouvá stejné prvky).
    Prostor: O(1), řadí na místě.
    """
    for i in range(1, len(pole)):
        klic = pole[i]
        j = i - 1
        while j >= 0 and pole[j] > klic:
            pole[j + 1] = pole[j]
            j -= 1
        pole[j + 1] = klic


def _merge(pole: list[int], left: int, middle: int, right: int) -> None:
    """Slije dvě seřazená podpole ``pole[left:middle+1]`` a ``pole[middle+1:right+1]``."""
    leva = pole[left : middle + 1]
    prava = pole[middle + 1 : right + 1]

    i = j = 0
    k = left

    while i < len(leva) and j < len(prava):
        # Podmínka <= zajišťuje stabilitu: při rovnosti bereme prvek zleva.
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


def merge_sort(pole: list[int], left: int = 0, right: int | None = None) -> None:
    """Třídění sléváním (merge sort), rekurzivní varianta.

    Časová složitost: O(n log n) zaručeně (i v nejhorším případě).
    Stabilita: stabilní.
    Prostor: O(n) pro pomocná pole při slévání (není in-place).
    """
    if right is None:
        right = len(pole) - 1
    if left < right:
        middle = left + (right - left) // 2
        merge_sort(pole, left, middle)
        merge_sort(pole, middle + 1, right)
        _merge(pole, left, middle, right)


def _partition(pole: list[int], low: int, high: int) -> int:
    """Lomutovo rozdělení s pivotem = medián z první, prostřední a poslední hodnoty.

    Volba mediánu tří prvků brání kvadratickému propadu na již seřazeném
    vstupu, který by jinak u pivota ``pole[high]`` nastal.
    """
    stred = (low + high) // 2

    # Tři porovnání seřadí trojici (low, stred, high) vzestupně.
    if pole[stred] < pole[low]:
        pole[low], pole[stred] = pole[stred], pole[low]
    if pole[high] < pole[low]:
        pole[low], pole[high] = pole[high], pole[low]
    if pole[high] < pole[stred]:
        pole[stred], pole[high] = pole[high], pole[stred]

    # Medián (nyní na indexu stred) přesuneme na konec, aby ho Lomuto
    # schéma mělo po ruce jako pivota.
    pole[stred], pole[high] = pole[high], pole[stred]
    pivot = pole[high]

    i = low - 1
    for j in range(low, high):
        if pole[j] < pivot:
            i += 1
            pole[i], pole[j] = pole[j], pole[i]

    pole[i + 1], pole[high] = pole[high], pole[i + 1]
    return i + 1


def quick_sort(pole: list[int], low: int = 0, high: int | None = None) -> None:
    """Rychlé třídění (quick sort), rekurzivní varianta.

    Časová složitost: průměrně O(n log n), nejhorší případ O(n^2) při
    opakovaně špatné volbě pivota.
    Stabilita: nestabilní.
    Prostor: O(log n) zásobníkových rámců (průměrně), řadí na místě.
    """
    if high is None:
        high = len(pole) - 1
    if low < high:
        pi = _partition(pole, low, high)
        quick_sort(pole, low, pi - 1)
        quick_sort(pole, pi + 1, high)


# --- Timsort (stejný algoritmus, jaký používá sorted(), ale v Pythonu) ------
#
# Vestavěné sorted() je Timsort napsaný v C. Následující implementace dělá
# totéž v čistém Pythonu, jen bez galloping mode, takže je didaktická: ukazuje,
# že i „pythonovský Timsort“ je na téměř seřazených datech rychlejší než
# merge sort, i když ho C verze stále mnohonásobně předčí konstantou.


def _ts_minrun(n: int) -> int:
    """Délka minimálního runu: pro malá n vrátí n, jinak hodnotu 32–64."""
    if n < 64:
        return n
    r = 0
    while n >= 64:
        r |= n & 1
        n >>= 1
    return n + r


def _ts_najdi_run(pole: list[int], start: int) -> int:
    """Vrátí index za koncem přirozeného runu; klesající run otočí na místě."""
    n = len(pole)
    if start >= n - 1:
        return n
    konec = start + 1
    if pole[konec] < pole[start]:
        # Přísně klesající run: rovnost by po otočení rozbila stabilitu.
        while konec < n and pole[konec] < pole[konec - 1]:
            konec += 1
        pole[start:konec] = pole[start:konec][::-1]
    else:
        while konec < n and pole[konec] >= pole[konec - 1]:
            konec += 1
    return konec


def _ts_insertion(pole: list[int], left: int, right: int, od: int) -> None:
    """Doplní krátký run insertion sortem do rozsahu ``[left, right)``."""
    for i in range(od, right):
        klic = pole[i]
        j = i - 1
        while j >= left and pole[j] > klic:
            pole[j + 1] = pole[j]
            j -= 1
        pole[j + 1] = klic


def _ts_merge(pole: list[int], left: int, mid: int, right: int) -> None:
    """Stabilně slije ``pole[left:mid]`` a ``pole[mid:right]`` (rovnost zleva)."""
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


def _ts_invariant(pole: list[int], zasobnik: list[tuple[int, int]]) -> None:
    """Slévá runy na zásobníku podle Timsort invariantu délek.

    Pro každé tři poslední runy musí platit ``delka[-3] > delka[-2] + delka[-1]``
    a ``delka[-2] > delka[-1]``. Python 3.11+ volí pořadí slévání algoritmem
    Powersort, princip zásobníku runů však zůstává stejný.
    """
    while len(zasobnik) > 1:
        n = len(zasobnik) - 2
        if (n > 0 and zasobnik[n - 1][1] <= zasobnik[n][1] + zasobnik[n + 1][1]) or (
            n > 1 and zasobnik[n - 2][1] <= zasobnik[n - 1][1] + zasobnik[n][1]
        ):
            if zasobnik[n - 1][1] < zasobnik[n + 1][1]:
                n -= 1
        elif zasobnik[n][1] <= zasobnik[n + 1][1]:
            pass
        else:
            break

        start, delka = zasobnik[n]
        stred = start + delka
        konec = stred + zasobnik[n + 1][1]
        _ts_merge(pole, start, stred, konec)
        zasobnik[n] = (start, delka + zasobnik[n + 1][1])
        zasobnik.pop(n + 1)


def timsort(pole: list[int]) -> None:
    """Timsort v čistém Pythonu – řadí na místě a stabilně.

    Algoritmus hledá přirozené runy, krátké doplní insertion sortem a hotové
    runy ukládá na zásobník, který průběžně slévá.

    Časová složitost: O(n) na seřazeném vstupu, O(n log n) průměrně
    i v nejhorším případě.
    Stabilita: stabilní.
    Prostor: O(n) pro pomocná pole při slévání, O(log n) pro zásobník.
    """
    n = len(pole)
    if n < 2:
        return

    minrun = _ts_minrun(n)
    zasobnik: list[tuple[int, int]] = []

    start = 0
    while start < n:
        konec = _ts_najdi_run(pole, start)
        if konec - start < minrun:
            novy_konec = min(start + minrun, n)
            _ts_insertion(pole, start, novy_konec, konec)
            konec = novy_konec
        zasobnik.append((start, konec - start))
        _ts_invariant(pole, zasobnik)
        start = konec

    while len(zasobnik) > 1:
        start, delka = zasobnik[-2]
        stred = start + delka
        konec = stred + zasobnik[-1][1]
        _ts_merge(pole, start, stred, konec)
        zasobnik[-2] = (start, delka + zasobnik[-1][1])
        zasobnik.pop()


def serad_vestavenym(pole: list[int]) -> None:
    """Řazení vestavěným ``sorted()`` (Timsort) se zachováním signatury na místě.

    ``sorted()`` vrací nový seznam, proto výsledek zapíšeme zpět do vstupu,
    aby byly všechny měřené funkce volány stejně. I tak je zde započítána
    alokace nového seznamu, takže srovnání je fér.
    """
    pole[:] = sorted(pole)


# ---------------------------------------------------------------------------
# 2. Měření
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Mereni:
    """Jeden řádek výsledkové tabulky."""

    nazev: str
    slozitost: str
    cas: float  # sekundy


ALGORITMY: list[tuple[str, str, Callable[[list[int]], None]]] = [
    ("Selection sort", "O(n^2)", selection_sort),
    ("Bubble sort", "O(n^2)", bubble_sort),
    ("Insertion sort", "O(n^2)", insertion_sort),
    ("Merge sort", "O(n log n)", merge_sort),
    ("Quick sort", "O(n log n) prum.", quick_sort),
    ("Timsort (Python)", "O(n log n)", timsort),
    ("sorted() / Timsort", "O(n log n)", serad_vestavenym),
]


def zmer(
    funkce: Callable[[list[int]], None],
    data: list[int],
    opakovani: int,
) -> float:
    """Změří nejlepší z ``opakovani`` běhů ``funkce`` na kopii ``data``."""
    nejlepsi = float("inf")
    for _ in range(opakovani):
        kopie = data.copy()
        start = time.perf_counter()
        funkce(kopie)
        konec = time.perf_counter()
        nejlepsi = min(nejlepsi, konec - start)
    return nejlepsi


def benchmark(n: int, opakovani: int) -> list[Mereni]:
    """Ověří a změří všechny algoritmy na náhodném seznamu délky ``n``."""
    rng = random.Random(RANDOM_SEED + n)
    data = [rng.randrange(10 * n) for _ in range(n)]
    ocekavane = sorted(data)

    vysledky: list[Mereni] = []
    for nazev, slozitost, funkce in ALGORITMY:
        kontrola = data.copy()
        funkce(kontrola)
        if kontrola != ocekavane:
            raise AssertionError(f"{nazev}: algoritmus seřadil data špatně!")

        vysledky.append(Mereni(nazev, slozitost, zmer(funkce, data, opakovani)))

    return vysledky


def vypis_tabulku(n: int, vysledky: list[Mereni]) -> None:
    """Vypíše výsledky jako zarovnanou tabulku s relativním zrychlením."""
    zaklad = next(m.cas for m in vysledky if m.nazev.startswith("sorted"))

    print(f"\nVelikost vstupu: n = {n}  (náhodná celá čísla)")
    print("-" * 68)
    print(f"{'Algoritmus':<21}{'Slozitost':<18}{'Cas [s]':>10}{'Relativne':>14}")
    print("-" * 68)
    for m in vysledky:
        print(
            f"{m.nazev:<21}{m.slozitost:<18}{m.cas:>10.6f}"
            f"{m.cas / zaklad:>13.1f}x"
        )
    print("-" * 68)


def benchmark_skoro_serazene(n: int = 5_000, opakovani: int = 3) -> None:
    """Změří řazení téměř seřazeného pole – oblast, kde Timsort vyniká.

    Vstup vznikne tak, že se z pole ``0..n-1`` náhodně prohodí několik dvojic.
    Takové pole má dlouhé přirozené runy: Timsort je najde a jen je slije,
    kdežto merge sort a quick sort odpracují plných O(n log n).
    """
    rng = random.Random(RANDOM_SEED)
    data = list(range(n))
    for _ in range(n // 50):
        i = rng.randrange(n)
        j = rng.randrange(n)
        data[i], data[j] = data[j], data[i]
    ocekavane = sorted(data)

    kandidati: list[tuple[str, Callable[[list[int]], None]]] = [
        ("Merge sort", merge_sort),
        ("Quick sort", quick_sort),
        ("Timsort (Python)", timsort),
        ("sorted() / Timsort", serad_vestavenym),
    ]

    vysledky: list[tuple[str, float]] = []
    for nazev, funkce in kandidati:
        kontrola = data.copy()
        funkce(kontrola)
        if kontrola != ocekavane:
            raise AssertionError(f"{nazev}: algoritmus seřadil data špatně!")
        vysledky.append((nazev, zmer(funkce, data, opakovani)))

    zaklad = vysledky[-1][1]
    print(
        f"\nVelikost vstupu: n = {n}  "
        f"(téměř seřazená data, prohozeno {n // 50} dvojic)"
    )
    print("-" * 68)
    print(f"{'Algoritmus':<21}{'Cas [s]':>12}{'Relativne':>14}")
    print("-" * 68)
    for nazev, cas in vysledky:
        print(f"{nazev:<21}{cas:>12.6f}{cas / zaklad:>13.1f}x")
    print("-" * 68)
    print("Timsort využije dlouhé přirozené runy, proto je zde výrazně rychlejší")
    print("než merge sort i quick sort; sorted() v C je pak ještě řádově jinde.")


# ---------------------------------------------------------------------------
# 3. sorted() s key= a reverse=True
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Student:
    """Pomocná datová třída pro ukázku řazení objektů."""

    jmeno: str
    prijmeni: str
    vek: int
    body: float


STUDENTI: list[Student] = [
    Student("Petr", "Novak", 21, 92.5),
    Student("Anna", "Svobodova", 20, 88.0),
    Student("Jan", "Novak", 20, 95.5),
    Student("Eva", "Dvorakova", 22, 79.0),
    Student("Tomas", "Cerny", 21, 88.0),
]


def ukazka_key_reverse() -> None:
    """Předvede řazení podle klíče, sestupně a stabilitu vestavěného řazení."""
    print("\n" + "=" * 68)
    print("ŘAZENÍ S key= A reverse=True".center(68))
    print("=" * 68)

    print("\n1) Studenti podle bodů sestupně (key=lambda, reverse=True):")
    for s in sorted(STUDENTI, key=lambda s: s.body, reverse=True):
        print(f"   {s.prijmeni:<12}{s.jmeno:<10}{s.vek:>3} let{s.body:>7.1f} b.")

    print("\n2) Studenti podle příjmení, pak podle jména (klíč = n-tice):")
    for s in sorted(STUDENTI, key=lambda s: (s.prijmeni, s.jmeno)):
        print(f"   {s.prijmeni:<12}{s.jmeno:<10}{s.vek:>3} let{s.body:>7.1f} b.")

    # Stabilita: nejprve podle jména, potom podle věku. Studenti se stejným
    # věkem zůstanou seřazeni podle jména, protože Timsort je stabilní.
    podle_jmena = sorted(STUDENTI, key=lambda s: s.jmeno)
    podle_veku = sorted(podle_jmena, key=lambda s: s.vek)
    print("\n3) Stabilita: řazeno podle jména, potom podle věku:")
    for s in podle_veku:
        print(f"   {s.vek:>3} let  {s.jmeno:<10}{s.prijmeni}")

    slovniky: list[dict[str, object]] = [
        {"jmeno": "Petr", "body": 92.5},
        {"jmeno": "Anna", "body": 88.0},
        {"jmeno": "Jan", "body": 95.5},
    ]
    print("\n4) Seznam slovníků podle klíče 'body' sestupně:")
    for radek in sorted(slovniky, key=lambda d: d["body"], reverse=True):  # type: ignore[arg-type,return-value]
        print(f"   {radek['jmeno']:<10}{radek['body']}")

    ntice: list[tuple[str, int]] = [("jablko", 3), ("hruska", 1), ("banan", 2)]
    print("\n5) Seznam n-tic podle druhého prvku (key=itemgetter(1)):")
    for nazev, pocet in sorted(ntice, key=itemgetter(1), reverse=True):
        print(f"   {nazev:<10}{pocet}")

    print(
        "\nPoznámka: sorted() i list.sort() používají Timsort – stabilní,\n"
        "zaručeně O(n log n), implementovaný v C. Pro velké vstupy proto\n"
        "bývá řádově rychlejší než kterýkoli algoritmus zapsaný v Pythonu."
    )


# ---------------------------------------------------------------------------
# 4. main
# ---------------------------------------------------------------------------


def main() -> None:
    print("=" * 68)
    print("BENCHMARK ŘADICÍCH ALGORITMŮ".center(68))
    print("=" * 68)
    print(f"Python {sys.version.split()[0]}, měřeno time.perf_counter()")
    print("U každého algoritmu bereme nejlepší z uvedeného počtu opakování.")

    for n in (1000, 3000):
        opakovani = 3 if n <= 1000 else 1
        vypis_tabulku(n, benchmark(n, opakovani))

    benchmark_skoro_serazene()

    ukazka_key_reverse()


if __name__ == "__main__":
    main()
