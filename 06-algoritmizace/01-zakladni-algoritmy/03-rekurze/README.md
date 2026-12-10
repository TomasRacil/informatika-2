# 03 - Rekurze

Rekurze je programovací technika, při které **funkce volá sama sebe**, aby vyřešila menší část stejného problému. Je to alternativa k iteraci (cyklům) a pro mnoho algoritmů (Quick Sort, Merge Sort, prohledávání stromů) je to nejpřirozenější způsob implementace.

Každá rekurzivní funkce musí mít dvě klíčové části:

1.  **Základní případ (Base Case):** Podmínka, která rekurzi **ukončí**. Bez ní by funkce volala sama sebe donekonečna a program by spadl (chyba "Stack Overflow" - přetečení zásobníku).
2.  **Rekurzivní krok (Recursive Step):** Místo, kde funkce volá sama sebe, ale s "menším" nebo "jednodušším" vstupem, který se postupně **blíží základnímu případu**.

## Příklad 1: Faktoriál

Matematická definice faktoriálu ($n!$) je přirozeně rekurzivní:
* $0! = 1$ **(Základní případ)**
* $n! = n \cdot (n-1)!$ **(Rekurzivní krok)**

Volání `faktorial(4)` se rozpadne takto:
1.  `faktorial(4)` -> 4 * `faktorial(3)`
2.  `faktorial(3)` -> 3 * `faktorial(2)`
3.  `faktorial(2)` -> 2 * `faktorial(1)`
4.  `faktorial(1)` -> 1 * `faktorial(0)`
5.  `faktorial(0)` -> vrátí 1 (Base Case)
6.  Zpětné násobení: 1 * 1 * 2 * 3 * 4 = 24

## Příklad 2: Fibonacciho posloupnost

Čísla v posloupnosti, kde každé další číslo je součtem dvou předchozích: 0, 1, 1, 2, 3, 5, 8, 13, ...

* $fib(0) = 0$ **(Základní případ 1)**
* $fib(1) = 1$ **(Základní případ 2)**
* $fib(n) = fib(n-1) + fib(n-2)$ **(Rekurzivní krok)**

Tato implementace je sice elegantní, ale **extrémně neefektivní** (exponenciální složitost), protože stejné hodnoty počítá mnohokrát dokola. Je to ale perfektní ukázka rekurzivního myšlení.

## Hloubka rekurze v Pythonu

Každé volání funkce si zabírá jeden rámec na **zásobníku volání** (call stack). Python neprovádí optimalizaci koncových volání (tail call optimization), takže i elegantně zapsaná rekurze spotřebuje jeden rámec na každou úroveň. Hloubku hlídá interpret:

* `sys.getrecursionlimit()` – vrátí aktuální limit; výchozí hodnota je **1000**.
* `sys.setrecursionlimit(n)` – limit změní; platí pro celý proces, ne jen pro jednu funkci.
* Při překročení limitu Python vyhodí výjimku **`RecursionError`** (podtřída `RuntimeError`).

Praktické důsledky:

* Rekurzivní `faktorial(1000)` s výchozím limitem nespočítáte – rekurze se zanoří o úroveň hlouběji, než je počet volání, a část zásobníku už zabírá spuštěný program. Iterativní verze stejný problém nemá.
* `sys.setrecursionlimit(100_000)` **není** dobrý nápad: rámce skutečně leží v paměti a příliš vysoký limit může shodit celý interpret (segfault) místo toho, aby vyhodil `RecursionError`. Limit zvyšujte jen výjimečně a vždy ho vraťte zpět.
* Hloubku rekurze snižte raději **lepším algoritmem** (např. memoizací níže), ne zvyšováním limitu.
* Hloubka roste lineárně s `n` u faktoriálu i u Hanojských věží, ale jen logaritmicky u binárního vyhledávání a Merge Sortu.

## Princip Rozděl a panuj (Divide and Conquer)

Rekurzivní strategie postavená na třech krocích:

1. **Rozděl (Divide):** problém rozdělíme na několik menších podproblémů **stejného typu**.
2. **Vyřeš (Conquer):** podproblémy vyřešíme rekurzivně; dostatečně malé zvládneme přímo – to je základní případ.
3. **Spoj (Combine):** z dílčích řešení složíme řešení původního problému.

Typičtí zástupci: Merge Sort a Quick Sort, binární vyhledávání, Hanojské věže, násobení velkých matic (Strassen) nebo FFT. Když se problém dělí na poloviny, je hloubka rekurze jen $\log_2 n$ – pro milion prvků asi 20 úrovní, takže limitu zásobníku se nebojíme. Časová složitost bývá $O(n \log n)$.

## Příklad 3: Hanojské věže

**Zadání:** Máme tři tyče `A`, `B`, `C`. Na tyči `A` je `n` disků různé velikosti, nejmenší nahoře. Cílem je přenést všechny disky na tyč `C` za dvou pravidel:

* přesouvá se vždy jen **jeden** disk,
* **větší disk nesmí ležet na menším**.

**Rekurzivní myšlenka** (rozděl a panuj):

1. přenes `n-1` menších disků z `A` na pomocnou tyč `B`,
2. přenes největší disk z `A` na `C`,
3. přenes `n-1` disků z `B` na `C` (pomocná je teď `A`).

Základní případ je `n = 0` – není co přesouvat. Všimněte si, že se úloha v každém kroku zmenší o jeden disk, takže rekurze vždy skončí.

**Počet tahů:** Označme $T(n)$ počet tahů pro `n` disků. Platí $T(0) = 0$ a $T(n) = 2 \cdot T(n-1) + 1$, odkud

