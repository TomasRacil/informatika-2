// 02-grafove-algoritmy/bludiste_grid.cpp
//
// Hledání nejkratší cesty na 2D mřížce (C++17 protějšek bludiste_grid.py).
//
// Program ukazuje dva typické případy pathfindingu:
//
//   Část 1 – neohodnocené bludiště: každý krok stojí stejně, proto na
//            nejkratší cestu stačí BFS (prohledávání do šířky) s frontou
//            std::queue. Cesta se rekonstruuje ze záznamu předchůdců
//            a vykreslí znakem 'o'.
//   Část 2 – ohodnocená mapa terénu 10x10: každá buňka má cenu průchodu,
//            proto použijeme Dijkstrův algoritmus a A* s Manhattanskou
//            heuristikou (std::priority_queue) a porovnáme cenu cesty
//            i počet navštívených buněk.
//
// Na rozdíl od Pythonu nejsou souřadnice klíčem slovníku, ale zplošťují se
// do jediného indexu (radek * sloupce + sloupec). Ustoupíme tím od hashování
// a dostaneme pole, která se indexují v O(1) a lépe se drží v cache.
//
// Překlad:
//   g++ -std=c++17 -Wall -Wextra -O2 bludiste_grid.cpp -o bludiste_grid
//
// Výstup je záměrně čistě ASCII, aby se správně zobrazil v každé konzoli.

#include <algorithm>
#include <array>
#include <cassert>
#include <cstddef>
#include <cstdlib>
#include <functional>
#include <iomanip>
#include <iostream>
#include <limits>
#include <optional>
#include <queue>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {

// ---------------------------------------------------------------------------
// Typy a společné pomocné funkce pro práci s mřížkou
// ---------------------------------------------------------------------------

// Souřadnice buňky: první složka = řádek, druhá = sloupec.
using Souradnice = std::pair<int, int>;

// Bludiště: každý řádek je jeden string, takže se indexuje [radek][sloupec].
using Bludiste = std::vector<std::string>;

// Mapa terénu: cena průchodu jednotlivými buňkami.
using Teren = std::vector<std::vector<int>>;

// Čtyři směry pohybu zapsané jako posuny (dr, dc): nahoru, dolů, vlevo,
// vpravo. Pořadí směrů rozhoduje, kterou z více stejně dlouhých cest BFS
// najde první.
constexpr std::array<Souradnice, 4> SMERY{{
    {-1, 0},
    {1, 0},
    {0, -1},
    {0, 1},
}};

// Zploští souřadnice do jednoho indexu – šetří paměť i hashování.
int index(int radek, int sloupec, int sloupce) {
    return radek * sloupce + sloupec;
}

// Vrátí sousedy v 4 směrech, kteří leží uvnitř mřížky.
std::vector<Souradnice> sousedi(Souradnice pozice, int radky, int sloupce) {
    std::vector<Souradnice> vysledek;
    vysledek.reserve(4);
    for (const auto& [dr, dc] : SMERY) {
        const int radek = pozice.first + dr;
        const int sloupec = pozice.second + dc;
        if (radek >= 0 && radek < radky && sloupec >= 0 && sloupec < sloupce) {
            vysledek.emplace_back(radek, sloupec);
        }
    }
    return vysledek;
}

// Poskládá cestu ze startu do cíle zpětným procházením předchůdců.
std::vector<Souradnice> rekonstruujCestu(const std::vector<int>& predchudce,
                                         int startIndex, int cilIndex, int sloupce) {
    std::vector<Souradnice> cesta;
    for (int i = cilIndex; i != startIndex; i = predchudce[i]) {
        cesta.emplace_back(i / sloupce, i % sloupce);
    }
    cesta.emplace_back(startIndex / sloupce, startIndex % sloupce);
    std::reverse(cesta.begin(), cesta.end());
    return cesta;
}

// Manhattanská vzdálenost – odhad ceny cesty mezi dvěma buňkami.
//
// Pro pohyb po 4 směrech je to nejmenší možný počet kroků, který mezi
// buňkami existuje, takže heuristika nikdy nepřestřelí (je přípustná),
// pokud každý krok stojí alespoň 1.
int manhattanska(Souradnice a, Souradnice b) {
    return std::abs(a.first - b.first) + std::abs(a.second - b.second);
}

