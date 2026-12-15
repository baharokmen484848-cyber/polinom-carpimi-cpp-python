// dump.cpp
// Doğrulama amaçlı: çarpım sonucunun TÜM katsayılarını satır satır yazar.
// Kullanım:  dump <naive|fft> <derece> [seed]
// benchmark/dogrulama.py bu çıktıyı Python sonucuyla katsayı katsayı karşılaştırır.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>

#include "Multiplier.hpp"
#include "PolynomialGenerator.hpp"

int main(int argc, char* argv[]) {
    if (argc < 3) {
        std::fprintf(stderr, "Kullanim: %s <naive|fft> <derece> [seed]\n", argv[0]);
        return 1;
    }
    auto multiplier = makeMultiplier(argv[1]);
    const int degree = std::atoi(argv[2]);
    const std::uint64_t seed = argc > 3 ? std::strtoull(argv[3], nullptr, 10) : 42ULL;
    if (!multiplier || degree < 0) {
        std::fprintf(stderr, "Gecersiz algoritma ya da derece\n");
        return 1;
    }

    PolynomialGenerator gen(seed);
    const Polynomial a = gen.generate(degree);
    const Polynomial b = gen.generate(degree);
    const Polynomial c = multiplier->multiply(a, b);
    for (Polynomial::Coeff x : c.coefficients()) {
        std::printf("%lld\n", static_cast<long long>(x));
    }
    return 0;
}
