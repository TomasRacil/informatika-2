// 01-zakladni-algoritmy/03-rekurze/03-hanojske-veze/main.cpp
//
// Hanojské věže – rekurze a princip "rozděl a panuj" v C++17.
//
// Úloha: přenést n disků z tyče A na tyč C za pomoci tyče B, přičemž se
// přesouvá vždy jen jeden disk a větší disk nesmí ležet na menším.
//
// Rekurzivní rozklad pro n disků:
//   1. přenes n-1 disků z "odkud" na "pomoci",
//   2. přenes největší disk z "odkud" na "kam",
//   3. přenes n-1 disků z "pomoci" na "kam".
//
// Počet tahů je 2^n - 1 – roste exponenciálně, takže 64 disků by při
// jednom tahu za sekundu trvalo zhruba 585 miliard let.
//
// Překlad:
//   g++ -std=c++17 -Wall -Wextra -O2 main.cpp -o main
//
// Výstup je ASCII kvůli spolehlivému zobrazení ve Windows konzoli.

#include <algorithm>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

namespace {

// Jeden tah: který disk se přesouvá a odkud kam.
struct Tah {
    int disk;
    char odkud;
    char kam;
};

// Zformátuje celé číslo s mezerou jako oddělovačem tisíců (česká norma).
std::string formatCislo(std::uint64_t hodnota) {
    const std::string text = std::to_string(hodnota);
    std::string vysledek;
    vysledek.reserve(text.size() + text.size() / 3);

    int citac = 0;
    for (auto it = text.rbegin(); it != text.rend(); ++it) {
        if (citac == 3) {
            vysledek.push_back(' ');
            citac = 0;
        }
        vysledek.push_back(*it);
        ++citac;
    }
    std::reverse(vysledek.begin(), vysledek.end());
    return vysledek;
}

// Přesune n nejmenších disků z tyče odkud na tyč kam a vrátí počet tahů.
//
// Disky na každé tyči jsou myšlené jako zásobník: nejmenší nahoře.
// Pokud je tahy != nullptr, každý tah se do vektoru zapíše. Předáním
// nullptr získáme jen počet tahů bez zbytečné alokace paměti.
std::uint64_t presun(int n, char odkud, char kam, char pomoci,
                     std::vector<Tah>* tahy) {
    if (n == 0) {
        // Základní případ: není co přesouvat.
        return 0;
    }

    // 1. n-1 menších disků ustoupí na pomocnou tyč.
    std::uint64_t pocet = presun(n - 1, odkud, pomoci, kam, tahy);

    // 2. Největší disk jde rovnou na cíl – v tu chvíli je cíl prázdný.
    if (tahy != nullptr) {
        tahy->push_back(Tah{n, odkud, kam});
    }
    ++pocet;

    // 3. n-1 disků z pomocné tyče na cíl; pomocná je teď původní tyč.
    pocet += presun(n - 1, pomoci, kam, odkud, tahy);
    return pocet;
}

// Vrátí teoretický počet tahů pro n disků, tedy 2^n - 1.
//
// Pro n >= 64 se výsledek do uint64_t nevejde (2^64 - 1 je maximum),
// proto vracíme maximum a v komentáři na to upozorňujeme.
std::uint64_t pocetTahu(unsigned n) {
    if (n >= 64) {
        return std::numeric_limits<std::uint64_t>::max();
    }
    return (std::uint64_t{1} << n) - 1;
}

// Simuluje tahy na skutečných tyčích a ověří, že jsou legální.
// Tyč je vektor, kde index 0 je dno a back() je vrchol.
void overTahy(const std::vector<Tah>& tahy, int n) {
    std::vector<int> tyce[3];
    for (int disk = n; disk >= 1; --disk) {
        tyce[0].push_back(disk);  // na tyči A leží dole největší disk
    }

    for (const Tah& tah : tahy) {
        const int odkud = tah.odkud - 'A';
        const int kam = tah.kam - 'A';

        assert(odkud >= 0 && odkud < 3 && kam >= 0 && kam < 3);
        assert(!tyce[odkud].empty());

        const int disk = tyce[odkud].back();
        assert(disk == tah.disk);  // algoritmus přesouvá jiný disk, než ohlásil
        tyce[odkud].pop_back();

        // Větší disk nesmí ležet na menším.
        assert(tyce[kam].empty() || tyce[kam].back() > disk);
        tyce[kam].push_back(disk);
    }

    std::vector<int> ocekavane;
    for (int disk = n; disk >= 1; --disk) {
        ocekavane.push_back(disk);
    }
    if (tyce[2] != ocekavane) {
        std::cerr << "CHYBA: simulace neskoncila se spravnym rozestavenim.\n";
        std::abort();
    }
}

}  // namespace

int main() {
    std::cout << std::string(68, '=') << "\n";
    std::cout << "HANOJSKE VEZE - REKURZIVNI RESENI (C++17)\n";
    std::cout << std::string(68, '=') << "\n";

    // --- 1. Výpis tahů pro malý počet disků --------------------------------
    const int n = 3;
    std::vector<Tah> tahy;
    const std::uint64_t pocet = presun(n, 'A', 'C', 'B', &tahy);

    std::cout << "\nHanojske veze pro n = " << n
              << " (z A na C, pomocna tyc B):\n";
    for (std::size_t i = 0; i < tahy.size(); ++i) {
        std::cout << std::setw(3) << (i + 1) << ". disk " << tahy[i].disk
                  << ": " << tahy[i].odkud << " -> " << tahy[i].kam << "\n";
    }
    std::cout << "  celkem tahu: " << pocet << "   (2^" << n << " - 1 = "
              << pocetTahu(static_cast<unsigned>(n)) << ")\n";

    // --- 2. Kontrola: simulace tahů na skutečných tyčích -------------------
    std::cout << "\nKontrola legality tahu (simulace na trech tycich): ";
    overTahy(tahy, n);
    std::cout << "OK\n";

    // --- 3. Počet tahů roste exponenciálně ---------------------------------
    std::cout << "\nPocet tahu v zavislosti na n:\n";
    std::cout << std::setw(3) << "n"
              << std::setw(12) << "namereno"
              << std::setw(12) << "2^n - 1"
              << std::setw(10) << "souhlasi" << "\n";
    std::cout << std::string(37, '-') << "\n";

    for (int disk = 1; disk <= 10; ++disk) {
        const std::uint64_t namereno = presun(disk, 'A', 'C', 'B', nullptr);
        const std::uint64_t teoreticky = pocetTahu(static_cast<unsigned>(disk));
        std::cout << std::setw(3) << disk
                  << std::setw(12) << namereno
                  << std::setw(12) << teoreticky
                  << std::setw(10) << (namereno == teoreticky ? "ano" : "ne")
                  << "\n";
        assert(namereno == teoreticky);
    }

    // --- 4. Co z toho plyne ------------------------------------------------
    const std::uint64_t tahy64 = pocetTahu(64);
    std::cout << "\nPro 64 disku by bylo potreba " << formatCislo(tahy64)
              << " tahu.\n";
    std::cout << "Pri jednom tahu za sekundu je to asi 585 miliard let -\n";
    std::cout << "mnohonasobek stari vesmiru. Exponencialni slozitost nejde obejit.\n";
    std::cout << "\nPoznamka: n = 64 nelze odsimulovat, protoze by algoritmus\n";
    std::cout << "provedl 2^64 - 1 volani. Pocet pocitame vzorcem, ne rekurzi.\n";
    return 0;
}
