// PolynomialGenerator.hpp
// Tekrarlanabilir rastgele polinom üreteci.
// C++ ve Python aynı tohumla (seed) BİREBİR aynı polinomları üretsin diye
// standart kütüphane yerine basit bir 64-bit LCG kullanılır
// (sabitler: Knuth MMIX). Python tarafı aynı formülü uygular.
#pragma once

#include <cstdint>
#include <utility>
#include <vector>

#include "Polynomial.hpp"

class PolynomialGenerator {
public:
    explicit PolynomialGenerator(std::uint64_t seed) : state_(seed) {}

    // Derecesi tam olarak `degree` olan, katsayıları [-9, 9] aralığında bir polinom.
    Polynomial generate(int degree) {
        std::vector<Polynomial::Coeff> coeffs(static_cast<std::size_t>(degree) + 1);
        for (auto& c : coeffs) {
            c = nextCoeff();
        }
        if (coeffs.back() == 0) coeffs.back() = 1;   // derece tam `degree` olsun
        return Polynomial(std::move(coeffs));
    }

private:
    std::uint64_t next() {
        // unsigned taşma C++'ta tanımlıdır: otomatik olarak mod 2^64
        state_ = state_ * 6364136223846793005ULL + 1442695040888963407ULL;
        return state_;
    }

    Polynomial::Coeff nextCoeff() {
        return static_cast<Polynomial::Coeff>((next() >> 33) % 19) - 9;
    }

    std::uint64_t state_;
};
