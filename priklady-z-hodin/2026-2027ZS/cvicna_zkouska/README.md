# Cvičná zkouška z Informatiky 2 — Analýza letových spojů a plánování tras

**Předmět:** Informatika 2 (Python 3.12)
**Časová dotace:** 90 minut (bez ústního zkoušení — předpokládá se samostatná práce)
**Maximální bodový zisk:** 100 bodů (cvičný benchmark bez ústního zkoušení)
**Povolené pomůcky:** kompletní studijní materiály, vlastní poznámky a přístup k internetu (včetně oficiální dokumentace Pythonu).
**Zakázáno:** jakékoli nástroje s LLM / AI a AI shrnutí (např. ChatGPT, Claude, Gemini, Copilot, Perplexity, AI Overview / AI summary ve vyhledávačích, AI doplňky v IDE), komunikace s jinými osobami a sdílení kódu.
**Odevzdání:** jeden spustitelný soubor `reseni.py` (bez závislostí mimo standardní knihovnu); na konci zkoušky **zazipujte celou svou pracovní složku pod svým jménem** ve tvaru `prijmeni_jmeno.zip` (např. `novak_jan.zip`) a tento `.zip` soubor uložte na **Plochu** (*Desktop*), odkud se bude sbírat přes Veyon.

> Toto je **cvičná** zkouška. Vzorové řešení pro společný rozbor v hodině je přiloženo v souboru [`reseni.py`](reseni.py). Řešení si můžeš ověřit proti referenčnímu výstupu v kapitole 4. Přehled celé látky ke zkoušce najdeš v [`co_se_naucit.md`](co_se_naucit.md).

---

## 1. Data

K dispozici jsou dva soubory ve formátu CSV s hlavičkou:

```text
let_id,odkud,kam,cena,doba_min
```

| Sloupec | Význam | Typ |
| :--- | :--- | :--- |
| `let_id` | identifikátor spoje, např. `L001` | neprázdný řetězec |
| `odkud` | kód letiště odletu (3 velká písmena), např. `PRG` | neprázdný řetězec |
| `kam` | kód letiště příletu | neprázdný řetězec |
| `cena` | cena letenky v Kč | **kladné celé číslo** |
| `doba_min` | doba letu v minutách | **kladné celé číslo** |

* `lety_test.csv` — malý soubor pro ladění (8 platných letů + 1 nevalidní řádek).
* `lety_data.csv` — větší soubor (26 platných letů mezi 10 městy + 4 nevalidní řádky).

**Řádek je nevalidní**, pokud: nemá přesně 5 sloupců, `cena` nebo `doba_min` nejsou celá
čísla, `cena <= 0`, `doba_min <= 0`, kód letiště je prázdný nebo `odkud == kam`.
Takové řádky se **přeskakují** (nezastaví načítání), ale **počítají se**.

**Lety jsou orientované**: `PRG,FRA` znamená spoj z Prahy do Frankfurtu. Zpětný spoj
v datech být nemusí. Prázdné řádky se ignorují a do statistik se nepočítají.

**Přestup** = jedno mezipřistání. Přímý let `PRG -> FRA` má 0 přestupů, trasa
`PRG -> FRA -> JFK` má 1 přestup, trasa se třemi lety má 2 přestupy.

V celém zadání se pracuje s **obyčejnými datovými strukturami** — žádné vlastní třídy
pro data ani pro graf. Jeden let je slovník:

```python
{"let_id": "L001", "odkud": "PRG", "kam": "FRA", "cena": 1450, "doba_min": 75}
```

---

## Část 1 — Načítání, výjimky, dekorátor, generátor a graf (50 bodů)

### 1.1 Vlastní výjimka a funkce `parsuj_let` — 10 bodů

* Definujte výjimku `NeplatnyLetError`, potomka `ValueError`.
* Definujte funkci, která z jednoho načteného řádku (slovník textů) sestaví validovaný let:

  ```python
  def parsuj_let(radek: dict[str, str]) -> dict[str, str | int]: ...
  ```

* Vrací slovník s klíči `let_id`, `odkud`, `kam`, `cena`, `doba_min`.
* `let_id`, `odkud` i `kam` normalizujte (`strip()`, velká písmena).
* `cena` a `doba_min` převeďte na `int` a ověřte, že jde o **kladná celá čísla**
  (nula, záporné číslo i nečíselný text jsou chyba).
* Prázdný `let_id`, prázdný kód letiště nebo `odkud == kam` je také `NeplatnyLetError`.
* Při jakékoli neplatnosti vyhoďte `NeplatnyLetError`; funkce nikdy nevrátí nevalidní let.

### 1.2 Dekorátor `mereni_casu` — 10 bodů

Napište dekorátor `mereni_casu(func)`, který:

* změří dobu běhu funkce (`time.perf_counter()`),
* vrátí beze změny návratovou hodnotu dekorované funkce,
* zachová metadata funkce (`functools.wraps` — `__name__`, `__doc__`),
* dobu vypíše na **stderr** ve tvaru `[mereni_casu] nazev_funkce(): 12.345 ms`,
  aby zůstal stdout deterministický,
