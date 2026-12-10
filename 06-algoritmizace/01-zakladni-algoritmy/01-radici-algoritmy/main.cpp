// 01-zakladni-algoritmy/01-radici-algoritmy/main.cpp
//
// Srovnávací benchmark šesti učebnicových řadicích algoritmů v C++17:
// Selection, Bubble, Insertion, Merge, Quick a výukový Timsort.
// Pro srovnání měříme i std::sort a std::stable_sort ze standardní knihovny.
//
// Každý algoritmus nejprve ověříme proti std::sort (benchmark nesmí měřit
// rychlý, ale špatný kód) a poté ho spustíme vícekrát na vždy nové kopii
// vstupu. Do tabulky zapisujeme nejlepší naměřený čas, který je nejméně
// zatížený šumem operačního systému.
//
// Na závěr předvedeme std::stable_sort s vlastním komparátorem (lambda)
// na struktuře Student a ukážeme, proč je stabilita užitečná.
//
// Překlad:
//   g++ -std=c++17 -Wall -Wextra -O2 main.cpp -o main
//
// Výstup je ASCII kvůli spolehlivému zobrazení ve Windows konzoli.

#include <algorithm>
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

constexpr int RANDOM_SEED = 42;
constexpr std::size_t PRAH_PRO_MINRUN = 64;

// ---------------------------------------------------------------------------
// 1. Implementace řadicích algoritmů
// ---------------------------------------------------------------------------

// Třídění výběrem (selection sort).
// V každém průchodu najde minimum zbytku pole a prohodí ho na začátek
// neseřazené části. Časová složitost O(n^2) ve všech případech,
// nestabilní, řadí na místě.
void selectionSort(std::vector<int>& pole) {
    const std::size_t n = pole.size();
    for (std::size_t i = 0; i + 1 < n; ++i) {
        std::size_t minimum = i;
        for (std::size_t j = i + 1; j < n; ++j) {
            if (pole[j] < pole[minimum]) {
                minimum = j;
            }
        }
        if (minimum != i) {
            std::swap(pole[i], pole[minimum]);
        }
    }
}

// Bublinkové třídění (bubble sort) s optimalizací předčasného konce.
// Porovnává sousední prvky a prohazuje je, dokud se v celém průchodu nic
// nezměnilo. O(n^2) průměrně i v nejhorším případě, O(n) na seřazeném
// vstupu. Stabilní, řadí na místě.
void bubbleSort(std::vector<int>& pole) {
    const std::size_t n = pole.size();
    for (std::size_t i = 0; i + 1 < n; ++i) {
        bool prohozeno = false;
        for (std::size_t j = 0; j + 1 < n - i; ++j) {
            if (pole[j] > pole[j + 1]) {
                std::swap(pole[j], pole[j + 1]);
                prohozeno = true;
            }
        }
        if (!prohozeno) {
            break;
        }
    }
}

// Třídění vkládáním (insertion sort).
// Bere postupně prvky z neseřazené části a vkládá je na správné místo
// v části již seřazené (posouváním větších prvků doprava).
// O(n^2) průměrně, O(n) na téměř seřazeném vstupu. Stabilní.
void insertionSort(std::vector<int>& pole) {
    for (std::size_t i = 1; i < pole.size(); ++i) {
        const int klic = pole[i];
        std::size_t j = i;
        while (j > 0 && pole[j - 1] > klic) {
            pole[j] = pole[j - 1];
            --j;
        }
        pole[j] = klic;
    }
}

