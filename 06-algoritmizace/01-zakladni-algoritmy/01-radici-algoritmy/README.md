# Třídicí algoritmy

Tento dokument shrnuje základní pojmy týkající se třídění dat a popisuje principy vybraných třídicích algoritmů.

## Základní pojmy

* **Třídění:** Proces uspořádání prvků v určitém pořadí (např. vzestupně, sestupně) podle daného kritéria.
* **Setříděná posloupnost:** Posloupnost prvků, které jsou uspořádány podle daného kritéria.

### Stabilita třídění

Stabilita třídicího algoritmu určuje, jak se algoritmus chová k prvkům se stejným klíčem (hodnotou, podle které se třídí).

* **Stabilní algoritmus:** Zachovává původní relativní pořadí stejných prvků.
    * **Příklad:** Máme seznam studentů seřazený podle jména. Pokud je seřadíme stabilním algoritmem podle věku, studenti se stejným věkem zůstanou seřazeni podle abecedy.
* **Nestabilní algoritmus:** Nemusí zachovat původní pořadí stejných prvků.
    * **Příklad:** Při použití nestabilního algoritmu na stejném seznamu studentů by se studenti se stejným věkem mohli objevit v libovolném pořadí.

> **Proč je stabilita důležitá?**
>
> Stabilita je důležitá v situacích, kdy data již byla setříděna podle jednoho kritéria a chceme je setřídit podle dalšího kritéria, aniž bychom narušili původní pořadí.

### Složitost algoritmu

Složitost algoritmu vyjadřuje jeho efektivitu. Měří se z hlediska:

* **Časové složitosti:** Udává, jak dlouho algoritmus trvá v závislosti na velikosti vstupních dat (např. počet prvků v poli).
* **Prostorové složitosti:** Udává, kolik paměti algoritmus spotřebuje v závislosti na velikosti vstupních dat.

#### Notace "velké O"

Složitost se obvykle vyjadřuje pomocí notace "velké O", která popisuje horní hranici růstu funkce. Budeme se jí věnovat detailně v sekci `04-analyza-slozitosti/`. Prozatím si vystačíme se základním přehledem:

* **O(1):** Konstantní složitost - čas/paměť se nemění s velikostí dat.
* **O($\log n$):** Logaritmická složitost - velmi efektivní, čas roste extrémně pomalu.
* **O(n):** Lineární složitost - čas roste přímo úměrně velikosti dat.
* **O($n \log n$):** Lineárně-logaritmická složitost - velmi efektivní pro třídicí algoritmy.
* **O($n^2$):** Kvadratická složitost - neefektivní, čas roste s druhou mocninou velikosti dat.

---

## Třídicí algoritmy

### 1. Selection sort (třídění výběrem)

**Princip:**
1.  Algoritmus prochází nesetříděnou část pole a hledá v ní nejmenší prvek.
2.  Nalezený nejmenší prvek prohodí s prvním prvkem nesetříděné části.
3.  Tím se první prvek stává součástí setříděné části pole.
4.  Algoritmus se opakuje pro zbytek nesetříděné části, dokud není celé pole setříděné.

**Ilustrace:**