// Najde souřadnice prvního výskytu znaku (např. 'S' nebo 'C').
Souradnice najdi(const Bludiste& bludiste, char znak) {
    for (std::size_t radek = 0; radek < bludiste.size(); ++radek) {
        const std::size_t sloupec = bludiste[radek].find(znak);
        if (sloupec != std::string::npos) {
            return {static_cast<int>(radek), static_cast<int>(sloupec)};
        }
    }
    throw std::runtime_error(std::string("V bludisti chybi znak ") + znak + ".");
}

// Vykreslí bludiště jako text a nalezenou cestu označí znakem 'o'.
// První a poslední buňku necháváme jako 'S' a 'C'.
std::string vykresliBludiste(const Bludiste& bludiste, const std::vector<Souradnice>& cesta) {
    Bludiste mrizka = bludiste;  // kopie řádků, abychom nepřepisovali originál
    if (cesta.size() > 2) {
        for (std::size_t i = 1; i + 1 < cesta.size(); ++i) {
            const Souradnice& bunka = cesta[i];
            mrizka[bunka.first][bunka.second] = 'o';
        }
    }

    std::string vysledek;
    for (const std::string& radek : mrizka) {
        vysledek += radek;
        vysledek += '\n';
    }
    return vysledek;
}

// ---------------------------------------------------------------------------
// Část 1: Neohodnocené bludiště – BFS
// ---------------------------------------------------------------------------

const Bludiste BLUDISTE{
    "###########",
    "#S..#.....#",
    "#.#.#.###.#",
    "#.#...#...#",
    "#.#####.#.#",
    "#.......#.#",
    "#.#####.#.#",
    "#.....#.#C#",
    "###########",
};

// Najde nejkratší cestu bludištěm pomocí BFS.
//
// Vrací posloupnost buněk od startu po cíl, nebo std::nullopt, pokud cesta
// neexistuje. Stěny jsou znak '#' (ty se do fronty vůbec nedostanou),
// průchod je '.'. BFS navštíví každou buňku nejvýš jednou, proto je
// složitost O(počet buněk).
std::optional<std::vector<Souradnice>> bfs(const Bludiste& bludiste, Souradnice start,
                                           Souradnice cil) {
    const int radky = static_cast<int>(bludiste.size());
    const int sloupce = static_cast<int>(bludiste[0].size());
    const int pocet = radky * sloupce;

    // -1 znamená "ještě jsme tu nebyli"; vzdálenost v krocích od startu.
    std::vector<int> vzdalenost(static_cast<std::size_t>(pocet), -1);
    std::vector<int> predchudce(static_cast<std::size_t>(pocet), -1);

    const int startIndex = index(start.first, start.second, sloupce);
    const int cilIndex = index(cil.first, cil.second, sloupce);

    std::queue<int> fronta;
    vzdalenost[static_cast<std::size_t>(startIndex)] = 0;
    fronta.push(startIndex);

    while (!fronta.empty()) {
        const int aktualni = fronta.front();
        fronta.pop();

        if (aktualni == cilIndex) {
            return rekonstruujCestu(predchudce, startIndex, cilIndex, sloupce);
        }

        const int radek = aktualni / sloupce;
        const int sloupec = aktualni % sloupce;

        for (const Souradnice& soused : sousedi({radek, sloupec}, radky, sloupce)) {
            if (bludiste[static_cast<std::size_t>(soused.first)]
                        [static_cast<std::size_t>(soused.second)] == '#') {
                continue;  // stěna
            }

            const int sousedIndex = index(soused.first, soused.second, sloupce);
            if (vzdalenost[static_cast<std::size_t>(sousedIndex)] != -1) {
                continue;  // už jsme tu byli – BFS navštěvuje každou buňku jednou
            }

            vzdalenost[static_cast<std::size_t>(sousedIndex)] =
                vzdalenost[static_cast<std::size_t>(aktualni)] + 1;
            predchudce[static_cast<std::size_t>(sousedIndex)] = aktualni;
            fronta.push(sousedIndex);
        }
    }

    return std::nullopt;
}

// ---------------------------------------------------------------------------
// Část 2: Ohodnocená mapa terénu – Dijkstra a A*
// ---------------------------------------------------------------------------

