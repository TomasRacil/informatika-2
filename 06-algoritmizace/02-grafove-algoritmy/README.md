# 02 - Grafové algoritmy

Grafy jsou základní datové struktury, které modelují vztahy mezi objekty. Skládají se z množiny **vrcholů** (uzlů, *vertices*, značíme $V$) a množiny **hran** (*edges*, značíme $E$), které vrcholy propojují. Využívají se v navigacích (hledání nejkratší trasy), sociálních sítích (přátelství, doporučení), počítačových sítích (směrování paketů), překladačích (závislosti) či plánování úloh.

### Základní pojmy

* **Neorientovaný vs. orientovaný graf:** V neorientovaném grafu je hrana obousměrná (přechod mezi `A` a `B` funguje oběma směry). V orientovaném grafu (*digraf*) má hrana směr `A → B` (např. jednosměrná ulice nebo odkaz na webu).
* **Ohodnocený (vážený) vs. neohodnocený graf:** V ohodnoceném grafu má každá hrana číselnou **váhu** (vzdálenost v km, čas v minutách, cenu). V neohodnoceném grafu mají všechny hrany stejnou „cenu“ 1 krok.
* **Stupeň vrcholu:** Počet hran připojených k vrcholu (u orientovaných rozlišujeme vstupní a výstupní stupeň).
* **Cesta a cyklus:** Cesta je posloupnost vrcholů spojených hranami. Cyklus je cesta, která začíná i končí ve stejném vrcholu.

## Reprezentace grafu v paměti

V paměti počítače nejčastěji reprezentujeme graf dvěma způsoby:

1. **Matice sousednosti (Adjacency Matrix):**
   * 2D pole rozměru $V \times V$, kde `matice[i][j] == 1` (případně váha hrany) znamená, že existuje hrana z `i` do `j`.
   * **Výhoda:** Zjištění, zda existuje hrana mezi dvěma vrcholy, trvá $O(1)$.
   * **Nevýhoda:** Paměťová složitost je vždy $O(V^2)$, což je neefektivní pro velké **řídké grafy** (např. silniční síť s miliony křižovatek, kde každá vede jen do pár dalších).
2. **Seznam sousednosti (Adjacency List):**
   * Každý vrchol má uložen pouze seznam svých přímých sousedů (v C++ např. `std::map<int, std::vector<Edge>>`, v Pythonu `dict[int, list[Hrana]]`).
   * **Výhoda:** Paměťová složitost je pouze $O(V + E)$ a procházení sousedů vrcholu je velmi rychlé.
   * **Nevýhoda:** Zjištění existence konkrétní hrany $(u, v)$ vyžaduje projití sousedů vrcholu $u$, tedy $O(\deg(u))$.

> **Tip – vrcholy jako klíče slovníku:** V Pythonu vrcholy nemusí být jen čísla `0..V-1`. Seznam sousednosti se přirozeně zapíše jako `dict[str, list[str]]`, kde klíčem je **jméno vrcholu** (město, jeskyně, uživatel):
>
> ```python
> graf: dict[str, list[str]] = {
>     "Praha": ["Brno", "Plzeň"],
>     "Brno": ["Praha", "Ostrava"],
>     "Ostrava": ["Brno"],
>     "Plzeň": ["Praha"],
> }
> ```
>
> U neorientovaného grafu přidáváme hranu na obě strany (`graf["Praha"].append("Brno")` i `graf["Brno"].append("Praha")`). Procházení je pak stejné jako u číselných vrcholů – jen místo `range(V)` iterujeme přes klíče slovníku a místo pole vzdáleností použijeme `dict[str, int]`. Přesně takto je postavené cvičení 8 s jeskyněmi.

## BFS (Breadth-First Search) – Prohledávání do šířky

BFS prohledává graf po „vrstvách“ podle vzdálenosti (počtu hran) od startovního vrcholu. Nejprve navštíví startovní vrchol (vrstva 0), poté všechny jeho přímé sousedy (vrstva 1), pak sousedy sousedů (vrstva 2) atd.

* **Datová struktura:** **Fronta (Queue)** – FIFO (*First In, First Out*, v Pythonu `collections.deque`).
* **Postup:**
  1. Vlož `start` do fronty a ihned ho označ jako navštívený.
  2. Dokud fronta není prázdná, odeber vrchol `u` ze začátku fronty.
  3. Projdi všechny nenavštívené sousedy `v` vrcholu `u`, označ je jako navštívené (aby se do fronty nedostaly vícekrát) a vlož je na konec fronty.
* **Proč zaručuje nejkratší cestu:** Díky průchodu po vrstvách platí, že jakmile na cíl narazíme poprvé, cesta k němu má zaručeně nejmenší možný počet hran.
* **Využití:** Nejkratší cesta v **neohodnoceném** grafu, hledání v bludišti, šíření signálu / nákazy, web crawling.
* **Složitost:** Časová $O(V + E)$, paměťová $O(V)$.

## DFS (Depth-First Search) – Prohledávání do hloubky