// Slije dvě seřazená podpole pole[left .. mid) a pole[mid .. right).
// Podmínka <= zajišťuje stabilitu: při rovnosti bereme prvek zleva.
void merge(std::vector<int>& pole, std::size_t left, std::size_t mid,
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

// Třídění sléváním (merge sort), rekurzivní varianta.
// O(n log n) zaručeně, stabilní, potřebuje O(n) pomocného prostoru.
void mergeSortRozsah(std::vector<int>& pole, std::size_t left, std::size_t right) {
    if (right - left < 2) {
        return;
    }
    const std::size_t mid = left + (right - left) / 2;
    mergeSortRozsah(pole, left, mid);
    mergeSortRozsah(pole, mid, right);
    merge(pole, left, mid, right);
}

void mergeSort(std::vector<int>& pole) {
    mergeSortRozsah(pole, 0, pole.size());
}

// Lomutovo rozdělení s pivotem = medián z první, prostřední a poslední
// hodnoty. Volba mediánu tří prvků brání kvadratickému propadu na již
// seřazeném vstupu, který by jinak u pivota pole[high] nastal.
std::size_t partition(std::vector<int>& pole, std::size_t low, std::size_t high) {
    const std::size_t stred = low + (high - low) / 2;

    // Tři porovnání seřadí trojici (low, stred, high) vzestupně.
    if (pole[stred] < pole[low]) {
        std::swap(pole[stred], pole[low]);
    }
    if (pole[high] < pole[low]) {
        std::swap(pole[high], pole[low]);
    }
    if (pole[high] < pole[stred]) {
        std::swap(pole[high], pole[stred]);
    }

    // Medián (nyní na indexu stred) přesuneme na konec, aby ho Lomuto
    // schéma mělo po ruce jako pivota.
    std::swap(pole[stred], pole[high]);
    const int pivot = pole[high];

    std::size_t i = low;
    for (std::size_t j = low; j < high; ++j) {
        if (pole[j] < pivot) {
            std::swap(pole[i], pole[j]);
            ++i;
        }
    }
    std::swap(pole[i], pole[high]);
    return i;
}

// Rychlé třídění (quick sort), rekurzivní varianta.
// Průměrně O(n log n), nejhorší případ O(n^2), nestabilní, řadí na místě.
void quickSortRozsah(std::vector<int>& pole, std::size_t low, std::size_t high) {
    if (low >= high) {
        return;
    }
    const std::size_t pivotIndex = partition(pole, low, high);

    // Pivot je na finální pozici; rekurzivně setřídíme obě strany.
    if (pivotIndex > low) {
        quickSortRozsah(pole, low, pivotIndex - 1);
    }
    quickSortRozsah(pole, pivotIndex + 1, high);
}

void quickSort(std::vector<int>& pole) {
    if (pole.size() > 1) {
        quickSortRozsah(pole, 0, pole.size() - 1);
    }
}

// --- Timsort (stejný algoritmus, jaký používá std::stable_sort) ------------

struct Run {
    std::size_t start;
    std::size_t delka;
};

// Délka minimálního runu: pro malá n vrátí n, jinak hodnotu 32–64.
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

// Vrátí index za koncem přirozeného runu; klesající run otočí na místě.
std::size_t najdiPrirozenyRun(std::vector<int>& pole, std::size_t start) {
    const std::size_t n = pole.size();
    if (start + 1 >= n) {
        return n;
    }

    std::size_t konec = start + 1;
    if (pole[konec] < pole[start]) {
        // Přísně klesající run: rovnost by po otočení rozbila stabilitu.
        while (konec < n && pole[konec] < pole[konec - 1]) {
            ++konec;
        }
        std::reverse(pole.begin() + static_cast<std::ptrdiff_t>(start),
                     pole.begin() + static_cast<std::ptrdiff_t>(konec));
    } else {
        while (konec < n && pole[konec] >= pole[konec - 1]) {
            ++konec;
        }
    }
    return konec;
}

// Doplní krátký run insertion sortem do rozsahu [left, right).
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

// Stabilně slije pole[left .. mid) a pole[mid .. right) (rovnost zleva).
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

// Slévá runy na zásobníku podle Timsort invariantu délek.
// Pro každé tři poslední runy musí platit delka[-3] > delka[-2] + delka[-1]
// a delka[-2] > delka[-1]. Porušení pravidla znamená slít menší z dvojic.
void udrzujInvariant(std::vector<int>& pole, std::vector<Run>& zasobnik) {
    while (zasobnik.size() > 1) {
        std::size_t n = zasobnik.size() - 2;

        const bool pravidloPoruseno =
            (n > 0 && zasobnik[n - 1].delka <= zasobnik[n].delka + zasobnik[n + 1].delka) ||
            (n > 1 && zasobnik[n - 2].delka <= zasobnik[n - 1].delka + zasobnik[n].delka);

        if (pravidloPoruseno) {
            if (zasobnik[n - 1].delka < zasobnik[n + 1].delka) {
                --n;
            }
        } else if (zasobnik[n].delka <= zasobnik[n + 1].delka) {
            // Na zásobníku jsou jen dva runy a levý je kratší.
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

// Timsort v čistém C++ – řadí na místě a stabilně.
// O(n) na seřazeném vstupu, O(n log n) průměrně i v nejhorším případě.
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
            const std::size_t novyKonec = std::min(start + minrun, n);
            insertionSortRozsah(pole, start, novyKonec, konec);
            konec = novyKonec;
        }
        zasobnik.push_back(Run{start, konec - start});
        udrzujInvariant(pole, zasobnik);
        start = konec;
    }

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
// 2. Měření
// ---------------------------------------------------------------------------

using RaziciFunkce = void (*)(std::vector<int>&);

struct Algoritmus {
    const char* nazev;
    const char* slozitost;
    RaziciFunkce funkce;
};

// Změří nejlepší z opakovani běhů funkce na nové kopii vstupu.
// Po každém běhu ověří, že výsledek přesně odpovídá očekávanému setřídění.
double zmerNejlepsi(RaziciFunkce funkce, const std::vector<int>& data,
                    const std::vector<int>& ocekavane, int opakovani) {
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

void benchmark(std::size_t n) {
    std::mt19937 generator(static_cast<unsigned>(RANDOM_SEED) + static_cast<unsigned>(n));
    std::uniform_int_distribution<int> distribuce(0, static_cast<int>(n * 10));

    std::vector<int> data(n);
    for (int& hodnota : data) {
        hodnota = distribuce(generator);
    }

    std::vector<int> ocekavane = data;
    std::sort(ocekavane.begin(), ocekavane.end());

    const std::vector<Algoritmus> algoritmy{
        {"Selection sort", "O(n^2)", selectionSort},
        {"Bubble sort", "O(n^2)", bubbleSort},
        {"Insertion sort", "O(n^2)", insertionSort},
        {"Merge sort", "O(n log n)", mergeSort},
        {"Quick sort", "O(n log n) prum.", quickSort},
        {"Timsort (vyuka)", "O(n log n)", timsort},
        {"std::sort", "O(n log n)",
         [](std::vector<int>& p) { std::sort(p.begin(), p.end()); }},
        {"std::stable_sort", "O(n log n)",
         [](std::vector<int>& p) { std::stable_sort(p.begin(), p.end()); }},
    };

    std::vector<std::pair<std::string, double>> vysledky;
    vysledky.reserve(algoritmy.size());
    for (const Algoritmus& algoritmus : algoritmy) {
        vysledky.emplace_back(algoritmus.nazev,
                              zmerNejlepsi(algoritmus.funkce, data, ocekavane, 3));
    }

    double zaklad = 1.0;
    for (const auto& [nazev, cas] : vysledky) {
        if (nazev == "std::sort") {
            zaklad = cas;
            break;
        }
    }

    std::cout << "\nVelikost vstupu: n = " << n << "  (nahodna cela cisla)\n";
    std::cout << std::string(68, '-') << "\n";
    std::cout << std::left << std::setw(21) << "Algoritmus"
              << std::setw(18) << "Slozitost"
              << std::right << std::setw(10) << "Cas [ms]"
              << std::setw(14) << "Relativne" << "\n";
    std::cout << std::string(68, '-') << "\n";

    for (std::size_t i = 0; i < algoritmy.size(); ++i) {
        const double cas = vysledky[i].second;
        std::cout << std::left << std::setw(21) << algoritmy[i].nazev
                  << std::setw(18) << algoritmy[i].slozitost
                  << std::right << std::fixed << std::setprecision(3)
                  << std::setw(10) << cas * 1000.0
                  << std::setprecision(1) << std::setw(13) << cas / zaklad << "x\n";
    }
    std::cout << std::string(68, '-') << "\n";
    std::cout << "Relativne = kolikrat pomalejsi nez std::sort (1.0x).\n";
}

}  // namespace

// ---------------------------------------------------------------------------
// 3. Ukázka std::stable_sort s vlastním komparátorem
// ---------------------------------------------------------------------------

struct Student {
    std::string jmeno;
    std::string prijmeni;
    int vek;
    double body;
};

void vypisStudenty(const std::vector<Student>& studenti) {
    for (const Student& student : studenti) {
        std::cout << "   " << std::left << std::setw(12) << student.prijmeni
                  << std::setw(10) << student.jmeno
                  << std::right << std::setw(3) << student.vek << " let"
                  << std::fixed << std::setprecision(1)
                  << std::setw(7) << student.body << " b.\n";
    }
}

void ukazkaStableSort() {
    const std::vector<Student> studenti{
        {"Petr", "Novak", 21, 92.5},
        {"Anna", "Svobodova", 20, 88.0},
        {"Jan", "Novak", 20, 95.5},
        {"Eva", "Dvorakova", 22, 79.0},
        {"Tomas", "Cerny", 21, 88.0},
    };

    std::cout << "\n" << std::string(68, '=') << "\n";
    std::cout << "STD::STABLE_SORT S VLASTNIM KOMPARATOREM\n";
    std::cout << std::string(68, '=') << "\n";

    std::vector<Student> podleBodu = studenti;
    std::stable_sort(podleBodu.begin(), podleBodu.end(),
                     [](const Student& a, const Student& b) {
                         return a.body > b.body;  // sestupně podle bodů
                     });
    std::cout << "\n1) Studenti podle bodu sestupne (lambda, stable_sort):\n";
    vypisStudenty(podleBodu);

    std::vector<Student> podleJmena = studenti;
    std::stable_sort(podleJmena.begin(), podleJmena.end(),
                     [](const Student& a, const Student& b) {
                         if (a.prijmeni != b.prijmeni) {
                             return a.prijmeni < b.prijmeni;
                         }
                         return a.jmeno < b.jmeno;
                     });
    std::cout << "\n2) Studenti podle prijmeni, pak podle jmena:\n";
    vypisStudenty(podleJmena);

    // Stabilita: nejprve podle jména, potom podle věku. Studenti se stejným
    // věkem zůstanou seřazeni podle jména, protože stable_sort je stabilní.
    std::vector<Student> podleVeku = studenti;
    std::stable_sort(podleVeku.begin(), podleVeku.end(),
                     [](const Student& a, const Student& b) {
                         return a.jmeno < b.jmeno;
                     });
    std::stable_sort(podleVeku.begin(), podleVeku.end(),
                     [](const Student& a, const Student& b) {
                         return a.vek < b.vek;
                     });
    std::cout << "\n3) Stabilita: razeno podle jmena, potom podle veku:\n";
    vypisStudenty(podleVeku);

    std::cout << "\nPoznamka: std::sort stabilni neni, std::stable_sort ano.\n";
    std::cout << "Pri razeni podle vice kriterii je proto bezpecnejsi stable_sort,\n";
    std::cout << "nebo rovnou jeden komparator porovnavajici obe hodnoty.\n";
}

int main() {
    std::cout << std::string(68, '=') << "\n";
    std::cout << "BENCHMARK RADICICH ALGORITMU (C++17)\n";
    std::cout << std::string(68, '=') << "\n";
    std::cout << "U kazdeho algoritmu merime nejlepsi ze 3 opakovani.\n";

    benchmark(1'000);
    benchmark(3'000);

    ukazkaStableSort();
    return 0;
}