// Cena průchodu buňkou (1 = levný terén, 9 = drahý terén). Buňky nejsou
// neprostupné, jen drahé – algoritmus se jim proto snaží vyhnout.
const Teren TEREN{
    {1, 1, 1, 1, 1, 9, 1, 1, 1, 1},
    {1, 9, 9, 9, 1, 9, 1, 9, 9, 1},
    {1, 9, 1, 1, 1, 1, 1, 1, 9, 1},
    {1, 9, 1, 9, 9, 9, 9, 1, 9, 1},
    {1, 1, 1, 9, 1, 1, 1, 1, 9, 1},
    {9, 9, 1, 9, 1, 9, 9, 9, 9, 1},
    {1, 1, 1, 9, 1, 1, 1, 1, 1, 1},
    {1, 9, 9, 9, 9, 9, 9, 9, 9, 1},
    {1, 1, 1, 1, 1, 1, 1, 1, 1, 1},
    {1, 1, 1, 1, 1, 1, 1, 1, 1, 1},
};

// Výsledek hledání cesty v ohodnoceném terénu.
struct Vysledek {
    int cena;                          // součet cen vstupních buněk (start se neplatí)
    std::vector<Souradnice> cesta;     // buňky od startu po cíl
    int navstiveno;                    // počet buněk vyjmutých z prioritní fronty
};

// Dijkstrův algoritmus na mřížce s cenami průchodu buněk.
//
// Prioritní fronta obsahuje dvojice (cena, index) a std::greater je řadí
// vzestupně, takže na vrcholu je vždy buňka s nejmenší dosud známou cenou.
// Buňku smíme uzavřít (dále ji nezpracovávat) až ve chvíli, kdy ji z haldy
// vyjmeme – tehdy je její cena definitivní.
std::optional<Vysledek> dijkstra(const Teren& teren, Souradnice start, Souradnice cil) {
    const int radky = static_cast<int>(teren.size());
    const int sloupce = static_cast<int>(teren[0].size());
    const int pocet = radky * sloupce;
    const int nekonecno = std::numeric_limits<int>::max();

    std::vector<int> cena(static_cast<std::size_t>(pocet), nekonecno);
    std::vector<int> predchudce(static_cast<std::size_t>(pocet), -1);
    std::vector<bool> uzavrene(static_cast<std::size_t>(pocet), false);

    using Polozka = std::pair<int, int>;  // (cena, index buňky)
    std::priority_queue<Polozka, std::vector<Polozka>, std::greater<Polozka>> fronta;

    const int startIndex = index(start.first, start.second, sloupce);
    const int cilIndex = index(cil.first, cil.second, sloupce);

    cena[static_cast<std::size_t>(startIndex)] = 0;
    fronta.push({0, startIndex});
    int navstiveno = 0;

    while (!fronta.empty()) {
        const auto [aktualniCena, aktualni] = fronta.top();
        fronta.pop();

        if (uzavrene[static_cast<std::size_t>(aktualni)]) {
            continue;  // starší, dražší záznam pro tuto buňku
        }
        uzavrene[static_cast<std::size_t>(aktualni)] = true;
        ++navstiveno;

        if (aktualni == cilIndex) {
            return Vysledek{aktualniCena,
                            rekonstruujCestu(predchudce, startIndex, cilIndex, sloupce),
                            navstiveno};
        }

        const int radek = aktualni / sloupce;
        const int sloupec = aktualni % sloupce;

        for (const Souradnice& soused : sousedi({radek, sloupec}, radky, sloupce)) {
            const int sousedIndex = index(soused.first, soused.second, sloupce);
            const int novaCena = aktualniCena +
                                 teren[static_cast<std::size_t>(soused.first)]
                                      [static_cast<std::size_t>(soused.second)];
            if (novaCena < cena[static_cast<std::size_t>(sousedIndex)]) {
                cena[static_cast<std::size_t>(sousedIndex)] = novaCena;
                predchudce[static_cast<std::size_t>(sousedIndex)] = aktualni;
                fronta.push({novaCena, sousedIndex});
            }
        }
    }

    return std::nullopt;
}

// Stav v A*: f = g + h je odhad celkové ceny přes tento vrchol.
struct Stav {
    int f;      // f = g + h, podle něj halda řadí
    int g;      // dosavadní přesná cena ze startu
    int bunka;  // zploštěný index buňky
};

// Komparátor pro std::priority_queue (ta je max-heap, proto "větší" = horší).
// Při shodě f rozhodne menší g, při úplné shodě index – pořadí je tak
// deterministické a odpovídá lexikografickému řazení (f, g, souřadnice).
struct VetsiF {
    bool operator()(const Stav& a, const Stav& b) const {
        if (a.f != b.f) {
            return a.f > b.f;
        }
        if (a.g != b.g) {
            return a.g > b.g;
        }
        return a.bunka > b.bunka;
    }
};