DFS se snaží jít vždy co nejdále po jedné větvi, dokud nenarazí na slepý konec nebo již navštívený vrchol. Teprve poté se vrací (*backtracking*) na poslední křižovatku a zkouší další větev.

* **Datová struktura:** **Zásobník (Stack)** – LIFO (*Last In, First Out*), případně **Rekurze** (která využívá zásobník volání funkcí).
* **Postup:**
  1. Označ aktuální vrchol `u` jako navštívený.
  2. Pro každého nenavštíveného souseda `v` rekurzivně zavolej DFS (nebo ho vlož na zásobník).
* **Vlastnosti:** DFS **nezaručuje** nalezení nejkratší cesty, ale má menší paměťové nároky u hlubokých grafů a přirozeně prozkoumává celé větve.
* **Využití:** Detekce cyklů v grafu, topologické řazení (např. pořadí kompilace/závislostí), hledání komponent souvislosti, generování všech cest.
* **Detekce cyklu (zpětná hrana):** Vrcholům při DFS přiřadíme barvu podle stavu – **bílá** = dosud nenavštívený, **šedá** = právě rozpracovaný (leží na zásobníku rekurze), **černá** = zcela dokončený. Pokud DFS z vrcholu `u` narazí na souseda, který je **šedý**, vede tudy **zpětná hrana** a graf obsahuje cyklus. U neorientovaného grafu je nutné přeskočit hranu, po které jsme do `u` přišli (jinak by každá hrana vypadala jako cyklus).
* **Složitost:** Časová $O(V + E)$, paměťová $O(V)$.

## Dijkstrův algoritmus

Slouží k nalezení nejkratší cesty v **ohodnoceném** grafu, kde mají hrany různé **váhy** (např. délku silnice, čas průchodu, cenu).

* **Nutná podmínka:** Váhy všech hran musí být **nezáporné** ($\ge 0$). Pokud by existovala záporná hrana, hladová volba nejbližšího vrcholu by mohla selhat (pro záporné hrany se používá např. Bellmanův–Fordův algoritmus).
* **Datová struktura:** **Prioritní fronta** (`std::priority_queue` v C++, `heapq` v Pythonu), která vždy efektivně vybere vrchol s nejmenší dosud známou vzdáleností.
* **Princip (Relaxace hran):**
  1. Vzdálenost ke `start` nastav na `0`, ke všem ostatním vrcholům na `∞`.
  2. Z prioritní fronty vyber vrchol `u` s nejmenší vzdáleností `d`. (Pokud je `d` větší než již známá nejlepší vzdálenost do `u`, záznam přeskoč.)
  3. Pro každou odchozí hranu $(u, v)$ s vahou $w$ ověř, zda cesta přes `u` není kratší: pokud $d + w < \text{vzd}[v]$, aktualizuj $\text{vzd}[v] = d + w$, zapamatuj si předchůdce `pred[v] = u` a vlož `(vzd[v], v)` do prioritní fronty.
* **Složitost:** Časová $O((V + E) \log V)$ (pro souvislé grafy zjednodušeně $O(E \log V)$), paměťová $O(V + E)$.

## A* (A-star) algoritmus

A* je informovaný vyhledávací algoritmus, který rozšiřuje Dijkstrův algoritmus o **heuristiku** (odhad zbývající vzdálenosti do cíle). Zatímco Dijkstra prohledává graf rovnoměrně do všech směrů, A* upřednostňuje vrcholy, které leží směrem k cíli.

* **Hodnoticí funkce:** Pro každý vrchol $n$ počítá $f(n) = g(n) + h(n)$, kde:
  * $g(n)$ je dosavadní přesná cena cesty ze startu do vrcholu $n$,
  * $h(n)$ je heuristický odhad ceny z $n$ do cíle (např. vzdušná / euklidovská vzdálenost na mapě).
* **Přípustná heuristika (Admissible):** Aby A* zaručil nalezení optimální (nejkratší) cesty, nesmí heuristika $h(n)$ nikdy **nadhodnocovat** skutečnou cenu cesty do cíle ($h(n) \le h^*(n)$).
* **Datová struktura:** Prioritní fronta (`heapq`), řazená podle $f(n) = g(n) + h(n)$.
* **Využití:** Navigace v mapách, hledání cest ve hrách (pathfinding na mřížce), robotika.
* **Složitost:** V nejhorším případě $O(E \log V)$ (jako Dijkstra při $h(n) = 0$), v praxi s dobrou heuristikou výrazně rychlejší, protože navštíví jen zlomek vrcholů.

---

### Přehledové srovnání algoritmů

| Algoritmus | Datová struktura | Váhy hran | Zaručuje nejkratší cestu? | Časová složitost | Typické použití |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **BFS** | Fronta (`deque`) | Neohodnocený | **Ano** (počet hran) | $O(V + E)$ | Nejkratší cesta v bludišti, úrovně |
| **DFS** | Zásobník / Rekurze | Libovolné | **Ne** | $O(V + E)$ | Cykly, topologické řazení, všechny cesty |
| **Dijkstra** | Prioritní fronta (`heapq`) | Nezáp. ($\ge 0$) | **Ano** (součet vah) | $O(E \log V)$ | Navigace, mapy, síťové směrování |
| **A\*** | Prioritní fronta (`heapq`) | Nezáp. ($\ge 0$) | **Ano** (při přípustné $h$) | $O(E \log V)$ (v praxi méně) | Mapy, hry (pathfinding s cílem) |

