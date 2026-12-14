// main.cpp
// Kullanım:  polymul <naive|fft> <derece> [seed]
// Aynı tohumla iki rastgele polinom üretir, seçilen algoritmayla çarpar ve
// yalnızca ÇARPMA süresini ölçer. Çıktı (CSV satırı):
//   dil,algoritma,derece,sure_ms,checksum
// Bellek ölçümü süreç dışından (benchmark betiği ile) yapılır.
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>

#include "Multiplier.hpp"
#include "PolynomialGenerator.hpp"

int main(int argc, char* argv[]) {
    if (argc < 3) {
        std::cerr << "Kullanim: " << argv[0] << " <naive|fft> <derece> [seed]\n";
        return 1;
    }

    const std::string algorithm = argv[1];
    const int degree = std::atoi(argv[2]);
    const std::uint64_t seed = argc > 3 ? std::strtoull(argv[3], nullptr, 10) : 42ULL;

    auto multiplier = makeMultiplier(algorithm);   // çok biçimlilik: Multiplier* üzerinden çağrı
    if (!multiplier || degree < 0) {
        std::cerr << "Gecersiz algoritma ya da derece\n";
        return 1;
    }

    PolynomialGenerator gen(seed);
    const Polynomial a = gen.generate(degree);
    const Polynomial b = gen.generate(degree);

    const auto start = std::chrono::steady_clock::now();
    const Polynomial c = multiplier->multiply(a, b);
    const auto end = std::chrono::steady_clock::now();

    const double ms = std::chrono::duration<double, std::milli>(end - start).count();
    std::cout << "cpp," << multiplier->name() << "," << degree << "," << ms << ","
              << c.checksum() << "\n";
    return 0;
}
