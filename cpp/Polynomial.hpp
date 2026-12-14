// Polynomial.hpp
// Tamsayı katsayılı bir polinomu temsil eden değer sınıfı.
// coeffs_[i] -> x^i teriminin katsayısı (en düşük dereceden en yükseğe).
#pragma once

#include <cstdint>
#include <string>
#include <vector>

class Polynomial {
public:
    using Coeff = std::int64_t;

    // Sıfır polinomu: {0}
    Polynomial();
    // Katsayı listesinden polinom; sondaki sıfırlar atılır.
    explicit Polynomial(std::vector<Coeff> coeffs);

    int degree() const;                       // sıfır polinomu için 0
    std::size_t size() const { return coeffs_.size(); }
    Coeff operator[](std::size_t i) const { return coeffs_[i]; }
    const std::vector<Coeff>& coefficients() const { return coeffs_; }
    bool isZero() const;

    bool operator==(const Polynomial& other) const { return coeffs_ == other.coeffs_; }
    bool operator!=(const Polynomial& other) const { return !(*this == other); }

    // Dil karşılaştırması için ortak sağlama değeri:
    // sum((i+1) * c_i) mod 1_000_000_007  (Python tarafı birebir aynı formülü kullanır)
    std::int64_t checksum() const;

    std::string toString() const;             // örn. "3 + 10x + 8x^2"

private:
    void normalize();                         // sondaki sıfır katsayıları siler
    std::vector<Coeff> coeffs_;
};