* změří i volání, které skončí výjimkou (tj. měření proběhne i v `finally`).

### 1.3 Generátor `nacti_lety` — 18 bodů

```python
def nacti_lety(
    cesta: str | Path,
    statistiky: dict[str, int] | None = None,
) -> Iterator[dict[str, str | int]]:
```

* Funkce je **generátor** (`yield`), ne vracející seznam — načítání je líné.
* Statistiky jsou obyčejný slovník se dvěma klíči:

  ```python
  {"nacteno": 0, "preskoceno": 0}
  ```

  Pokud `statistiky` není předán, vytvořte si vlastní slovník; jinak počítejte
  do předaného (aby je volající viděl i po skončení iterace).
* Hlavičku ověřte (musí odpovídat výše uvedeným názvům sloupců), jinak vyhoďte `ValueError`.
* Nevalidní řádek (včetně špatného počtu sloupců): zvyšte `statistiky["preskoceno"]`,
  vypište důvod na stderr a pokračujte na další řádek. Platný řádek: zvyšte
  `statistiky["nacteno"]` a teprve potom `yield`.
* Neexistující soubor: vyhoďte `FileNotFoundError` s vlastní zprávou obsahující cestu.
  **Pozor na semantiku generátoru** — kdy přesně se tato výjimka vyhodí?

### 1.4 Funkce `nacti_sit` — sestavení grafu — 12 bodů

```python
def nacti_sit(
    cesta: str | Path,
) -> tuple[dict[str, list[dict[str, str | int]]], set[str], dict[str, int]]:
```

* Vrátí trojici `(graf, letiste, statistiky)`:
  * `graf` — slovník sousednosti `dict[str, list[let]]` (odlety z města),
  * `letiste` — množina **všech** letišť včetně cílových,
  * `statistiky` — tentýž slovník `{"nacteno": ..., "preskoceno": ...}`, který plní generátor.
* Cílová letiště musí být v `letiste` i tehdy, když z nich žádný let neodlétá
  (v grafu pak mají prázdný seznam odletů).
* Odlety v grafu seřaďte deterministicky podle `(let["kam"], let["cena"])` —
  díky tomu je výstup algoritmů reprodukovatelný.
* Načítání řešte přes `nacti_lety` z 1.3, ne vlastním cyklem nad CSV.

---

## Část 2 — Grafové algoritmy: BFS a Dijkstra (50 bodů)

### 2.1 BFS — nejméně přestupů — 20 bodů

```python
def nejmene_prestupu(
    graf: dict[str, list[dict[str, str | int]]],
    start: str,
    cil: str,
) -> list[dict[str, str | int]] | None:
```

* Prohledávání do šířky s frontou `collections.deque` (ne rekurze, ne seznam s `pop(0)`).
* Vrací **seznam letů** (`list[dict]`) tvořících optimální trasu, nebo `None`,
  pokud cíl není dosažitelný (nebo `start`/`cil` v grafu vůbec nejsou).
* Všechny hrany mají jednotkovou váhu — rozhoduje **počet letů**, ne cena ani doba.
* Vrchol označte za navštívený v okamžiku vložení do fronty, ne až při vyjmutí.

### 2.2 Dijkstra — nejlevnější trasa — 25 bodů

```python
def nejlevnejsi_trasa(
    graf: dict[str, list[dict[str, str | int]]],
    start: str,
    cil: str,
) -> tuple[int, list[dict[str, str | int]]] | None:
```

* Dijkstrův algoritmus s prioritní frontou `heapq` (váha hrany = `let["cena"]`).
* Vrací dvojici `(celkova_cena, trasa)` nebo `None`, pokud cíl není dosažitelný.
* Cestu **rekonstruujte** (rodičovský slovník nebo cesta nesená v hromadě) — nestačí
  vrátit jen cenu.
* Ošetřete „líné mazání“: z hromady může přijít zastaralý záznam, který je dražší než
  aktuálně známé optimum.
* Do hromady vkládejte **tie-breaker** (např. čítač `seq`), aby při shodě cen Python
  neporovnával dva slovníky:

  ```python
  heapq.heappush(hromada, (cena, seq, mesto, trasa))
  ```

  Bez druhého prvku skončí shoda cen výjimkou `TypeError`.
* Ceny jsou kladné, takže Dijkstra je korektní; záporné ceny by algoritmus rozbily.

### 2.3 Výstup a integrace — 5 bodů

`main` (resp. `if __name__ == "__main__":`) načte oba soubory a vypíše report
**přesně** v tomto formátu (řádky, mezery i diakritika jsou závazné):

