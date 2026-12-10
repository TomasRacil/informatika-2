// 01-zakladni-algoritmy/01-radici-algoritmy/06-timsort/main.cpp
//
// Výuková implementace Timsortu v C++17.
//
// Timsort je hybridní stabilní řadicí algoritmus, který v Pythonu pohání
// sorted() i list.sort() a v C++ je základem std::stable_sort. Kombinuje:
//
//   * insertion sort pro krátké úseky (na malých polích je nejrychlejší),
//   * merge sort pro slévání delších úseků (zaručuje O(n log n)),
//   * detekci přirozených runů (částečně seřazená data zpracuje téměř
//     lineárně).
//
// Implementace je záměrně zjednodušená: chybí galloping mode a pomocná
// pole se alokují při každém slévání. Slouží k pochopení algoritmu, ne
// k produkčnímu nasazení – v praxi používejte std::sort / std::stable_sort.
//
// Překlad:
//   g++ -std=c++17 -Wall -Wextra -O2 main.cpp -o main
//
// Výstup je ASCII, aby se správně zobrazil ve Windows konzoli.

#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstddef>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <string>
#include <utility>
#include <vector>

namespace {

// Nad touto délkou pole už Timsort nedělá jeden velký insertion sort, ale
// rozdělí vstup na runy o délce 32–64 prvků.
constexpr std::size_t PRAH_PRO_MINRUN = 64;

// Jeden run na zásobníku: kde začíná a jak je dlouhý.
struct Run {
    std::size_t start;
    std::size_t delka;
};

// ---------------------------------------------------------------------------
// 1. Jednotlivé kroky Timsortu
// ---------------------------------------------------------------------------

// Vypočítá délku minimálního runu pro pole o n prvcích.
//
// Pro n < 64 vrátí přímo n – celé pole se pak setřídí jediným insertion
// sortem. Jinak vezme nejvyšších šest bitů čísla n (tedy hodnotu 32–64)
// a pokud byly zahozené bity nenulové, přičte jedničku. Tím je zajištěno,
// že n / minrun je mocnina dvojky nebo těsně pod ní: počet runů je pak
// mocnina dvojky a slévání probíhá vyváženě.
std::size_t vypocitejMinrun(std::size_t n) {
    if (n < PRAH_PRO_MINRUN) {
        return n;
    }

    std::size_t r = 0;
    while (n >= PRAH_PRO_MINRUN) {
        r |= n & 1u;
        n >>= 1u;
    }
    return n + r;
}

// Najde přirozený run začínající na indexu start a vrátí index za jeho koncem.
//
// Run je maximální úsek, který je buď neklesající (<=), nebo přísně klesající (>).
// Striktní nerovnost u klesajícího runu není náhoda: kdyby se rovnost počítala
// jako klesání, otočením úseku by se změnilo pořadí stejných prvků a algoritmus
// by přestal být stabilní. Klesající run se na místě otočí, takže výsledkem
// je vždy vzestupný úsek.
std::size_t najdiPrirozenyRun(std::vector<int>& pole, std::size_t start) {
    const std::size_t n = pole.size();
    if (start + 1 >= n) {
        return n;
    }

    std::size_t konec = start + 1;
    if (pole[konec] < pole[start]) {
        // Přísně klesající run – najdeme jeho konec a otočíme ho.
        while (konec < n && pole[konec] < pole[konec - 1]) {
            ++konec;
        }
        std::reverse(pole.begin() + static_cast<std::ptrdiff_t>(start),
                     pole.begin() + static_cast<std::ptrdiff_t>(konec));
    } else {
        // Neklesající run – rovnost prvků ho nepřerušuje.
        while (konec < n && pole[konec] >= pole[konec - 1]) {
            ++konec;
        }
    }
    return konec;
}

// Doplní krátký run na délku minrun pomocí insertion sortu.
//
// Předpokládá, že pole[left .. zacatekNeserazeneho) je již vzestupně seřazený
// přirozený run a že right je horní mez rozsahu, který má mít délku alespoň
// minrun. Prvky od zacatekNeserazeneho do right se do seřazené části vkládají
// standardním insertion sortem.
void insertionSortRozsah(std::vector<int>& pole, std::size_t left, std::size_t right,
                         std::size_t zacatekNeserazeneho) {
    for (std::size_t i = zacatekNeserazeneho; i < right; ++i) {
        const int klic = pole[i];
        std::size_t j = i;
        while (j > left && pole[j - 1] > klic) {
            pole[j] = pole[j - 1];
            --j;
        }
        pole[j] = klic;
    }
}

// Stabilně slije dva sousední runy pole[left .. mid) a pole[mid .. right).
// Při rovnosti se bere prvek z levého runu (<=) – přesně to od stabilního
// slévání očekáváme.
void mergeRuns(std::vector<int>& pole, std::size_t left, std::size_t mid,
               std::size_t right) {
    std::vector<int> leva(pole.begin() + static_cast<std::ptrdiff_t>(left),
                          pole.begin() + static_cast<std::ptrdiff_t>(mid));
    std::vector<int> prava(pole.begin() + static_cast<std::ptrdiff_t>(mid),
                           pole.begin() + static_cast<std::ptrdiff_t>(right));

    std::size_t i = 0;
    std::size_t j = 0;
    std::size_t k = left;

    while (i < leva.size() && j < prava.size()) {
        if (leva[i] <= prava[j]) {
            pole[k] = leva[i];
            ++i;
        } else {
            pole[k] = prava[j];
            ++j;
        }
        ++k;
    }

    while (i < leva.size()) {
        pole[k] = leva[i];
        ++i;
        ++k;
    }
    while (j < prava.size()) {
        pole[k] = prava[j];
        ++j;
        ++k;
    }
}

// Udržuje Timsort invariant na zásobníku runů a podle něj slévá.
//
// Zásobník obsahuje dvojice (start, delka). Timsort vyžaduje, aby pro každé
// tři poslední runy platilo:
//
//     delka[-3] > delka[-2] + delka[-1]
//     delka[-2] > delka[-1]
//
// Díky tomu se slévají podobně dlouhé runy a nevznikají nevyvážené
// mezivýsledky (ty by zhoršily složitost). Poruší-li nový run pravidlo,
// slije se s kratším ze sousedů a kontrola se opakuje.
void udrzujInvariant(std::vector<int>& pole, std::vector<Run>& zasobnik) {
    while (zasobnik.size() > 1) {
        std::size_t n = zasobnik.size() - 2;

        const bool pravidloPoruseno =
            (n > 0 && zasobnik[n - 1].delka <= zasobnik[n].delka + zasobnik[n + 1].delka) ||
            (n > 1 && zasobnik[n - 2].delka <= zasobnik[n - 1].delka + zasobnik[n].delka);

        if (pravidloPoruseno) {
            // Slijeme menší z dvojic (n-1, n) a (n, n+1).
            if (zasobnik[n - 1].delka < zasobnik[n + 1].delka) {
                --n;
            }
        } else if (zasobnik[n].delka <= zasobnik[n + 1].delka) {
            // Na zásobníku jsou jen dva runy a levý je kratší – slijeme je.
        } else {
            break;
        }

        const Run levy = zasobnik[n];
        const Run pravy = zasobnik[n + 1];
        const std::size_t stred = levy.start + levy.delka;
        const std::size_t konec = stred + pravy.delka;

        mergeRuns(pole, levy.start, stred, konec);
        zasobnik[n] = Run{levy.start, levy.delka + pravy.delka};
        zasobnik.erase(zasobnik.begin() + static_cast<std::ptrdiff_t>(n + 1));
    }
}

// ---------------------------------------------------------------------------
// 2. Timsort
// ---------------------------------------------------------------------------

// Setřídí pole vzestupně na místě výukovým Timsortem.
//
// Algoritmus postupně prochází pole, z každého místa vytáhne přirozený run,
// krátké runy doplní insertion sortem na minrun a hotové runy ukládá na
// zásobník, který průběžně slévá. Na konci zásobník dolije do jediného
// setříděného pole.
//
// Časová složitost: O(n) na seřazeném vstupu, O(n log n) průměrně
// i v nejhorším případě.
// Stabilita: stabilní (klesající runy se otáčejí jen tehdy, jsou-li přísně
// klesající, a slévání bere při rovnosti zleva).
// Prostor: O(n) pro pomocná pole při slévání a O(log n) pro zásobník.
void timsort(std::vector<int>& pole) {
    const std::size_t n = pole.size();
    if (n < 2) {
        return;
    }

    const std::size_t minrun = vypocitejMinrun(n);
    std::vector<Run> zasobnik;

    std::size_t start = 0;
    while (start < n) {
        std::size_t konec = najdiPrirozenyRun(pole, start);
        if (konec - start < minrun) {
            // Run je kratší než minrun – prodloužíme ho a doseřadíme.
            const std::size_t novyKonec = std::min(start + minrun, n);
            insertionSortRozsah(pole, start, novyKonec, konec);
            konec = novyKonec;
        }
        zasobnik.push_back(Run{start, konec - start});
        udrzujInvariant(pole, zasobnik);
        start = konec;
    }

    // Zbytek zásobníku slijeme od vrcholu: runy jsou setříděné a sousedí,
    // takže stačí opakovaně slévat poslední dva.
    while (zasobnik.size() > 1) {
        const Run levy = zasobnik[zasobnik.size() - 2];
        const Run pravy = zasobnik.back();
        const std::size_t stred = levy.start + levy.delka;
        const std::size_t konec = stred + pravy.delka;

        mergeRuns(pole, levy.start, stred, konec);
        zasobnik[zasobnik.size() - 2] = Run{levy.start, levy.delka + pravy.delka};
        zasobnik.pop_back();
    }
}

// ---------------------------------------------------------------------------
// 3. Srovnávací implementace a pomocné funkce
// ---------------------------------------------------------------------------

// Klasický rekurzivní merge sort – referenční soupeř pro benchmark.
// Slévání používá stejnou funkci mergeRuns jako Timsort, takže rozdíl
// v čase jde na vrub pouze detekci runů a zásobníku.
void mergeSortRozsah(std::vector<int>& pole, std::size_t left, std::size_t right) {
    if (right - left < 2) {
        return;
    }
    const std::size_t mid = left + (right - left) / 2;
    mergeSortRozsah(pole, left, mid);
    mergeSortRozsah(pole, mid, right);
    mergeRuns(pole, left, mid, right);
}

void mergeSort(std::vector<int>& pole) {
    mergeSortRozsah(pole, 0, pole.size());
}

// Vypíše přirozené runy, které by Timsort na vstupu našel.
void vypisRuny(const std::vector<int>& pole) {
    std::vector<int> kopie = pole;
    std::size_t start = 0;
    while (start < kopie.size()) {
        const std::size_t konec = najdiPrirozenyRun(kopie, start);
        std::cout << "  run [" << std::setw(2) << start << ", "
                  << std::setw(2) << konec << ")  ";
        for (std::size_t i = start; i < konec; ++i) {
            std::cout << kopie[i] << " ";
        }
        std::cout << "\n";
        start = konec;
    }
    std::cout << "  -> po otoceni klesajicich runu: ";
    for (const int hodnota : kopie) {
        std::cout << hodnota << " ";
    }
    std::cout << "\n";
}

// Ověří Timsort proti std::sort na okrajových i běžných vstupech.
void overVzorky() {
    std::mt19937 generator(42);
    std::vector<std::pair<std::string, std::vector<int>>> vzorky;

    vzorky.emplace_back("prazdne pole", std::vector<int>{});
    vzorky.emplace_back("jednoprvkove pole", std::vector<int>{42});

    {
        std::vector<int> nahodne(1'000);
        std::uniform_int_distribution<int> distribuce(0, 9'999);
        for (int& hodnota : nahodne) {
            hodnota = distribuce(generator);
        }
        vzorky.emplace_back("nahodne pole", std::move(nahodne));
    }
    {
        std::vector<int> serazene(500);
        std::iota(serazene.begin(), serazene.end(), 0);
        vzorky.emplace_back("serazene pole", std::move(serazene));
    }
    {
        std::vector<int> opacne(500);
        for (std::size_t i = 0; i < opacne.size(); ++i) {
            opacne[i] = static_cast<int>(opacne.size() - i);
        }
        vzorky.emplace_back("opacne serazene pole", std::move(opacne));
    }
    vzorky.emplace_back("duplicity", std::vector<int>{7, 3, 7, 1, 7, 3, 1, 7, 3});

    for (const auto& [nazev, vzorek] : vzorky) {
        std::vector<int> kopie = vzorek;
        timsort(kopie);

        std::vector<int> ocekavane = vzorek;
        std::sort(ocekavane.begin(), ocekavane.end());

        assert(kopie == ocekavane);
        if (kopie != ocekavane) {
            std::cerr << "CHYBA: Timsort selhal na vzorku: " << nazev << "\n";
            std::abort();
        }

        std::cout << "  OK  " << std::left << std::setw(24) << nazev
                  << " n = " << std::setw(4) << vzorek.size() << "\n";
    }
}

// Vrátí seřazené pole, ve kterém je náhodně prohozeno několik dvojic.
std::vector<int> pripravSkoroSerazene(std::size_t n, std::size_t pocetProhozeni,
                                      std::mt19937& generator) {
    std::vector<int> pole(n);
    std::iota(pole.begin(), pole.end(), 0);

    std::uniform_int_distribution<std::size_t> distribuce(0, n - 1);
    for (std::size_t i = 0; i < pocetProhozeni; ++i) {
        const std::size_t a = distribuce(generator);
        const std::size_t b = distribuce(generator);
        std::swap(pole[a], pole[b]);
    }
    return pole;
}

// Změří nejlepší z opakovani běhů funkce na nové kopii vstupu.
// Po každém běhu ověří, že výsledek odpovídá očekávanému setřídění.
template <typename Funkce>
double zmerNejlepsi(Funkce funkce, const std::vector<int>& data,
                    const std::vector<int>& ocekavane, int opakovani = 3) {
    double nejlepsi = std::numeric_limits<double>::infinity();

    for (int i = 0; i < opakovani; ++i) {
        std::vector<int> kopie = data;

        const auto start = std::chrono::steady_clock::now();
        funkce(kopie);
        const auto konec = std::chrono::steady_clock::now();

        const double cas = std::chrono::duration<double>(konec - start).count();
        if (kopie != ocekavane) {
            std::cerr << "CHYBA: algoritmus neseradil data spravne.\n";
            std::abort();
        }
        nejlepsi = std::min(nejlepsi, cas);
    }
    return nejlepsi;
}

void benchmarkSkoroSerazene() {
    const std::size_t n = 5'000;
    const std::size_t pocetProhozeni = n / 50;

    std::mt19937 generator(42);
    const std::vector<int> data = pripravSkoroSerazene(n, pocetProhozeni, generator);
    const std::vector<int> ocekavane = [&data]() {
        std::vector<int> kopie = data;
        std::sort(kopie.begin(), kopie.end());
        return kopie;
    }();

    std::vector<std::pair<std::string, double>> vysledky;
    vysledky.emplace_back("Timsort (C++ vyuka)",
                          zmerNejlepsi([](std::vector<int>& p) { timsort(p); },
                                       data, ocekavane));
    vysledky.emplace_back("Merge sort",
                          zmerNejlepsi([](std::vector<int>& p) { mergeSort(p); },
                                       data, ocekavane));
    vysledky.emplace_back("std::sort",
                          zmerNejlepsi([](std::vector<int>& p) { std::sort(p.begin(), p.end()); },
                                       data, ocekavane));
    vysledky.emplace_back("std::stable_sort",
                          zmerNejlepsi([](std::vector<int>& p) { std::stable_sort(p.begin(), p.end()); },
                                       data, ocekavane));

    double zaklad = vysledky.front().second;
    for (const auto& [nazev, cas] : vysledky) {
        if (nazev == "std::sort") {
            zaklad = cas;
            break;
        }
    }

    std::cout << "\nTemer serazeny vstup: n = " << n
              << ", prohozeno " << pocetProhozeni << " dvojic\n";
    std::cout << std::string(56, '-') << "\n";
    std::cout << std::left << std::setw(24) << "Algoritmus"
              << std::right << std::setw(12) << "Cas [ms]"
              << std::setw(12) << "Relativne" << "\n";
    std::cout << std::string(56, '-') << "\n";
    for (const auto& [nazev, cas] : vysledky) {
        std::cout << std::left << std::setw(24) << nazev
                  << std::right << std::fixed << std::setprecision(3)
                  << std::setw(12) << cas * 1000.0
                  << std::setprecision(2) << std::setw(11) << cas / zaklad << "x\n";
    }
    std::cout << std::string(56, '-') << "\n";
    std::cout << "Timsort vyuzije dlouhe prirozene runy a provede jen par sleveni,\n";
    std::cout << "kdezto merge sort ma vzdy plnych O(n log n) prace.\n";
}

}  // namespace

int main() {
    std::cout << std::string(68, '=') << "\n";
    std::cout << "TIMSORT - VYUKOVA IMPLEMENTACE (C++17)\n";
    std::cout << std::string(68, '=') << "\n";

    const std::vector<int> vzor{3, 5, 8, 9, 7, 4, 1, 2, 6, 10, 12, 11};
    std::cout << "\n1) Prirozene runy na vzorovem poli\n";
    std::cout << "   vstup:  ";
    for (const int hodnota : vzor) {
        std::cout << hodnota << " ";
    }
    std::cout << "\n   minrun pro n = " << vzor.size() << ": "
              << vypocitejMinrun(vzor.size()) << "\n";
    vypisRuny(vzor);

    std::cout << "\n2) Overeni proti std::sort\n";
    overVzorky();

    std::cout << "\n3) Srovnani na temer serazenych datech\n";
    benchmarkSkoroSerazene();

    std::cout << "\nPoznamka: std::sort je obvykle introsort (quick sort + heap sort),\n";
    std::cout << "std::stable_sort je obvykle Timsort nebo merge sort. Pro produkci\n";
    std::cout << "pouzijte je; tato implementace slouzi k vyuce principu.\n";
    return 0;
}
