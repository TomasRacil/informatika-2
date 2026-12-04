import functools
import sys
import time
from pathlib import Path


class NeplatnyLetError(ValueError):
    pass


def parsuj_let(casti: list[str]) -> dict:
    if len(casti) != 5:
        raise NeplatnyLetError("špatný počet sloupců")

    let_id = casti[0].strip().upper()
    odkud = casti[1].strip().upper()
    kam = casti[2].strip().upper()

    if not let_id or not odkud or not kam or odkud == kam:
        raise NeplatnyLetError(f"Neplatné kódy letu: {casti}")

    try:
        cena = int(casti[3].strip())
        doba_min = int(casti[4].strip())
    except ValueError:
        raise NeplatnyLetError(f"Cena nebo doba není celé číslo: {casti}")

    if cena <= 0 or doba_min <= 0:
        raise NeplatnyLetError(f"Cena i doba musí být kladné: {casti}")

    return {
        "let_id": let_id,
        "odkud": odkud,
        "kam": kam,
        "cena": cena,
        "doba_min": doba_min,
    }


def mereni_casu(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            ms = (time.perf_counter() - start) * 1000
            print(f"[mereni_casu] {func.__name__}(): {ms:.3f} ms", file=sys.stderr)
    return wrapper


def nacti_lety(cesta: str | Path, statistiky: dict[str, int] | None = None):
    if statistiky is None:
        statistiky = {"nacteno": 0, "preskoceno": 0}

    with open(cesta, "r", encoding="utf-8") as f:
        hlavicka = f.readline().strip().split(",")
        if hlavicka != ["let_id", "odkud", "kam", "cena", "doba_min"]:
            raise ValueError(f"Neplatná hlavička CSV: {hlavicka}")

        for cislo, radek in enumerate(f, start=2):
            radek = radek.strip()
            if not radek:
                continue
            try:
                let = parsuj_let(radek.split(","))
            except NeplatnyLetError as chyba:
                statistiky["preskoceno"] += 1
                print(f"[preskoceno] {Path(cesta).name}:{cislo}: {chyba}", file=sys.stderr)
                continue

            statistiky["nacteno"] += 1
            yield let


@mereni_casu
def nacti_sit(cesta: str | Path):
    graf: dict[str, list[dict]] = {}
    letiste: set[str] = set()
    statistiky = {"nacteno": 0, "preskoceno": 0}

    for let in nacti_lety(cesta, statistiky):
        odkud, kam = let["odkud"], let["kam"]
        graf.setdefault(odkud, []).append(let)
        graf.setdefault(kam, [])
        letiste.update((odkud, kam))

    for odlety in graf.values():
        odlety.sort(key=lambda let: (let["kam"], let["cena"]))

    return graf, letiste, statistiky


def nejmene_prestupu(graf: dict[str, list[dict]], start: str, cil: str) -> list[dict] | None:
    start, cil = start.strip().upper(), cil.strip().upper()
    if start not in graf or cil not in graf:
        return None

    fronta = [(start, [])]
    navstiveno = {start}

    while fronta:
        mesto, trasa = fronta.pop(0)
        if mesto == cil:
            return trasa
        for let in graf[mesto]:
            if let["kam"] not in navstiveno:
                navstiveno.add(let["kam"])
                fronta.append((let["kam"], trasa + [let]))

    return None


def nejlevnejsi_trasa(graf: dict[str, list[dict]], start: str, cil: str) -> tuple[int, list[dict]] | None:
    start, cil = start.strip().upper(), cil.strip().upper()
    if start not in graf or cil not in graf:
        return None

    fronta = [(0, start, [])]
    nejlepsi = {start: 0}

    while fronta:
        fronta.sort(key=lambda x: x[0])
        cena, mesto, trasa = fronta.pop(0)
        if cena > nejlepsi.get(mesto, float("inf")):
            continue
        if mesto == cil:
            return cena, trasa
        for let in graf[mesto]:
            nova_cena = cena + let["cena"]
            if nova_cena < nejlepsi.get(let["kam"], float("inf")):
                nejlepsi[let["kam"]] = nova_cena
                fronta.append((nova_cena, let["kam"], trasa + [let]))

    return None


def vypis_trasu(trasa: list[dict] | None) -> None:
    if trasa is None:
        print("Trasa: žádná\nPřestupy: -\nCena: -\nDoba: -")
        return

    mesta = [trasa[0]["odkud"]] + [let["kam"] for let in trasa]
    print(f"Trasa: {' -> '.join(mesta)}")
    print(f"Přestupy: {len(trasa) - 1}")
    print(f"Cena: {sum(let['cena'] for let in trasa)} Kč")
    print(f"Doba: {sum(let['doba_min'] for let in trasa)} min")


def main() -> None:
    slozka = Path(__file__).parent

    for nazev, start, cil, navic in [
        ("lety_test.csv", "PRG", "JFK", None),
        ("lety_data.csv", "PRG", "SIN", ("SIN", "PRG")),
    ]:
        graf, letiste, stat = nacti_sit(slozka / nazev)
        print("=== NAČTENÍ DAT ===")
        print(f"Soubor: {nazev}")
        print(f"Načteno letů: {stat['nacteno']}")
        print(f"Přeskočeno řádků: {stat['preskoceno']}")
        print(f"Letišť v síti: {len(letiste)}")
        print(f"Letiště: {', '.join(sorted(letiste))}\n")

        print(f"=== BFS: NEJMÉNĚ PŘESTUPŮ ({start} -> {cil}) ===")
        vypis_trasu(nejmene_prestupu(graf, start, cil))
        print(f"\n=== DIJKSTRA: NEJLEVNĚJŠÍ TRASA ({start} -> {cil}) ===")
        vysledek = nejlevnejsi_trasa(graf, start, cil)
        vypis_trasu(vysledek[1] if vysledek else None)

        if navic:
            print(f"\n=== BFS: NEJMÉNĚ PŘESTUPŮ ({navic[0]} -> {navic[1]}) ===")
            vypis_trasu(nejmene_prestupu(graf, navic[0], navic[1]))
        print()


if __name__ == "__main__":
    main()