```text
=== NAČTENÍ DAT ===
Soubor: <název souboru>
Načteno letů: <int>
Přeskočeno řádků: <int>
Letišť v síti: <int>
Letiště: <seznam seřazený abecedně, oddělený ", ">

=== BFS: NEJMÉNĚ PŘESTUPŮ (<start> -> <cil>) ===
Trasa: <MESTO -> MESTO -> ...>
Přestupy: <int>
Cena: <int> Kč
Doba: <int> min

=== DIJKSTRA: NEJLEVNĚJŠÍ TRASA (<start> -> <cil>) ===
Trasa: <MESTO -> MESTO -> ...>
Přestupy: <int>
Cena: <int> Kč
Doba: <int> min
```

Pro nedosažitelnou dvojici se místo hodnot vypisuje:

```text
Trasa: žádná
Přestupy: -
Cena: -
Doba: -
```

Konkrétně se testuje `lety_test.csv` s dvojicí `PRG -> JFK` a `lety_data.csv`
s dvojicí `PRG -> SIN` a navíc nedosažitelná dvojice `SIN -> PRG`.
Reporty jsou oddělené jedním prázdným řádkem. Časy z dekorátoru jdou na stderr,
takže do porovnání stdout nezasahují.

---

## 3. Samostatná práce (bez ústního zkoušení)

Tento cvičný benchmark se píše **bez ústního zkoušení** — předpokládá se plně
samostatná práce v rámci 90 minut. Maximum je 100 bodů a žádné body se za ústní
obhajobu nepřidělují.

---

## 4. Referenční výstup

### 4.1 `lety_test.csv`

```text
=== NAČTENÍ DAT ===
Soubor: lety_test.csv
Načteno letů: 8
Přeskočeno řádků: 1
Letišť v síti: 5
Letiště: AMS, FRA, JFK, LHR, PRG

=== BFS: NEJMÉNĚ PŘESTUPŮ (PRG -> JFK) ===
Trasa: PRG -> FRA -> JFK
Přestupy: 1
Cena: 13250 Kč
Doba: 580 min

=== DIJKSTRA: NEJLEVNĚJŠÍ TRASA (PRG -> JFK) ===
Trasa: PRG -> AMS -> LHR -> JFK
Přestupy: 2
Cena: 6570 Kč
Doba: 645 min
```

Všimněte si rozdílu: **BFS** najde trasu s jediným přestupem za 13 250 Kč,
**Dijkstra** najde o přestup delší trasu, ale o 6 680 Kč levnější.

### 4.2 `lety_data.csv`

```text
=== NAČTENÍ DAT ===
Soubor: lety_data.csv
Načteno letů: 26
Přeskočeno řádků: 4
Letišť v síti: 10
Letiště: AMS, BKK, CDG, DXB, FRA, IST, LHR, MAD, PRG, SIN

=== BFS: NEJMÉNĚ PŘESTUPŮ (PRG -> SIN) ===
Trasa: PRG -> FRA -> SIN
Přestupy: 1
Cena: 13850 Kč
Doba: 820 min

=== DIJKSTRA: NEJLEVNĚJŠÍ TRASA (PRG -> SIN) ===
Trasa: PRG -> AMS -> LHR -> SIN
Přestupy: 2
Cena: 11870 Kč
Doba: 955 min

=== BFS: NEJMÉNĚ PŘESTUPŮ (SIN -> PRG) ===
Trasa: žádná
Přestupy: -
Cena: -
Doba: -
```

Čísla výše jsou zároveň hodnoty, které musí projít vaše `assert` testy.

---

## 5. Bodové schéma (souhrn)

| Blok | Body |
| :--- | ---: |
| 1.1 `NeplatnyLetError` + `parsuj_let` s validací | 10 |
| 1.2 dekorátor `mereni_casu` | 10 |
| 1.3 generátor `nacti_lety` + statistiky ve slovníku | 18 |
| 1.4 `nacti_sit` — graf, množina letišť, statistiky | 12 |
| 2.1 BFS nejméně přestupů | 20 |
| 2.2 Dijkstra nejlevnější trasa | 25 |
| 2.3 přesný výstup reportu | 5 |
| **Celkem** | **100** |

---

## 6. Kontrolní seznam před odevzdáním

- [ ] `python reseni.py` proběhne bez výjimky a bez `Traceback`.
- [ ] Stdout odpovídá **znak po znaku** oběma referenčním výstupům (diff).
- [ ] Nevalidní řádky se opravdu přeskakují a počítají (8/1 a 26/4).
- [ ] `parsuj_let` s neplatnou cenou (`"0"`, `"-250"`, `"abc"`) vyhodí `NeplatnyLetError`.
- [ ] `nejmene_prestupu` i `nejlevnejsi_trasa` vrací `None` pro `SIN -> PRG`.
- [ ] Kód je typovaný, bez `print` uvnitř algoritmů, bez globálních proměnných.
- [ ] Nepoužíváte `networkx`, `pandas` ani jiné knihovny mimo standardní.
- [ ] Nepoužíváte vlastní třídy pro data ani pro graf (jen výjimku `NeplatnyLetError`).
- [ ] Celá složka se soubory (`reseni.py` i data) je zazipovaná pod vaším jménem (`prijmeni_jmeno.zip`) a uložená na **Ploše** (odevzdání přes Veyon).
