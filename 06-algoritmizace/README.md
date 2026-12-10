# 06 - Úvod do algoritmizace

Tato sekce se věnuje základům algoritmizace. Cílem této části je přestat přemýšlet jen o tom, jak napsat kód, aby fungoval, ale také o tom, jak napsat kód, který je **efektivní**, **škálovatelný** a **dobře navržený**.

Algoritmus je přesný postup nebo sada pravidel pro vyřešení určitého problému. Budeme se učit, jak tyto postupy analyzovat, implementovat a porovnávat jejich efektivitu.

## Struktura sekce

Tato sekce je rozdělena do logických celků pokrývajících teorii, analýzu složitosti i praktickou implementaci.

| Kapitola | Téma | Popis | Stav |
| :--- | :--- | :--- | :---: |
| 1. [Analýza složitosti](./04-analyza-slozitosti/) | Složitost a Big O | Asymptotická časová a prostorová složitost (Big O notace), porovnání tříd složitosti, `list` vs. `set`/`dict`, profilování (`cProfile`, `tracemalloc`) a měření času (`time.perf_counter`) | Hotovo (C++, Python) |
| 2. [Řadicí](./01-zakladni-algoritmy/01-radici-algoritmy/) a [vyhledávací](./01-zakladni-algoritmy/02-vyhledavaci-algoritmy/) algoritmy | Řazení a vyhledávání | SelectionSort, BubbleSort, InsertionSort, MergeSort, QuickSort, lineární a binární vyhledávání (`bisect`), `set`/`dict`. Porovnání s vestavěným Timsortem (`sorted()`, `list.sort(key=...)`) | Hotovo (C++, Python) |
| 3. [Rekurze a Backtracking](./01-zakladni-algoritmy/03-rekurze/) | Rekurzivní postupy | Rekurzivní myšlení, princip rozděl a panuj, Hanojské věže, hloubka rekurze (`sys.getrecursionlimit`), technika backtrackingu (problém N dam) | Hotovo (C++, Python) |
| 4. [Vlastní datové struktury](./03-datove-struktury/) | Lineární a prioritní struktury | Objektová implementace struktur: Spojový seznam (`SpojovySeznam`, `Uzel`), Zásobník (`Zasobnik`), Fronta (`Fronta` s `collections.deque`), Prioritní fronta a halda (`heapq`) | Hotovo (C++, Python) |
| 5. [Grafové algoritmy](./02-grafove-algoritmy/) | Reprezentace a prohledávání | Reprezentace grafu v Pythonu (seznam sousedů pomocí `dict` / `defaultdict`, matice sousednosti). Prohledávání do šířky (BFS) a hloubky (DFS), detekce cyklů a komponent | Hotovo (C++, Python) |
| 6. [Hledání nejkratších cest](./02-grafove-algoritmy/) | Nejkratší cesty | Dijkstrův algoritmus a informované hledání A* s prioritní frontou (`heapq`), hledání cest v bludišti a na 2D mřížce ([`bludiste_grid.py`](./02-grafove-algoritmy/bludiste_grid.py)) | Hotovo (C++, Python) |
| 7. [Cachování a memoizace](./05-cachovani/) | Cache a optimalizace volání | Tradeoff čas vs. paměť (*cache hit* / *miss*), ruční cache v `dict`, dekorátory `@functools.cache` a `@functools.lru_cache`, hashovatelnost klíčů, `cached_property`, TTL cache (`time.monotonic()`) | Hotovo (C++, Python) |
| 8. [Dynamické programování](./06-dynamicke-programovani/) | Optimalizace a podproblémy | Memoizace shora dolů (`@functools.cache`) vs. tabulková metoda zdola nahoru. Fibonacci, schody, mince, úloha 0/1 batohu (včetně rekonstrukce), nejdelší rostoucí podposloupnost (LIS) | Hotovo (C++, Python) |
