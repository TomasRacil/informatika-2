# Co se naučit ke zkoušce z Informatiky 2

Tento přehled shrnuje **kompletní rozsah látky**, která se může objevit na zkoušce. Všechny termíny zkoušek pokrývají stejný základ učiva (lišit se budou jen konkrétním tématem a algoritmickým problémem).

---

## 1. Python 3.12 (pouze standardní knihovna, učivo po kapitolu 14)

Na zkoušce nepoužíváte žádné externí knihovny (`numpy`, `pandas`, `networkx`). Vystačíte si s čistým Pythonem a základními moduly standardní knihovny:

* **Práce se soubory a textem:** `with open(..., encoding="utf-8")`, `pathlib.Path`, rozdělení řádků pomocí `.strip().split(...)`, základní práce s `json` (`json.load`) nebo `csv`, rozlišení `stdout` a `stderr` (`sys.stderr`).
* **Datové struktury a typování (`01-typing`):** `list`, `dict`, `tuple`, `set`, `frozenset`, základní typové anotace funkcí (vlastní složité třídy psát nemusíte).
* **Dekorátory (`08-dekoratory`):** napsat jednoduchý dekorátor s `@functools.wraps`, změřit čas (`time.perf_counter()`), spočítat počet volání funkce, případně použít `try / finally`.
* **Výjimky (`09-vyjimky`):** vytvořit vlastní výjimku dědící z `ValueError` (`class MojeChybaError(ValueError): pass`), validovat vstupní data a správně rozlišit, kdy chybu vyhodit a kdy nevalidní řádek přeskočit a započítat.
* **Regulární výrazy (`11-regularni-vyrazy`):** `re.compile`, `re.fullmatch` vs. `re.match`, kotvy `^` a `$`, pojmenované skupiny `(?P<nazev>...)`.
* **Generátory a iterátory (`14-generatory-a-iteratory` — strop učiva):** líné načítání / filtrování pomocí `yield`, případně `yield from`, spotřebování generátoru (`for`, `next()`).

> **Co na zkoušce nebude:** látka od kapitoly 15 výše (`15-vlozeny-kod`, `16-vlakna`, `17-multiprocessing`, `18-sdilena-pamet`, `19-klasicke-sockety`, `20-uvod-asyncio`, `21-sitova-komunikace-asyncio`), externí balíčky ani složité OOP konstrukce.

---

## 2. Algoritmizace a datové struktury (`06-algoritmizace`)

Zkouška testuje především schopnost **navrhnout správný algoritmus** a **vysvětlit ho u ústní kontroly**:

* **Řazení a binární vyhledávání (`01-zakladni-algoritmy`):**
  * Stabilní řazení `sorted(..., key=...)` včetně víceklíčového řazení (kombinace vzestupně/sestupně).
  * Binární vyhledávání v seřazeném poli (`bisect.bisect_left`, `bisect.bisect_right`), včetně práce s duplicitami a intervaly.
* **Rekurze a backtracking:**
  * Prohledávání stavového prostoru / mřížky s návratem a správným odznačováním navštívených stavů.
* **Základní datové struktury (`03-datove-struktury`):**
  * **Zásobník (LIFO)** (např. kontrola vnořených bloků a uzávorkování).
  * **Fronta (FIFO)** (`list` nebo `collections.deque`) a **prioritní fronta / halda** (`heapq` nebo průběžné řazení, ošetření shody priorit).
* **Grafové algoritmy (`02-grafove-algoritmy`):**
  * Reprezentace grafu slovníkem sousednosti (`dict[str, list[...]]`).
  * **BFS** (nejkratší cesta podle počtu hran/přestupů, hledání komponent souvislosti).
  * **DFS** (prohledávání do hloubky, detekce cyklu v orientovaném grafu, nejdelší cesta v DAGu).
  * **Dijkstrův algoritmus** (nejlevnější/nejkratší cesta v kladně ohodnoceném grafu, rekonstrukce cesty, práce s přestupní penalizací nebo stavem).
* **Intervaly a časové události:**
  * Slučování překrývajících se intervalů, hledání volných oken, sweep-line (řazení událostí `+1` / `-1` pro maximum souběžných akcí).
* **Cachování (`05-cachovani`):**
  * Memoizace pomocí `@functools.cache` a `@functools.lru_cache(maxsize=...)`, `cache_info()`, proč argumenty musí být hashovatelné (`tuple` místo `list`).
* **Dynamické programování vs. hladový přístup (`06-dynamicke-programovani`):**
  * Kdy **greedy** (hladový výběr) nestačí a je nutné **dynamické programování (DP)** s rekonstrukcí výběru (např. 0/1 batoh, rozměňování hodnot/mincí, vážené plánování intervalů, nejdelší rostoucí podposloupnost LIS, počítání cest).
* **Analýza složitosti (`04-analyza-slozitosti`):**
  * Umět odhadnout a zdůvodnit časovou i paměťovou složitost svého řešení v Big O notaci.

---

## 3. Organizace zkoušky, pomůcky a odevzdání

* **Čas a forma:** **90 minut** praktická část + **navazující ústní kontrola** nad vlastním kódem.
* **Startovací šablona:** Ke zkoušce dostanete `sablona.py` (připravené importy, hlavičky funkcí a `main()`) a **jeden datový soubor**.
* **Jednotné hodnocení (max. 100 bodů):** Body se udělují až po ústní kontrole, která ověřuje, že jste pracovali samostatně a kódu rozumíte.
* **Povolené pomůcky:** studijní materiály předmětu (`informatika-2`), vlastní textové poznámky a oficiální dokumentace Pythonu (`docs.python.org`).
* **Zakázáno:** jakékoli nástroje s LLM / AI a AI shrnutí (ChatGPT, Claude, Gemini, Copilot, Perplexity, AI Overview / AI summary, AI doplňky v IDE), předpřipravené kódové šablony z cizích GitHub repozitářů, komunikace a sdílení kódu.
* **Odevzdání (Veyon):** na konci zkoušky zazipujte celou svou pracovní složku pod svým jménem (`prijmeni_jmeno.zip`) a uložte ji na **Plochu** (*Desktop*).