![alt selection sort ilustration](https://tutorialhorizon.com/static/media/algorithms/2019/01/Selection-Sort-Gif.gif)

**Vlastnosti:**
* **Časová složitost:** $O(n^2)$
* **Stabilita:** Nestabilní
* **Využití:** Jednoduchá implementace, vhodný pro výuku, ale neefektivní pro velká data.

### 2. Bubble sort (bublinkové třídění)

**Princip:**
1.  Algoritmus prochází pole a porovnává sousední prvky.
2.  Pokud jsou sousední prvky v nesprávném pořadí, prohodí je.
3.  Tímto způsobem se "bublají" větší prvky směrem ke konci pole.
4.  Algoritmus opakuje procházení pole, dokud nejsou všechny prvky na svém místě.

**Ilustrace:**

![alt bubble sort ilustration](https://upload.wikimedia.org/wikipedia/commons/c/c8/Bubble-sort-example-300px.gif)

**Vlastnosti:**
* **Časová složitost:** $O(n^2)$
* **Stabilita:** Stabilní
* **Využití:** Pouze pro výuku, jeden z nejpomalejších algoritmů.

### 3. Insertion sort (třídění vkládáním)

**Princip:**
1.  Algoritmus si představí pole rozdělené na seřazenou (na začátku jen 1. prvek) a neseřazenou část.
2.  Postupně bere prvky z neseřazené části.
3.  Každý prvek "vloží" na správné místo v již seřazené části tím, že posouvá větší prvky doprava, aby mu uvolnily místo.

**Ilustrace:**

![alt insertion sort ilustration](https://upload.wikimedia.org/wikipedia/commons/0/0f/Insertion-sort-example-300px.gif)

**Vlastnosti:**
* **Časová složitost:** $O(n^2)$
* **Stabilita:** Stabilní
* **Využití:** Velmi efektivní pro malá data nebo pro *téměř seřazená* data (v nejlepším případě $O(n)$).

### 4. Merge sort (třídění sléváním)

**Princip:** (Paradigma "Rozděl a panuj")
1.  **Rozděl:** Pole se rekurzivně rozděluje na poloviny, dokud nezískáme podpole o jednom prvku (triviálně setříděné).
2.  **Panuj (Slučuj):** Setříděná podpole se postupně slučují (merge) do větších setříděných polí. Slučování probíhá tak, že se porovnávají prvky z obou polí a menší z nich se vloží do výsledného pole.

**Ilustrace:**

![alt merge sort ilustration](https://upload.wikimedia.org/wikipedia/commons/c/cc/Merge-sort-example-300px.gif)

**Vlastnosti:**
* **Časová složitost:** $O(n \log n)$ (zaručená, i v nejhorším případě)
* **Stabilita:** Stabilní
* **Využití:** Velmi efektivní a spolehlivý. Nevýhodou je vyšší prostorová složitost, protože potřebuje pomocné pole o velikosti $O(n)$ pro slévání.

### 5. Quick sort (rychlé třídění)

**Princip:** (Paradigma "Rozděl a panuj")
1.  **Vyber pivot:** Z pole se vybere jeden prvek, tzv. pivot (často první, poslední nebo náhodný).
2.  **Rozděl (Partition):** Pole se přeuspořádá tak, že všechny prvky menší než pivot jsou vlevo od něj a všechny prvky větší (nebo rovné) jsou vpravo od něj. Pivot je tím na své finální pozici.
3.  **Panuj (Rekurze):** Obě části (levá a pravá od pivota) se rekurzivně třídí stejným způsobem.

**Ilustrace:**

![alt quicksort (hoare) ilustration](https://upload.wikimedia.org/wikipedia/commons/9/9c/Quicksort-example.gif)

**Vlastnosti:**
* **Časová složitost:** Průměrná $O(n \log n)$, nejhorší případ $O(n^2)$ (při špatné volbě pivota, např. na již seřazeném poli).
* **Stabilita:** Nestabilní
* **Využití:** V praxi často nejrychlejší algoritmus. Řadí "na místě" (nepotřebuje další pole).

---

## 6. Řazení v Pythonu: `sorted()`, `list.sort()` a Timsort

V praxi v Pythonu nikdy neimplementujeme řazení ručně – jazyk má vestavěné řazení
**Timsort**, které pohání jak funkci `sorted()`, tak metodu `list.sort()`.
Timsort navrhl Tim Peters v roce 2002 pro CPython a jde o **hybridní stabilní
algoritmus** vycházející z merge sortu a insertion sortu.

### 6.1 `sorted()` vs. `list.sort()`

| | `sorted(iterable)` | `seznam.sort()` |
|---|---|---|
| Návratová hodnota | **nový** seznam | `None` |
| Mění vstup | ne | ano, řadí na místě |
| Co lze předat | jakýkoli iterable (seznam, n-tice, řetězec, generátor, `dict`, …) | pouze `list` |
| Paměť navíc | $O(n)$ na nový seznam + $O(n)$ pomocné pole | $O(n)$ pomocné pole |
| Kdy použít | původní data potřebujeme dál, nebo vstup není seznam | chceme ušetřit paměť a původní pořadí nepotřebujeme |

```python
cisla = [5, 1, 4]

nove = sorted(cisla)      # [1, 4, 5], promenna cisla je porad [5, 1, 4]
cisla.sort()              # vraci None, ale cisla je nyni [1, 4, 5]
```

> **Častá chyba:** `cisla = cisla.sort()` – proměnná bude `None`, protože
> `sort()` řadí na místě a nic nevrací.

### 6.2 Parametr `key`

`key` je funkce, která pro každý prvek vrátí hodnotu, podle níž se má řadit.
Python ji zavolá **právě jednou pro každý prvek** (strategie
*decorate–sort–undecorate*), takže i „drahý“ klíč se počítá jen jednou.

```python
slova = ["banan", "Jablko", "hruska"]
sorted(slova)                      # ['Jablko', 'banan', 'hruska']  (ASCII: velká pismena prvni)
sorted(slova, key=str.lower)       # ['banan', 'hruska', 'Jablko']  (bez ohledu na velikost)

studenti = [{"jmeno": "Petr", "vek": 21}, {"jmeno": "Anna", "vek": 20}]
sorted(studenti, key=lambda s: s["vek"])          # podle veku
sorted(studenti, key=itemgetter("vek"))           # totez, ale rychleji (operator.itemgetter)

ntice = [("jablko", 3), ("hruska", 1)]
sorted(ntice, key=lambda t: t[1])                 # podle druheho prvku
sorted(ntice, key=lambda t: (t[1], t[0]))         # vicekriterialni razeni = ntice klicu
```

**Více kritérií:** klíčem může být n-tice – porovnává se po složkách
(lexikograficky). Řazení podle příjmení a při shodě podle jména tedy zapíšeme
jako `key=lambda s: (s.prijmeni, s.jmeno)`.

### 6.3 `reverse=True`

```python
sorted(cisla, reverse=True)                      # sestupne
sorted(studenti, key=lambda s: s["vek"], reverse=True)
```

`reverse=True` **není** totéž jako řazení podle negovaného klíče: je to
efektivnější (prvky se nenegují) a hlavně **zachovává stabilitu** – prvky se
shodným klíčem zůstanou v původním pořadí i po otočení směru.

### 6.4 Stabilita a víceprůchodové řazení

Timsort je **garantovaně stabilní**. To umožňuje řadit postupně podle několika
kritérií od nejméně důležitého k nejdůležitějšímu:

```python
data = sorted(data, key=lambda s: s.jmeno)   # 1. pruchod: sekundarni klic
data = sorted(data, key=lambda s: s.vek)     # 2. pruchod: primarni klic
# Studenti se stejnym vekem zustanou serazeni podle jmena.
```

Elegantnější je jediný průchod s klíčem ve tvaru n-tice
(`key=lambda s: (s.vek, s.jmeno)`), který je asymptoticky stejně rychlý a čitelnější.

### 6.5 Složitost Timsortu

* **Nejlepší případ:** $O(n)$ – vstup, který je již seřazený nebo složený z mála
  dlouhých vzestupných úseků (*runs*).
* **Průměrný i nejhorší případ:** $O(n \log n)$ – na rozdíl od quick sortu
  nemá kvadratický propad.
* **Prostorová složitost:** $O(n)$ v nejhorším případě (pomocné pole pro slévání).
* **Kolik porovnání:** nejvýše přibližně $n \log_2 n$ porovnání; díky
  *galloping mode* je na částečně seřazených datech výrazně pod tímto limitem.

Jak Timsort funguje:
1. Pole se rozdělí na krátké úseky (*runs*) o délce `minrun` (32–64 prvků),
   které se setřídí **insertion sortem** – ten je na malých polích nejrychlejší.
2. Detekuje se přirozený vzestupný (nebo sestupný, který se otočí) běh, takže
   již seřazená data se „nevyrábí znovu“.
3. Běhy se slévají (merge) po dvojicích s důrazem na vyváženou délku a stabilitu.
4. Hotové běhy se ukládají na **zásobník runů**. Timsort na něm udržuje
   invariant `délka[-3] > délka[-2] + délka[-1]` a `délka[-2] > délka[-1]`,
   takže se nikdy neslévá dlouhý běh s drobným a vzniklé mezivýsledky zůstávají
   vyvážené. Python 3.11+ nahradil toto pravidlo algoritmem **Powersort**,
   který volí pořadí slévání podle binární struktury vstupu.

Vlastní výuková implementace – včetně `vypocitej_minrun`,
detekce přirozených runů, insertion sortu i zásobníku runů – je jak v čistém Pythonu
([06-timsort/main.py](./06-timsort/main.py)), tak v C++17 ([06-timsort/main.cpp](./06-timsort/main.cpp)).
Srovnávací benchmarky všech algoritmů včetně `sorted()` / `std::sort` / `std::stable_sort`
najdete v [main.py](./main.py) a [main.cpp](./main.cpp).

Vše je implementováno v C, proto je Timsort i přes stejnou asymptotickou
složitost řádově rychlejší než stejný algoritmus napsaný v čistém Pythonu –
u milionu prvků jde o rozdíl mezi desítkami milisekund a desítkami sekund.

### 6.6 Srovnání všech algoritmů

| Algoritmus | Průměr | Nejhorší | Nejlepší | Prostor | Stabilní | Na místě | V Pythonu |
|---|---|---|---|---|---|---|---|
| Selection sort | $O(n^2)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | ne | ano | `01-selection-sort/` |
| Bubble sort | $O(n^2)$ | $O(n^2)$ | $O(n)$* | $O(1)$ | ano | ano | `02-bubble-sort/` |
| Insertion sort | $O(n^2)$ | $O(n^2)$ | $O(n)$ | $O(1)$ | ano | ano | `03-insertion-sort/` |
| Merge sort | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ | ano | ne | `04-merge-sort/` |
| Quick sort | $O(n \log n)$ | $O(n^2)$ | $O(n \log n)$ | $O(\log n)$ | ne | ano | `05-quick-sort/` |
| **Timsort** (`sorted`) | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ | $O(n)$ | **ano** | jen `list.sort()` | vestavěný + [06-timsort/](./06-timsort/) |

\* Bubble sort dosáhne $O(n)$ pouze s optimalizací „předčasný konec“ (příznak, že
v průchodu nedošlo k prohození).

**Praktická pravidla:**
* Pro jakékoli reálné řazení použij `sorted()` nebo `list.sort()`.
* `key=` používej místo ručních porovnávacích funkcí – je rychlejší a čitelnější.
* Potřebuješ-li stabilní řazení podle více kritérií, stačí řadit vícekrát nebo
  vrátit z klíče n-tici.
* Učebnicové algoritmy (selection, bubble, insertion, merge, quick) slouží
  k pochopení principů a k analýze složitosti, ne k produkčnímu nasazení.

