// tests.cpp
// Basit doğruluk testleri (harici test kütüphanesi kullanılmadı).
#include <iostream>
#include <string>

#include "Multiplier.hpp"
#include "PolynomialGenerator.hpp"

namespace {
int failures = 0;
int checks = 0;

void check(bool condition, const std::string& message) {
    ++checks;
    if (!condition) {
        ++failures;
        std::cerr << "BASARISIZ: " << message << "\n";
    }
}
}  // namespace

int main() {
    NaiveMultiplier naive;
    FFTMultiplier fft;
    const Multiplier* algorithms[] = {&naive, &fft};

    // 1) Elle hesaplanmış örnek: (1 + 2x)(3 + 4x) = 3 + 10x + 8x^2
    for (const Multiplier* m : algorithms) {
        Polynomial r = m->multiply(Polynomial({1, 2}), Polynomial({3, 4}));
        check(r == Polynomial({3, 10, 8}), m->name() + ": (1+2x)(3+4x)");
    }

    // 2) Negatif katsayılar: (x - 1)(x + 1) = x^2 - 1
    for (const Multiplier* m : algorithms) {
        Polynomial r = m->multiply(Polynomial({-1, 1}), Polynomial({1, 1}));
        check(r == Polynomial({-1, 0, 1}), m->name() + ": (x-1)(x+1)");
    }

    // 3) Sıfır polinomu ve sabit polinom
    for (const Multiplier* m : algorithms) {
        Polynomial p({5, -3, 2});
        check(m->multiply(p, Polynomial()).isZero(), m->name() + ": p * 0 = 0");
        check(m->multiply(p, Polynomial({1})) == p, m->name() + ": p * 1 = p");
    }

    // 4) Derece ve normalize: sondaki sıfırlar atılmalı
    check(Polynomial({1, 2, 0, 0}).degree() == 1, "normalize: derece 1");
    check(Polynomial({0, 0}).isZero(), "normalize: sifir polinomu");
    check(Polynomial({3, 10, 8}).toString() == "3 + 10x + 8x^2", "toString");

    // 5) Rastgele polinomlarda iki algoritma aynı sonucu vermeli
    PolynomialGenerator gen(2026);
    for (int degree : {0, 1, 2, 7, 31, 100, 255, 1000, 4097}) {
        Polynomial a = gen.generate(degree);
        Polynomial b = gen.generate(degree);
        check(naive.multiply(a, b) == fft.multiply(a, b),
              "rastgele, derece " + std::to_string(degree));
    }
    // Farklı derecelerde iki polinom
    {
        Polynomial a = gen.generate(10);
        Polynomial b = gen.generate(300);
        Polynomial r = fft.multiply(a, b);
        check(r == naive.multiply(a, b) && r.degree() == 310, "farkli dereceler");
    }

    // 6) Üreteç tekrarlanabilir olmalı (Python ile karşılaştırmanın temeli)
    {
        PolynomialGenerator g1(42), g2(42);
        check(g1.generate(50) == g2.generate(50), "ayni seed -> ayni polinom");
    }

    std::cout << (checks - failures) << "/" << checks << " test gecti\n";
    return failures == 0 ? 0 : 1;
}
