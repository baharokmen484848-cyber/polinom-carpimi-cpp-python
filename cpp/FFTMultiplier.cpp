// FFTMultiplier.cpp
#include <cmath>
#include <utility>

#include "Multiplier.hpp"

namespace {
const double PI = std::acos(-1.0);
}

void FFTMultiplier::fft(std::vector<Complex>& a, bool invert) {
    const std::size_t n = a.size();   // n her zaman 2'nin kuvveti

    // 1) Bit-ters (bit-reversal) permütasyonu
    for (std::size_t i = 1, j = 0; i < n; ++i) {
        std::size_t bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) std::swap(a[i], a[j]);
    }

    // 2) Birim kökleri tablosu: w_k = e^{±2*pi*i*k/n}
    //    Kökler cos/sin ile doğrudan hesaplanır (art arda çarpmaya göre daha az yuvarlama hatası).
    const double sign = invert ? -1.0 : 1.0;
    std::vector<Complex> roots(n / 2);
    for (std::size_t k = 0; k < n / 2; ++k) {
        const double ang = 2.0 * PI * static_cast<double>(k) / static_cast<double>(n);
        roots[k] = Complex(std::cos(ang), sign * std::sin(ang));
    }

    // 3) Kelebek (butterfly) işlemleri: uzunluk 2, 4, 8, ..., n
    for (std::size_t len = 2; len <= n; len <<= 1) {
        const std::size_t half = len / 2;
        const std::size_t step = n / len;              // bu seviyede kullanılacak kök aralığı
        for (std::size_t start = 0; start < n; start += len) {
            for (std::size_t k = 0; k < half; ++k) {
                const Complex u = a[start + k];
                const Complex v = a[start + k + half] * roots[k * step];
                a[start + k] = u + v;
                a[start + k + half] = u - v;
            }
        }
    }

    if (invert) {
        for (auto& x : a) x /= static_cast<double>(n);
    }
}

Polynomial FFTMultiplier::multiply(const Polynomial& a, const Polynomial& b) const {
    const std::size_t resultSize = a.size() + b.size() - 1;
    std::size_t n = 1;
    while (n < resultSize) n <<= 1;                    // 2'nin kuvvetine yuvarla

    std::vector<Complex> fa(n), fb(n);
    for (std::size_t i = 0; i < a.size(); ++i) fa[i] = Complex(static_cast<double>(a[i]), 0.0);
    for (std::size_t i = 0; i < b.size(); ++i) fb[i] = Complex(static_cast<double>(b[i]), 0.0);

    fft(fa, false);                                    // katsayı -> değer gösterimi
    fft(fb, false);
    for (std::size_t i = 0; i < n; ++i) fa[i] *= fb[i]; // noktasal çarpım
    fft(fa, true);                                     // değer -> katsayı gösterimi

    std::vector<Polynomial::Coeff> result(resultSize);
    for (std::size_t i = 0; i < resultSize; ++i) {
        result[i] = static_cast<Polynomial::Coeff>(std::llround(fa[i].real()));
    }
    return Polynomial(std::move(result));
}

std::unique_ptr<Multiplier> makeMultiplier(const std::string& name) {
    if (name == "naive") return std::make_unique<NaiveMultiplier>();
    if (name == "fft") return std::make_unique<FFTMultiplier>();
    return nullptr;
}