---

### Srovnání průchodu

Představte si, že hledáte někoho v budově:
* **BFS:** Prohledáte celé přízemí, pak celé první patro, pak celé druhé patro...
* **DFS:** Vběhnete do prvních dveří, běžíte chodbou až na konec, pak do schodů až na půdu, a když narazíte na zeď, vracíte se o křižovatku zpět.

---

## Hledání cest na mřížce (2D grid / bludiště)

Řada úloh není zadaná jako seznam hran, ale jako **2D mřížka** – bludiště, mapa terénu, šachovnice, pole ve hře. Graf z ní vznikne implicitně: každá buňka `(r, c)` je vrchol a hrany vedou na její sousedy. Stěny (v bludišti znak `#`) v grafu vůbec nejsou – při generování sousedů je prostě přeskočíme.

### Reprezentace sousedů pomocí 4 směrů (dr, dc)

Pohyby zapíšeme jako pole posunů, což nahradí čtyři opakované `if` bloky:

```python
SMERY = ((-1, 0), (1, 0), (0, -1), (0, 1))  # nahoru, dolů, vlevo, vpravo

def sousedi(r: int, c: int, radky: int, sloupce: int) -> list[tuple[int, int]]:
    return [(r + dr, c + dc) for dr, dc in SMERY
            if 0 <= r + dr < radky and 0 <= c + dc < sloupce]
```

Podmínka `0 <= ... < rozměr` je jediná ochrana proti vylezení z mřížky. Pro 8 směrů stačí přidat i diagonály `(±1, ±1)` – heuristika se pak musí změnit (viz níže).

### Jaký algoritmus zvolit

* **Bludiště bez cen (každý krok = 1):** BFS s `collections.deque`. Procházení po vrstvách zaručí nejmenší počet kroků a heuristika není potřeba.
* **Mapa s cenou průchodu buňkou:** Dijkstra (cíl neznáme / počítáme vzdálenosti všude) nebo A* (cíl známe a chceme prozkoumat méně buněk).
* **Cena startu:** obvykle se platí až cena *vstupní* buňky, start má cenu 0 – při sčítání se to snadno splete.

### Manhattanská heuristika pro A*

Pro pohyb po 4 směrech je nejmenší možný počet kroků mezi buňkami `a` a `b` roven

$$h(a) = |a_r - b_r| + |a_c - b_c|,$$

tedy **Manhattanská vzdálenost** („taxíkem po mřížce“). Protože každý krok stojí alespoň 1, heuristika nikdy nepřestřelí skutečnou cenu do cíle – je **přípustná**, a A* proto najde optimální cestu. Pokud by některá buňka stála méně než 1, musíme `h` vynásobit minimální cenou kroku, jinak by heuristika přestala být přípustná. Pro 8 směrů s diagonálou za cenu 1 se používá *octile* vzdálenost.

### Kde to najdete v praxi

* `bludiste_grid.py` a `bludiste_grid.cpp` (tato složka) – kompletní ukázky v Pythonu i C++17: BFS v neohodnoceném bludišti s vykreslením cesty a srovnání Dijkstry s A* na mapě terénu (počet navštívených buněk vs. cena cesty).
* `../../priklady-z-hodin/2026-2027ZS/cvicne_priklady/8_grafove_algoritmy_a_jeskyne/` – BFS, DFS s generátorem a Dijkstra na grafu jeskyní s pojmenovanými vrcholy (`dict[str, set[str]]`).
* `../../priklady-z-hodin/2026-2027ZS/aoc2021_15/` – Advent of Code 2021, den 15: Dijkstra na 2D mapě rizik, kde jsou ceny přímo v buňkách.

---

## Cvičení k procvičení

1. **Neorientovaný graf a stupeň vrcholů:**
   Upravte třídu `Graf` tak, aby podporovala parametr `orientovany: bool = True` v konstruktoru. Přidejte metodu `stupen_vrcholu(vrchol)`, která vrátí počet sousedů daného vrcholu.
2. **Nejkratší cesta v neohodnoceném grafu (BFS):**
   Rozšiřte metodu `bfs` tak, aby přijímala i cílový vrchol `cil` a vrátila konkrétní nejkratší cestu (seznam vrcholů od `start` po `cil`), případně `None`, pokud cesta neexistuje.
3. **Detekce dosažitelnosti / cyklu (DFS):**
   Napište pomocí DFS metodu `je_dosazitelny(start, cil) -> bool`, která ověří, zda z vrcholu `start` vede cesta do `cil`.
4. **Dijkstrův algoritmus pro mapu měst:**
   Vytvořte graf s textovými názvy měst (např. `"Praha"`, `"Brno"`, `"Ostrava"`, `"Plzeň"`) a vzdálenostmi v km. Najděte nejkratší trasu mezi dvěma vybranými městy.