// Multiplier.hpp
// Strateji (Strategy) tasarım deseni: çarpma algoritmaları ortak bir soyut
// arayüzden türer; çağıran kod hangi algoritmanın çalıştığını bilmek zorunda değildir.
#pragma once

#include <complex>
#include <memory>
#include <string>
#include <vector>

#include "Polynomial.hpp"

// Soyut taban sınıf (saf sanal fonksiyonlar -> örneği oluşturulamaz)
class Multiplier {
public:
    virtual ~Multiplier() = default;
    virtual Polynomial multiply(const Polynomial& a, const Polynomial& b) const = 0;
    virtual std::string name() const = 0;
};

// Klasik (okul yöntemi) çarpma: her terim her terimle çarpılır -> O(n^2)
class NaiveMultiplier : public Multiplier {
public:
    Polynomial multiply(const Polynomial& a, const Polynomial& b) const override;
    std::string name() const override { return "naive"; }
};

// FFT tabanlı çarpma: değer gösterimine geç, noktasal çarp, geri dön -> O(n log n)
class FFTMultiplier : public Multiplier {
public:
    using Complex = std::complex<double>;

    Polynomial multiply(const Polynomial& a, const Polynomial& b) const override;
    std::string name() const override { return "fft"; }

    // Yerinde (in-place), yinelemeli Cooley-Tukey radix-2 FFT.
    // invert = true ise ters FFT uygulanır (sonuç n'e bölünmüş olarak döner).
    static void fft(std::vector<Complex>& a, bool invert);
};

// Fabrika fonksiyonu: isimden algoritma nesnesi üretir ("naive" / "fft").
// Bilinmeyen isimde nullptr döner.
std::unique_ptr<Multiplier> makeMultiplier(const std::string& name);
