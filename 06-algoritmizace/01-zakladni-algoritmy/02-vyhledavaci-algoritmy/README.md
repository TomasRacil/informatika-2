# 02 - Vyhledávací algoritmy

Jak najít hodnotu v kolekci dat? Efektivita hledání kriticky závisí na tom, zda jsou data seřazená.

## 2.1 Lineární vyhledávání: Složitost $O(n)$

Nejjednodušší způsob. Prostě projdeme celé pole prvek po prvku od začátku do konce a porovnáme každý prvek s hledanou hodnotou.

* **Výhoda:** Funguje na jakýchkoliv (i neseřazených) datech.
* **Nevýhoda:** V nejhorším případě (když prvek v poli není) musíme projít celé pole. Pro 1 miliardu prvků provedeme 1 miliardu porovnání.
* **Návratová hodnota:** Typicky vrací *index* nalezeného prvku, nebo speciální hodnotu (např. `-1`), pokud prvek nebyl nalezen.

## 2.2 Binární vyhledávání: Složitost $O(\log n)$

Extrémně efektivní algoritmus, který má ale jednu klíčovou **podmínku: data musí být seřazená.**

Princip "půlení intervalu":
1.  Vezmeme seřazené pole a nastavíme hranice `left = 0` a `right = velikost - 1`.
2.  Podíváme se na prvek uprostřed intervalu (`middle = (left + right) / 2`).
3.  **Shoda:** Pokud je `pole[middle]` prvek, který hledáme, máme hotovo (vrátíme `middle`).
4.  **Hledaný prvek je menší:** Pokud je náš cíl *menší* než `pole[middle]`, víme jistě, že musí být v levé polovině. Zahodíme pravou polovinu posunutím hranice: `right = middle - 1`.
5.  **Hledaný prvek je větší:** Pokud je náš cíl *větší* než `pole[middle]`, musí být v pravé polovině. Zahodíme levou polovinu: `left = middle + 1`.
6.  Opakujeme kroky 2-5, dokud `left <= right`. Pokud se intervaly překříží (`left > right`), prvek v poli není (vrátíme `-1`).

* **Výhoda:** Neuvěřitelně rychlé. Pro 1 miliardu prvků provedeme maximálně $\approx 30$ porovnání.
* **Nevýhoda:** Vyžaduje seřazená data.

## 2.3 Vyhledávání v Pythonu: hotové prostředky

Ručně psaná smyčka je dobrá na pochopení principu, ale v praxi používáme
vestavěné funkce. Jsou implementované v C, takže jsou řádově rychlejší než
stejný algoritmus zapsaný v Pythonu.

### Operátor `in` a `list.index()`

* `x in kolekce` vrací `bool`. U seznamu (obecně u sekvence) projde prvky
  postupně – složitost **O(n)**.
* `kolekce.index(x)` vrací index prvního výskytu, také **O(n)**.
* Zásadní rozdíl: `in` při nenalezení vrátí `False`, ale `index()` **vyhodí
  `ValueError`**. Kdo na to zapomene, dostane výjimku tam, kde čekal `-1`.

```python
data = [4, 1, 8, 3, 42]

42 in data          # True
99 in data          # False
data.index(42)      # 4

try:
    data.index(99)
except ValueError:
    print("prvek tam není")
```

### Modul `bisect`: binární vyhledávání ze standardní knihovny

Modul `bisect` pracuje nad **seřazeným** seznamem a nabízí O(log n) hledání
bez jediného řádku vlastního kódu:

* `bisect_left(pole, x)` – index prvního prvku `>= x` (hledání a vkládání
  před duplicity),
* `bisect_right(pole, x)` – index prvního prvku `> x` (vkládání za duplicity),
* `insort(pole, x)` – vloží prvek na správné místo, aby pole zůstalo seřazené.

```python
import bisect

pole = [1, 3, 5, 7, 9]

bisect.bisect_left(pole, 5)     # 2 – prvek nalezen
bisect.bisect_left(pole, 6)     # 3 – vkládací pozice
bisect.bisect_right(pole, 5)    # 3 – první prvek za duplicitami

bisect.insort(pole, 6)          # pole -> [1, 3, 5, 6, 7, 9]
```

Důsledky, které je dobré znát:

* `bisect_left` **neověřuje**, že prvek v poli opravdu je – vrací vždy pozici.
  Korektní test je `i < len(pole) and pole[i] == x`.
* Počet výskytů hodnoty zjistíme jako
  `bisect_right(pole, x) - bisect_left(pole, x)`, opět v O(log n).
* `insort` hledá pozici v O(log n), ale samotné vložení je **O(n)** – seznam
  musí posunout všechny následující prvky.
* Od Pythonu 3.10 mají funkce parametr `key=`, takže lze hledat podle odvozené
  hodnoty (např. `key=len`).

### Vyhledávání v `set` a `dict`: O(1)

`set` a `dict` nejsou pole, ale **hashovací tabulky**. Z hodnoty se spočítá
hash, podle něj se skočí přímo do správné přihrádky a porovná se (v průměru)
jediný kandidát. Hledání je proto **O(1)** – nezávislé na počtu prvků.

```python
data = [4, 1, 8, 3, 42]

mnozina = set(data)              # jednorázově O(n)
42 in mnozina                    # O(1)

slovnik = {hodnota: i for i, hodnota in enumerate(data)}
42 in slovnik                    # O(1) – hledá mezi KLÍČI
slovnik[42]                      # 4 – přímý přístup k hodnotě
```

Podmínkou je **hashovatelnost**: klíčem může být jen neměnný objekt (číslo,
řetězec, `tuple`). `list` ani `dict` hashovatelné nejsou, takže je nelze
vložit do množiny ani použít jako klíč.

### Srovnání složitostí

| Operace | Struktura | Složitost | Poznámka |
| :--- | :--- | :--- | :--- |
| `x in kolekce` | `list`, `tuple` | O(n) | projde prvky postupně |
| `kolekce.index(x)` | `list` | O(n) | při nenalezení `ValueError` |
| `bisect_left` / `bisect_right` | seřazený `list` | O(log n) | data musí být seřazená |
| `insort` | seřazený `list` | O(n) | hledání O(log n), posun O(n) |
| `x in kolekce` | `set` | O(1) průměrně | hashovací tabulka |
| `klic in slovnik` | `dict` | O(1) průměrně | hledá mezi klíči |
| `slovnik[klic]` | `dict` | O(1) průměrně | `KeyError` při nenalezení |
| `set.add` / `dict[klic] = v` | `set`, `dict` | O(1) amortizovaně | občasné přehashování |
| `sorted(pole)` | `list` | O(n log n) | nutný předpoklad pro `bisect` |

**Jak se rozhodnout:**

* Hodnota se hledá jednou nebo dvakrát v malém poli → `in` nebo `index()`,
  kód je krátký a dost rychlý.
* Dotazů je mnoho a na pořadí nezáleží → postavte `set` (nebo `dict`), každý
  dotaz je pak O(1).
* Data jsou seřazená a potřebujete pořadí, rozsahy nebo sousedy → `bisect`.
* Data se často mění → `set`/`dict`; `insort` do seznamu je O(n) a při mnoha
  vkládáních zdržuje.

Praktické ukázky najdete v `01-linearni-vyhledavani/main.py`,
`02-binarni-vyhledavani/main.py` a v notebooku `teorie.ipynb`.