// A* na mřížce: Dijkstra řízený Manhattanskou heuristikou.
//
// Heuristika nikdy nepřestřelí skutečnou cenu do cíle, protože každý krok
// stojí aspoň 1 – A* proto najde stejně drahou cestu jako Dijkstra, ale
// obvykle prozkoumá méně buněk.
std::optional<Vysledek> aStar(const Teren& teren, Souradnice start, Souradnice cil) {
    const int radky = static_cast<int>(teren.size());
    const int sloupce = static_cast<int>(teren[0].size());
    const int pocet = radky * sloupce;
    const int nekonecno = std::numeric_limits<int>::max();

    std::vector<int> gSkore(static_cast<std::size_t>(pocet), nekonecno);
    std::vector<int> predchudce(static_cast<std::size_t>(pocet), -1);
    std::vector<bool> uzavrene(static_cast<std::size_t>(pocet), false);

    std::priority_queue<Stav, std::vector<Stav>, VetsiF> fronta;

    const int startIndex = index(start.first, start.second, sloupce);
    const int cilIndex = index(cil.first, cil.second, sloupce);

    gSkore[static_cast<std::size_t>(startIndex)] = 0;
    fronta.push({manhattanska(start, cil), 0, startIndex});
    int navstiveno = 0;

    while (!fronta.empty()) {
        const Stav stav = fronta.top();
        fronta.pop();

        if (uzavrene[static_cast<std::size_t>(stav.bunka)]) {
            continue;  // starší záznam pro tuto buňku
        }
        uzavrene[static_cast<std::size_t>(stav.bunka)] = true;
        ++navstiveno;

        if (stav.bunka == cilIndex) {
            return Vysledek{stav.g,
                            rekonstruujCestu(predchudce, startIndex, cilIndex, sloupce),
                            navstiveno};
        }

        const int radek = stav.bunka / sloupce;
        const int sloupec = stav.bunka % sloupce;

        for (const Souradnice& soused : sousedi({radek, sloupec}, radky, sloupce)) {
            const int sousedIndex = index(soused.first, soused.second, sloupce);
            const int noveG = stav.g +
                              teren[static_cast<std::size_t>(soused.first)]
                                   [static_cast<std::size_t>(soused.second)];
            if (noveG < gSkore[static_cast<std::size_t>(sousedIndex)]) {
                gSkore[static_cast<std::size_t>(sousedIndex)] = noveG;
                predchudce[static_cast<std::size_t>(sousedIndex)] = stav.bunka;
                fronta.push({noveG + manhattanska(soused, cil), noveG, sousedIndex});
            }
        }
    }

    return std::nullopt;
}

// Vykreslí ceny terénu; buňky na nalezené cestě označí znakem '*'.
std::string vykresliTeren(const Teren& teren, const std::vector<Souradnice>& cesta) {
    const int radky = static_cast<int>(teren.size());
    const int sloupce = static_cast<int>(teren[0].size());

    std::vector<bool> naCeste(static_cast<std::size_t>(radky * sloupce), false);
    for (const Souradnice& bunka : cesta) {
        naCeste[static_cast<std::size_t>(index(bunka.first, bunka.second, sloupce))] = true;
    }

    std::ostringstream out;
    for (int radek = 0; radek < radky; ++radek) {
        for (int sloupec = 0; sloupec < sloupce; ++sloupec) {
            if (sloupec > 0) {
                out << ' ';
            }
            if (naCeste[static_cast<std::size_t>(index(radek, sloupec, sloupce))]) {
                out << " *";
            } else {
                out << std::setw(2) << teren[static_cast<std::size_t>(radek)]
                                              [static_cast<std::size_t>(sloupec)];
            }
        }
        out << '\n';
    }
    return out.str();
}

// ---------------------------------------------------------------------------
// Ukázkový běh
// ---------------------------------------------------------------------------

