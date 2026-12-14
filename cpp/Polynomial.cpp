// Polynomial.cpp
#include "Polynomial.hpp"

#include <sstream>
#include <utility>

Polynomial::Polynomial() : coeffs_{0} {}

Polynomial::Polynomial(std::vector<Coeff> coeffs) : coeffs_(std::move(coeffs)) {
    normalize();
}

void Polynomial::normalize() {
    while (coeffs_.size() > 1 && coeffs_.back() == 0) {
        coeffs_.pop_back();
    }
    if (coeffs_.empty()) {
        coeffs_.push_back(0);
    }
}

int Polynomial::degree() const {
    return static_cast<int>(coeffs_.size()) - 1;
}

bool Polynomial::isZero() const {
    return coeffs_.size() == 1 && coeffs_[0] == 0;
}

std::int64_t Polynomial::checksum() const {
    const std::int64_t MOD = 1'000'000'007LL;
    std::int64_t sum = 0;
    for (std::size_t i = 0; i < coeffs_.size(); ++i) {
        std::int64_t c = coeffs_[i] % MOD;
        if (c < 0) c += MOD;                           // negatif katsayılar için
        std::int64_t w = static_cast<std::int64_t>((i + 1) % MOD);
        sum = (sum + c * w) % MOD;                     // c, w < 2^30 -> taşma yok
    }
    return sum;
}

std::string Polynomial::toString() const {
    if (isZero()) return "0";
    std::ostringstream out;
    bool first = true;
    for (std::size_t i = 0; i < coeffs_.size(); ++i) {
        Coeff c = coeffs_[i];
        if (c == 0) continue;
        if (!first) out << (c < 0 ? " - " : " + ");
        else if (c < 0) out << "-";
        Coeff a = c < 0 ? -c : c;
        if (a != 1 || i == 0) out << a;
        if (i >= 1) out << "x";
        if (i >= 2) out << "^" << i;
        first = false;
    }
    return out.str();
}