$$T(n) = 2^n - 1$$

Pro 3 disky to je 7 tahů, pro 10 disků 1023 tahů, pro 64 disků $2^{64}-1 = 18\,446\,744\,073\,709\,551\,615$ tahů – při jednom tahu za sekundu zhruba 585 miliard let, tedy mnohonásobek stáří vesmíru. Hanojské věže jsou proto klasickou ukázkou **exponenciální** složitosti, kterou žádný trik neobejde.

## Technika backtrackingu (problém N dam)

**Backtracking** je řízené zkoušení možností: zkusíme volbu, rekurzivně pokračujeme, a když se ukáže, že tudy cesta nevede (**slepá ulička**), vezmeme volbu zpět a zkusíme jinou.

Obecné schéma:

1. **Zkus** další možnou volbu (např. sloupec pro dámu).
2. Pokud je volba přípustná, **zapiš ji a rekurzivně** řeš zbytek úlohy.
3. Když rekurze dojde do slepé uličky, **vrať krok zpět** (undo) a zkus další možnost.
4. Když dojdeme k úplnému řešení, uložíme ho (nebo se zastavíme u prvního).

**Problém N dam:** na šachovnici $n \times n$ umístit `n` dam tak, aby se žádné dvě navzájem neohrožovaly – tedy žádné dvě nesdílejí **řádek**, **sloupec** ani **diagonálu**. Dámy umisťujeme po řádcích, takže konflikt řádku nemůže nastat; kontrolujeme jen sloupec a obě diagonály (`abs(sloupec1 - sloupec2) == abs(radek1 - radek2)`).

Pro `n = 4` existují 2 řešení, pro `n = 8` celkem 92 řešení (z toho 12 tříd souměrnosti). Bez prořezávání bychom zkoušeli $n^n$ rozestavení; backtracking jich prověří jen zlomek, protože neplatné částečné rozestavení zahodí dřív, než ho rozvine.

## Neefektivita naivního Fibonacciho a memoizace

Naivní rekurzivní `fib(n)` volá `fib(n-1)` a `fib(n-2)`, takže se strom volání větví a **stejné hodnoty počítá mnohokrát**. Počet volání roste exponenciálně ($O(2^n)$): `fib(30)` potřebuje přibližně 2,7 milionu volání, `fib(40)` přes 300 milionů a `fib(50)` desítky miliard – naivní verze je odsud prakticky nepoužitelná.

**Memoizace (cachování)** výsledek uloží a při dalším volání se stejnými argumenty ho vrátí z paměti. V Pythonu 3.9+ stačí dekorátor:

```python
import functools

@functools.cache
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
```

`@functools.cache` je zkratka pro `@lru_cache(maxsize=None)`. S ním se každé `n` spočítá **jednou**, složitost spadne z $O(2^n)$ na $O(n)$ (za cenu $O(n)$ paměti).

Na co si dát pozor:

* Cache je **globální pro celý proces** a drží se i mezi voláními – `fib.cache_clear()` ji vyprázdní, `fib.cache_info()` ukáže počty zásahů (`hits`) a výpočtů (`misses`).
* Argumenty musí být **hashovatelné** (čísla, řetězce, ntice – ne seznamy).
* Memoizace **nezvyšuje limit rekurze**: `fib(5000)` s cache pořád narazí na `RecursionError`, protože se rekurze zanoří 5000 úrovní. Řešením je iterativní verze s konstantní pamětí, která zvládne i statisíce členů.
* Cachovat má smysl jen funkce, které jsou **čisté** – stejný vstup dává stejný výstup a výsledek nezávisí na globálním stavu.

## Soubory v této složce

| Soubor | Co obsahuje |
| :--- | :--- |
| `01-faktorial/main.py`, `main.cpp` | rekurzivní a iterativní faktoriál, měření času, `sys.getrecursionlimit()`, `RecursionError` |
| `02-fibonacciho-posloupnost/main.py`, `main.cpp` | naivní rekurze s měřením času vs. `@functools.cache` a iterativní verze |
| `03-hanojske-veze/main.py`, `main.cpp` | rekurzivní řešení pro `n` disků, výpis tahů, ověření počtu $2^n-1$ (v Pythonu i C++17) |
| `04-backtracking-n-dam/main.py`, `main.cpp` | backtracking pro N dam, vykreslení šachovnice pro `n = 4`, počet řešení pro `n = 8` (v Pythonu i C++17) |
| `teorie.ipynb` | interaktivní notebook – všechny pojmy výše s živými ukázkami |

## Shrnutí

**Rekurzi použijte, když:**

* se problém přirozeně skládá z menších instancí téhož problému (stromy, grafy, Hanojské věže),
* jde o rozděl a panuj s logaritmickou hloubkou (Merge Sort, binární vyhledávání),
* potřebujete systematicky projít mnoho kombinací (backtracking).

**Rekurzi nepoužívejte, když:**

* jde o jednoduchý lineární průchod – cyklus je kratší, rychlejší a bez rizika `RecursionError`,
* hloubka roste s `n` a `n` může být velké (faktoriál, Fibonacci, součet pole),
* se bez memoizace neobejdete – pak je často lepší iterativní řešení s tabulkou.

Tři pravidla na závěr:

1. Bez **základního případu** rekurze neskončí – dřív nebo později přijde `RecursionError`.
2. Rekurze má vždy **skončit u menšího vstupu**; jinak je to jen nekonečná smyčka s jinou syntaxí.
3. **Hloubka rekurze = spotřeba zásobníku.** Měřte ji (`sys.getrecursionlimit()`) a snižujte ji algoritmem, ne zvyšováním limitu.
