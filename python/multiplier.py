"""Strateji (Strategy) tasarım deseni: çarpma algoritmaları ortak bir soyut
arayüzden türer. C++'taki saf sanal fonksiyonların Python karşılığı
`abc.ABC` + `@abstractmethod`'dur.
"""

import math
from abc import ABC, abstractmethod

from polynomial import Polynomial


class Multiplier(ABC):
    """Soyut taban sınıf: doğrudan örneği oluşturulamaz (TypeError)."""

    @abstractmethod
    def multiply(self, a: Polynomial, b: Polynomial) -> Polynomial: ...

    @property
    @abstractmethod
    def name(self) -> str: ...


class NaiveMultiplier(Multiplier):
    """Klasik (okul yöntemi) çarpma -> O(n^2)"""

    @property
    def name(self) -> str:
        return "naive"

    def multiply(self, a: Polynomial, b: Polynomial) -> Polynomial:
        ac, bc = a.coefficients, b.coefficients
        m = len(bc)
        result = [0] * (len(ac) + m - 1)

        # c_{i+j} += a_i * b_j   (n * m adet çarpma)
        for i, ai in enumerate(ac):
            if ai == 0:
                continue
            for j in range(m):
                result[i + j] += ai * bc[j]
        return Polynomial(result)


class FFTMultiplier(Multiplier):
    """FFT tabanlı çarpma: değer gösterimine geç, noktasal çarp, geri dön -> O(n log n)"""

    @property
    def name(self) -> str:
        return "fft"

    @staticmethod
    def fft(a: list[complex], invert: bool) -> None:
        """Yerinde (in-place), yinelemeli Cooley-Tukey radix-2 FFT.
        invert=True ise ters FFT uygulanır (sonuç n'e bölünmüş olarak döner)."""
        n = len(a)  # n her zaman 2'nin kuvveti

        # 1) Bit-ters (bit-reversal) permütasyonu
        j = 0
        for i in range(1, n):
            bit = n >> 1
            while j & bit:
                j ^= bit
                bit >>= 1
            j ^= bit
            if i < j:
                a[i], a[j] = a[j], a[i]

        # 2) Birim kökleri tablosu (cos/sin ile doğrudan; C++ ile aynı yöntem)
        sign = -1.0 if invert else 1.0
        roots = [
            complex(math.cos(2 * math.pi * k / n), sign * math.sin(2 * math.pi * k / n))
            for k in range(n // 2)
        ]

        # 3) Kelebek (butterfly) işlemleri: uzunluk 2, 4, 8, ..., n
        length = 2
        while length <= n:
            half = length // 2
            step = n // length
            for start in range(0, n, length):
                for k in range(half):
                    u = a[start + k]
                    v = a[start + k + half] * roots[k * step]
                    a[start + k] = u + v
                    a[start + k + half] = u - v
            length <<= 1

        if invert:
            for i in range(n):
                a[i] /= n

    def multiply(self, a: Polynomial, b: Polynomial) -> Polynomial:
        result_size = len(a) + len(b) - 1
        n = 1
        while n < result_size:
            n <<= 1  # 2'nin kuvvetine yuvarla

        fa = [complex(c) for c in a.coefficients] + [0j] * (n - len(a))
        fb = [complex(c) for c in b.coefficients] + [0j] * (n - len(b))

        self.fft(fa, False)  # katsayı -> değer gösterimi
        self.fft(fb, False)
        for i in range(n):  # noktasal çarpım
            fa[i] *= fb[i]
        self.fft(fa, True)  # değer -> katsayı gösterimi

        return Polynomial(round(fa[i].real) for i in range(result_size))


def make_multiplier(name: str) -> Multiplier | None:
    """Fabrika fonksiyonu: isimden algoritma nesnesi üretir ("naive" / "fft")."""
    registry: dict[str, type[Multiplier]] = {
        "naive": NaiveMultiplier,
        "fft": FFTMultiplier,
    }
    cls = registry.get(name)
    return cls() if cls else None
