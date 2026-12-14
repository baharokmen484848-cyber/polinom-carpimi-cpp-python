"""Kullanım:  python3 main.py <naive|fft> <derece> [seed]

Aynı tohumla iki rastgele polinom üretir, seçilen algoritmayla çarpar ve
yalnızca ÇARPMA süresini ölçer. Çıktı (CSV satırı), C++ ile aynı biçimde:
    dil,algoritma,derece,sure_ms,checksum
Bellek ölçümü süreç dışından (benchmark betiği ile) yapılır.
"""

import sys
import time

from generator import PolynomialGenerator
from multiplier import make_multiplier


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(f"Kullanim: {argv[0]} <naive|fft> <derece> [seed]", file=sys.stderr)
        return 1

    algorithm = argv[1]
    try:
        degree = int(argv[2])
        seed = int(argv[3]) if len(argv) > 3 else 42
    except ValueError:
        degree = -1
        seed = 0

    multiplier = make_multiplier(algorithm)  # çok biçimlilik: Multiplier üzerinden çağrı
    if multiplier is None or degree < 0:
        print("Gecersiz algoritma ya da derece", file=sys.stderr)
        return 1

    gen = PolynomialGenerator(seed)
    a = gen.generate(degree)
    b = gen.generate(degree)

    start = time.perf_counter()
    c = multiplier.multiply(a, b)
    end = time.perf_counter()

    ms = (end - start) * 1000.0
    print(f"python,{multiplier.name},{degree},{ms:.6g},{c.checksum()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
