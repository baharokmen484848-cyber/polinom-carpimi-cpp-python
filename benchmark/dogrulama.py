"""Sonuçların doğruluğunu ve ölçümlerin teoriyle uyumunu denetler.

1) Katsayı karşılaştırması: Aynı tohumla üretilen iki polinomun çarpımı
   C++ klasik, C++ FFT ve Python FFT ile hesaplanır; 2n+1 katsayının HEPSİ
   tek tek karşılaştırılır (ölçüm deneyindeki sağlama değeri karşılaştırmasından daha güçlü).
   --python-naive verilirse Python klasik yöntem de eklenir (derece 100.000'de ~8 dk sürer).
2) FFT yuvarlama hatası: Ters FFT sonrası gerçek değerlerin en yakın tamsayıya uzaklığı.
   Bu değer 0,5'e yaklaşsaydı yuvarlama yanlış tamsayıyı verirdi.
   (C++ ve Python aynı FFT algoritmasını kullanır; hata Python tarafında ölçülür.)
3) Teoriyle uyum: sonuclar/ozet.csv'deki ölçülen artış oranları, teorik
   n^2 ve N log N (N: 2'nin kuvvetine tamamlanmış FFT boyu) artışlarıyla karşılaştırılır.
4) Klasik / FFT kesişme noktası: log-log doğrusal ara değerleme ile tahmin.

Kullanım (depo kök klasöründen):
    python3 benchmark/dogrulama.py                  # derece 100000
    python3 benchmark/dogrulama.py --derece 10000 --python-naive
Çıktı ekrana ve sonuclar/dogrulama.txt dosyasına yazılır.
"""

import argparse
import csv
import math
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CPP_DIR = ROOT / "cpp"
sys.path.insert(0, str(ROOT / "python"))

from generator import PolynomialGenerator  # noqa: E402
from multiplier import FFTMultiplier, NaiveMultiplier  # noqa: E402

lines: list[str] = []


def say(text: str = "") -> None:
    print(text, flush=True)
    lines.append(text)


def fft_size(degree: int) -> int:
    """İki derece-n polinomun çarpımı için kullanılan FFT boyu (2'nin kuvveti)."""
    return 1 << math.ceil(math.log2(2 * degree + 1))


# --------------------------------------------------------------------------- 1 ve 2
def cpp_coefficients(algorithm: str, degree: int, seed: int) -> list[int]:
    out = subprocess.run([str(CPP_DIR / "build" / "dump"), algorithm, str(degree), str(seed)],
                         capture_output=True, text=True, check=True).stdout
    return [int(x) for x in out.split()]


def python_fft_with_error(degree: int, seed: int) -> tuple[list[int], dict[str, float]]:
    """FFTMultiplier.multiply ile aynı adımlar; yuvarlamadan önceki değerler de incelenir."""
    gen = PolynomialGenerator(seed)
    a, b = gen.generate(degree), gen.generate(degree)
    result_size = len(a) + len(b) - 1
    n = fft_size(degree)
    fa = [complex(c) for c in a.coefficients] + [0j] * (n - len(a))
    fb = [complex(c) for c in b.coefficients] + [0j] * (n - len(b))
    FFTMultiplier.fft(fa, False)
    FFTMultiplier.fft(fb, False)
    for i in range(n):
        fa[i] *= fb[i]
    FFTMultiplier.fft(fa, True)

    coeffs = [round(fa[i].real) for i in range(result_size)]
    assert coeffs == FFTMultiplier().multiply(a, b).coefficients, "elle FFT != multiply()"
    stats = {
        "yuvarlama": max(abs(fa[i].real - round(fa[i].real)) for i in range(result_size)),
        "sanal": max(abs(fa[i].imag) for i in range(n)),
        "dolgu": max((abs(fa[i].real) for i in range(result_size, n)), default=0.0),
    }
    return coeffs, stats


