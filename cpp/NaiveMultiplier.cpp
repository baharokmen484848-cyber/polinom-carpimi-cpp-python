// NaiveMultiplier.cpp
#include "Multiplier.hpp"

Polynomial NaiveMultiplier::multiply(const Polynomial& a, const Polynomial& b) const {
    const std::size_t n = a.size();
    const std::size_t m = b.size();
    std::vector<Polynomial::Coeff> result(n + m - 1, 0);

    // c_{i+j} += a_i * b_j   (n * m adet çarpma)
    for (std::size_t i = 0; i < n; ++i) {
        const Polynomial::Coeff ai = a[i];
        if (ai == 0) continue;
        for (std::size_t j = 0; j < m; ++j) {
            result[i + j] += ai * b[j];
        }
    }
    return Polynomial(std::move(result));
}
