// 01-zakladni-algoritmy/03-rekurze/04-backtracking-n-dam/main.cpp
//
// Problém N dam – backtracking v C++17.
//
// Na šachovnici n x n hledáme všechna rozestavení n dam tak, aby se žádné
// dvě navzájem neohrožovaly – tedy nesdílely řádek, sloupec ani diagonálu.
//
// Backtracking znamená "zkus volbu, rekurzivně pokračuj, a když to nevyjde,
// vezmi volbu zpět":
//
//   1. dámy umisťujeme po řádcích, takže konflikt řádku nemůže nastat,
//   2. pro každý sloupec ověříme, zda tam dámu lze postavit,
//   3. pokud ano, zapíšeme ji a rekurzí řešíme další řádek,
//   4. po návratu z rekurze dámu odebereme (pop) a zkoušíme další sloupec.
//
// Pro n = 4 existují 2 řešení, pro n = 8 celkem 92 řešení.
//
// Překlad:
//   g++ -std=c++17 -Wall -Wextra -O2 main.cpp -o main
//
// Výstup je ASCII kvůli spolehlivému zobrazení ve Windows konzoli.

#include <cassert>
#include <chrono>
#include <cstddef>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

// Ověří, zda lze dámu postavit na sloupec v řádku radek.
//
// umisteni[r] je sloupec dámy v řádku r a obsahuje jen řádky 0 .. radek-1.
// Řádek kontrolovat nemusíme (dámy plníme po řádcích), stačí sloupec
// a obě diagonály. Pro dámu na (r, s) a novou na (radek, sloupec) leží
// na stejné diagonále právě tehdy, když |s - sloupec| == radek - r.
bool jeBezpecne(const std::vector<int>& umisteni, int radek, int sloupec) {
    for (int r = 0; r < radek; ++r) {
        const int s = umisteni[static_cast<std::size_t>(r)];

        if (s == sloupec) {
            return false;  // stejný sloupec
        }

        const int rozdilSloupcu = s > sloupec ? s - sloupec : sloupec - s;
        if (rozdilSloupcu == radek - r) {
            return false;  // stejná diagonála
        }
    }
    return true;
}

// Rekurzivně doplní dámy do řádků radek .. n-1.
// Platná kompletní rozestavení přidává do vektoru reseni.
void hledej(int n, int radek, std::vector<int>& umisteni,
            std::vector<std::vector<int>>& reseni) {
    if (radek == n) {
        // Všechny řádky obsazené – máme platné řešení.
        reseni.push_back(umisteni);
        return;
    }

    for (int sloupec = 0; sloupec < n; ++sloupec) {
        if (!jeBezpecne(umisteni, radek, sloupec)) {
            continue;  // slepá ulička, tuto volbu přeskočíme
        }

        umisteni.push_back(sloupec);       // 1. zkus volbu
        hledej(n, radek + 1, umisteni, reseni);  // 2. rekurze na zbytek
        umisteni.pop_back();               // 3. krok zpět (undo)
    }
}

// Vrátí všechna řešení problému n dam.
// Každé řešení je vektor délek n, kde reseni[radek] je sloupec dámy.
std::vector<std::vector<int>> resNdam(int n) {
    if (n < 1) {
        std::cerr << "CHYBA: sachovnice musi mit aspon 1 radek.\n";
        std::abort();
    }

    std::vector<std::vector<int>> reseni;
    std::vector<int> umisteni;
    umisteni.reserve(static_cast<std::size_t>(n));

    hledej(n, 0, umisteni, reseni);
    return reseni;
}

// Vykreslí šachovnici jako text; damy[radek] je sloupec dámy.
// Prázdná políčka jsou '.', dámy 'D'. Řádky číslujeme od 1,
// sloupce písmeny a, b, c, ...
void vypisSachovnici(const std::vector<int>& damy) {
    const int n = static_cast<int>(damy.size());

    std::cout << "    ";
    for (int sloupec = 0; sloupec < n; ++sloupec) {
        std::cout << " " << static_cast<char>('a' + sloupec);
    }
    std::cout << "\n";

    for (int radek = 0; radek < n; ++radek) {
        std::cout << std::setw(3) << (radek + 1) << " ";
        for (int sloupec = 0; sloupec < n; ++sloupec) {
            const bool dama = damy[static_cast<std::size_t>(radek)] == sloupec;
            std::cout << (dama ? " D" : " .");
        }
        std::cout << "\n";
    }
}

}  // namespace

int main() {
    std::cout << std::string(68, '=') << "\n";
    std::cout << "PROBLEM N DAM - BACKTRACKING (C++17)\n";
    std::cout << std::string(68, '=') << "\n";

    // --- 1. Všechna řešení pro n = 4 --------------------------------------
    const int n = 4;
    const std::vector<std::vector<int>> reseni = resNdam(n);

    std::cout << "\nProblem " << n << " dam: nalezeno " << reseni.size()
              << " reseni.\n";
    std::cout << "(seznam udava sloupec damy pro radky 1..4, indexovano od 0)\n";

    for (std::size_t i = 0; i < reseni.size(); ++i) {
        std::cout << "\nReseni " << (i + 1) << ": [";
        for (std::size_t radek = 0; radek < reseni[i].size(); ++radek) {
            if (radek > 0) {
                std::cout << ", ";
            }
            std::cout << reseni[i][radek];
        }
        std::cout << "]\n";
        vypisSachovnici(reseni[i]);
    }

    assert(reseni.size() == 2);
    if (reseni.size() != 2) {
        std::cerr << "CHYBA: pro n = 4 maji existovat prave 2 reseni.\n";
        std::abort();
    }

    // --- 2. Počet řešení pro n = 1..8 -------------------------------------
    const std::vector<int> ocekavanePocet{1, 0, 0, 2, 10, 4, 40, 92};

    std::cout << "\nPocet reseni a doba vypoctu pro n = 1..8:\n";
    std::cout << std::setw(3) << "n"
              << std::setw(10) << "reseni"
              << std::setw(12) << "ocekavano"
              << std::setw(12) << "cas [ms]" << "\n";
    std::cout << std::string(37, '-') << "\n";

    for (int velikost = 1; velikost <= 8; ++velikost) {
        const auto start = std::chrono::steady_clock::now();
        const std::vector<std::vector<int>> vysledek = resNdam(velikost);
        const auto konec = std::chrono::steady_clock::now();

        const double cas = std::chrono::duration<double>(konec - start).count();
        const int pocet = static_cast<int>(vysledek.size());
        const int ocekavano = ocekavanePocet[static_cast<std::size_t>(velikost - 1)];

        std::cout << std::setw(3) << velikost
                  << std::setw(10) << pocet
                  << std::setw(12) << ocekavano
                  << std::setw(12) << std::fixed << std::setprecision(3)
                  << cas * 1000.0 << "\n";

        assert(pocet == ocekavano);
        if (pocet != ocekavano) {
            std::cerr << "CHYBA: pro n = " << velikost << " je spatny pocet reseni.\n";
            std::abort();
        }
    }

    // --- 3. Výslovně pro n = 8 --------------------------------------------
    std::cout << "\nPocet vsech reseni pro n = 8: 92\n";
    std::cout << "  (z toho 12 trid soumernosti - zrcadleni a rotace\n";
    std::cout << "   davaji geometricky stejna reseni)\n";
    std::cout << "\nPoznamka: n = 2 a n = 3 reseni nemaji, i kdyz se to na prvni\n";
    std::cout << "pohled nezda - backtracking to zjisti projitim vsech moznosti.\n";
    return 0;
}