void cast1() {
    std::cout << std::string(55, '=') << "\n";
    std::cout << "CAST 1: Neohodnocene bludiste - BFS\n";
    std::cout << std::string(55, '=') << "\n";

    const Souradnice start = najdi(BLUDISTE, 'S');
    const Souradnice cil = najdi(BLUDISTE, 'C');
    const auto cesta = bfs(BLUDISTE, start, cil);

    if (!cesta.has_value()) {
        std::cout << "Cesta z S do C neexistuje.\n";
        return;
    }

    // Kontrola správnosti: cesta začíná v S, končí v C a každý krok vede
    // na sousední buňku (Manhattanská vzdálenost přesně 1).
    assert(!cesta->empty());
    assert(cesta->front() == start);
    assert(cesta->back() == cil);
    for (std::size_t i = 1; i < cesta->size(); ++i) {
        assert(manhattanska((*cesta)[i - 1], (*cesta)[i]) == 1);
    }

    std::cout << "Start: (" << start.first << ", " << start.second << "), cil: ("
              << cil.first << ", " << cil.second << ")\n";
    std::cout << "Nejmensi pocet kroku: " << cesta->size() - 1 << "\n\n";
    std::cout << vykresliBludiste(BLUDISTE, *cesta);
}

void cast2() {
    std::cout << "\n" << std::string(55, '=') << "\n";
    std::cout << "CAST 2: Ohodnocena mapa terenu - Dijkstra vs. A*\n";
    std::cout << std::string(55, '=') << "\n";

    const Souradnice start{0, 0};
    const Souradnice cil{static_cast<int>(TEREN.size()) - 1,
                         static_cast<int>(TEREN[0].size()) - 1};

    const auto vysledekDijkstra = dijkstra(TEREN, start, cil);
    const auto vysledekAStar = aStar(TEREN, start, cil);

    if (!vysledekDijkstra.has_value() || !vysledekAStar.has_value()) {
        std::cout << "Cesta neexistuje.\n";
        return;
    }

    std::cout << "Start: (" << start.first << ", " << start.second << "), cil: ("
              << cil.first << ", " << cil.second << ")\n";
    std::cout << "Cena cesty = soucet cen vstupnich bunek (start se neplati).\n\n";

    std::cout << std::left << std::setw(12) << "Algoritmus" << std::right << std::setw(12)
              << "Cena cesty" << std::setw(20) << "Navstivene bunky" << "\n";
    std::cout << std::string(44, '-') << "\n";
    std::cout << std::left << std::setw(12) << "Dijkstra" << std::right << std::setw(12)
              << vysledekDijkstra->cena << std::setw(20) << vysledekDijkstra->navstiveno
              << "\n";
    std::cout << std::left << std::setw(12) << "A*" << std::right << std::setw(12)
              << vysledekAStar->cena << std::setw(20) << vysledekAStar->navstiveno << "\n";

    const int rozdil = vysledekDijkstra->navstiveno - vysledekAStar->navstiveno;
    if (rozdil > 0) {
        const double usetreno = 100.0 * static_cast<double>(rozdil) /
                                static_cast<double>(vysledekDijkstra->navstiveno);
        std::cout << "\nA* prozkoumal o " << static_cast<int>(usetreno + 0.5)
                  << " % bunek mene a nasel stejne drahou cestu.\n";
    } else if (rozdil == 0) {
        std::cout << "\nOba algoritmy prozkoumaly stejny pocet bunek pri stejne cene.\n";
    } else {
        std::cout << "\nA* prozkoumal vice bunek, ale cena cesty je stejna.\n";
    }

    // Kontrola správnosti: cena musí odpovídat součtu cen buněk na cestě
    // a oba algoritmy musí najít stejně drahou (tj. optimální) cestu.
    int soucet = 0;
    for (std::size_t i = 1; i < vysledekDijkstra->cesta.size(); ++i) {
        const Souradnice& bunka = vysledekDijkstra->cesta[i];
        soucet += TEREN[static_cast<std::size_t>(bunka.first)]
                       [static_cast<std::size_t>(bunka.second)];
    }
    assert(soucet == vysledekDijkstra->cena);
    assert(vysledekAStar->cena == vysledekDijkstra->cena);

    if (soucet != vysledekDijkstra->cena || vysledekAStar->cena != vysledekDijkstra->cena) {
        std::cerr << "CHYBA: cena cesty nesouhlasi s cekavanou hodnotou.\n";
        return;
    }

    std::cout << "\nCesta nalezena Dijkstrou (* = cesta, cisla = cena pruchodni bunky):\n";
    std::cout << vykresliTeren(TEREN, vysledekDijkstra->cesta);
}

}  // namespace

int main() {
    cast1();
    cast2();
    return 0;
}