def check_coefficients(degree: int, seed: int, with_python_naive: bool) -> bool:
    say(f"== 1) Katsayi karsilastirmasi (derece {degree}, seed {seed}) ==")
    subprocess.run(["make", "-C", str(CPP_DIR), "build/dump"], capture_output=True, check=True)

    results: dict[str, list[int]] = {
        "C++ klasik": cpp_coefficients("naive", degree, seed),
        "C++ FFT": cpp_coefficients("fft", degree, seed),
    }
    py_fft, stats = python_fft_with_error(degree, seed)
    results["Python FFT"] = py_fft
    if with_python_naive:
        start = time.perf_counter()
        gen = PolynomialGenerator(seed)
        a, b = gen.generate(degree), gen.generate(degree)
        results["Python klasik"] = NaiveMultiplier().multiply(a, b).coefficients
        say(f"   (Python klasik {time.perf_counter() - start:.0f} s surdu)")

    reference = results["C++ klasik"]
    all_equal = True
    for name, coeffs in results.items():
        equal = coeffs == reference
        all_equal &= equal
        say(f"   {name:14} katsayi sayisi {len(coeffs):>7}  ->  "
            f"{'C++ klasik ile BIREBIR AYNI' if equal else 'FARKLI!'}")
    say(f"   En buyuk |katsayi|: {max(map(abs, reference))}")
    say()
    say("== 2) FFT kayan nokta hatasi (Python FFT, ayni algoritma C++'ta da var) ==")
    say(f"   En buyuk yuvarlama hatasi |x - round(x)| : {stats['yuvarlama']:.3e}  "
        f"(0,5'e ulassaydi sonuc yanlis olurdu; pay ~{0.5 / max(stats['yuvarlama'], 1e-300):.1e} kat)")
    say(f"   En buyuk sanal kisim (ideal: 0)        : {stats['sanal']:.3e}")
    say(f"   Dolgu bolgesindeki en buyuk deger (0)  : {stats['dolgu']:.3e}")
    say()
    return all_equal


# --------------------------------------------------------------------------- 3 ve 4
def load_summary(path: Path) -> dict[tuple[str, str, int], float]:
    with path.open(encoding="utf-8") as f:
        return {(r["dil"], r["algoritma"], int(r["derece"])): float(r["ort_carpma_ms"])
                for r in csv.DictReader(f)}


def check_theory(summary: dict[tuple[str, str, int], float]) -> None:
    degrees = sorted({k[2] for k in summary})
    pairs = list(zip(degrees, degrees[1:]))
    say("== 3) Olculen artis oranlari ve teorik beklenti ==")
    say("   FFT boylari (N): " + ", ".join(f"{d} -> {fft_size(d)}" for d in degrees))
    header = "   " + f"{'':18}" + "".join(f"{f'{a}->{b}':>16}" for a, b in pairs)
    say(header)
    theory_n2 = [((b + 1) / (a + 1)) ** 2 for a, b in pairs]
    theory_nlogn = [fft_size(b) * math.log2(fft_size(b)) / (fft_size(a) * math.log2(fft_size(a)))
                    for a, b in pairs]
    say("   " + f"{'teorik n^2':18}" + "".join(f"{x:>15.1f}x" for x in theory_n2))
    for lang in ("cpp", "python"):
        say("   " + f"{lang + ' klasik':18}" +
            "".join(f"{summary[(lang, 'naive', b)] / summary[(lang, 'naive', a)]:>15.1f}x"
                    for a, b in pairs))
    say("   " + f"{'teorik N log N':18}" + "".join(f"{x:>15.1f}x" for x in theory_nlogn))
    for lang in ("cpp", "python"):
        say("   " + f"{lang + ' FFT':18}" +
            "".join(f"{summary[(lang, 'fft', b)] / summary[(lang, 'fft', a)]:>15.1f}x"
                    for a, b in pairs))
    say()

    say("== 4) Klasik / FFT kesisme noktasi (log-log ara degerleme) ==")
    for lang in ("cpp", "python"):
        ratios = [(d, math.log10(summary[(lang, "naive", d)] / summary[(lang, "fft", d)]))
                  for d in degrees]
        for (d1, r1), (d2, r2) in zip(ratios, ratios[1:]):
            if r1 < 0 <= r2:  # klasik hızlıyken FFT öne geçiyor
                x = math.log10(d1) + (-r1) / (r2 - r1) * (math.log10(d2) - math.log10(d1))
                say(f"   {lang:7}: FFT yaklasik derece {10 ** x:.0f} civarinda klasikten hizli hale geliyor")
                break
        else:
            say(f"   {lang:7}: olculen aralikta kesisme yok")
    say()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--derece", type=int, default=100000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--python-naive", action="store_true")
    parser.add_argument("--cikti", type=Path, default=ROOT / "sonuclar")
    args = parser.parse_args()

    ok = check_coefficients(args.derece, args.seed, args.python_naive)
    summary_file = args.cikti / "ozet.csv"
    if summary_file.exists():
        check_theory(load_summary(summary_file))
    say("SONUC: " + ("tum katsayilar birebir ayni." if ok else "UYUSMAZLIK VAR!"))

    args.cikti.mkdir(parents=True, exist_ok=True)
    (args.cikti / "dogrulama.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
