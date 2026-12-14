"""Polinom çarpımı ölçüm deneyi: C++ ve Python, klasik (naive) ve FFT.

Ölçülenler (her dil x algoritma x derece için):
  * Çarpma süresi  -> programın kendi içinde yalnızca multiply() için ölçtüğü süre
  * Duvar süresi   -> sürecin başlatılmasından bitişine kadar geçen toplam süre
                      (Python'da yorumlayıcının açılışı da buna dahildir)
  * İşlemci süresi -> kullanıcı + sistem CPU süresi; CPU kullanımı = CPU / duvar
  * Bellek         -> sürecin ulaştığı en yüksek yerleşik bellek (max RSS)
Ayrıca: C++ derleme süresi, Python bayt-kodu derleme süresi, ortam bilgisi.

Yöntem:
  * Her ölçüm AYRI bir süreçte çalışır; böylece bellek değerleri birbirine karışmaz.
    Sürecin kaynak kullanımı os.wait4() ile yalnızca o sürece özel olarak okunur.
  * Önce sonuca sayılmayan 1 ısınma çalıştırması, ardından --tekrar kadar (varsayılan 3)
    resmi ölçüm yapılır ve ortalaması alınır. Bir önceki derecede ortalama süre
    10 saniyeyi geçtiyse ısınma atlanır (dakikalar süren çalıştırmalarda ısınmanın
    etkisi ihmal edilebilir, deney süresi ise gereksiz yere uzar).
  * Her çalıştırma sonucun sağlama değerini (checksum) yazar; aynı derecede tüm
    dil/algoritma birleşimlerinin aynı değeri vermesi beklenir.

Kullanım (depo kök klasöründen):
    python3 benchmark/benchmark.py
    python3 benchmark/benchmark.py --dereceler 100 1000 --tekrar 3 --cikti /tmp/deneme

Not: os.wait4 yalnızca macOS/Linux'ta vardır (Windows'ta çalışmaz).
"""

import argparse
import csv
import os
import platform
import py_compile
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CPP_DIR = ROOT / "cpp"
PY_DIR = ROOT / "python"
CPP_BIN = CPP_DIR / "build" / "polymul"

DEFAULT_DEGREES = [100, 1000, 10000, 100000]
LANGUAGES = ["cpp", "python"]
ALGORITHMS = ["naive", "fft"]
WARMUP_SKIP_SECONDS = 10.0


# --------------------------------------------------------------------------- yardımcılar
def maxrss_to_mb(maxrss: int) -> float:
    """ru_maxrss birimi macOS'ta bayt, Linux'ta kilobayttır."""
    if sys.platform == "darwin":
        return maxrss / (1024 * 1024)
    return maxrss / 1024


def command_for(lang: str, algorithm: str, degree: int, seed: int) -> list[str]:
    if lang == "cpp":
        return [str(CPP_BIN), algorithm, str(degree), str(seed)]
    return [sys.executable, str(PY_DIR / "main.py"), algorithm, str(degree), str(seed)]


def run_once(cmd: list[str]) -> dict:
    """Komutu ayrı bir süreçte çalıştırır; süre, CPU ve bellek bilgisini döndürür."""
    start = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out, err = proc.stdout.read(), proc.stderr.read()
    _, status, usage = os.wait4(proc.pid, 0)       # yalnızca BU sürecin kaynak kullanımı
    wall = time.perf_counter() - start
    proc.returncode = os.waitstatus_to_exitcode(status)
    if proc.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} hata verdi: {err.strip()}")

    # Program çıktısı: dil,algoritma,derece,sure_ms,checksum
    _lang, _alg, _deg, mult_ms, checksum = out.strip().split(",")
    cpu = usage.ru_utime + usage.ru_stime
    return {
        "carpma_ms": float(mult_ms),
        "duvar_ms": wall * 1000.0,
        "kullanici_cpu_s": usage.ru_utime,
        "sistem_cpu_s": usage.ru_stime,
        "cpu_yuzde": 100.0 * cpu / wall if wall > 0 else 0.0,
        "max_bellek_mb": maxrss_to_mb(usage.ru_maxrss),
        "checksum": int(checksum),
    }


def shell(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "bilinmiyor"


# --------------------------------------------------------------------------- ortam bilgisi
def environment_info() -> dict[str, str]:
    info = {
        "tarih": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "isletim_sistemi": platform.platform(),
        "mimari": platform.machine(),
        "python": f"{platform.python_implementation()} {platform.python_version()}",
        "cpp_derleyici": shell(["c++", "--version"]).splitlines()[0],
        "derleme_bayraklari": "-std=c++17 -O2 -Wall -Wextra -pedantic",
    }
    if sys.platform == "darwin":
        info["islemci"] = shell(["sysctl", "-n", "machdep.cpu.brand_string"])
        info["cekirdek_sayisi"] = shell(["sysctl", "-n", "hw.ncpu"])
        mem = shell(["sysctl", "-n", "hw.memsize"])
        info["ram"] = f"{int(mem) / 1024**3:.0f} GB" if mem.isdigit() else mem
        info["macos"] = f"{shell(['sw_vers', '-productVersion'])} ({shell(['sw_vers', '-buildVersion'])})"
    else:
        info["islemci"] = platform.processor() or "bilinmiyor"
        info["cekirdek_sayisi"] = str(os.cpu_count())
        try:
            pages, size = os.sysconf("SC_PHYS_PAGES"), os.sysconf("SC_PAGE_SIZE")
            info["ram"] = f"{pages * size / 1024**3:.0f} GB"
        except (ValueError, OSError):
            info["ram"] = "bilinmiyor"
    return info


# --------------------------------------------------------------------------- derleme süresi
def measure_compile(repeats: int) -> list[dict]:
    rows = []
    # C++: her seferinde temiz derleme (make clean + make)
    for r in range(1, repeats + 1):
        subprocess.run(["make", "-C", str(CPP_DIR), "clean"], capture_output=True, check=True)
        start = time.perf_counter()
        subprocess.run(["make", "-C", str(CPP_DIR)], capture_output=True, check=True)
        rows.append({"hedef": "cpp (make, -O2)", "tekrar": r,
                     "sure_s": time.perf_counter() - start})
    rows.append({"hedef": "cpp ikili dosya boyutu (KB)", "tekrar": "-",
                 "sure_s": CPP_BIN.stat().st_size / 1024})

    # Python: kaynak -> bayt-kodu (.pyc) derlemesi. Python bunu ilk çalıştırmada
    # otomatik yapar; burada karşılaştırma için ayrıca ölçülür.
    sources = sorted(p for p in PY_DIR.glob("*.py") if not p.name.startswith("test_"))
    with tempfile.TemporaryDirectory() as tmp:
        for r in range(1, repeats + 1):
            start = time.perf_counter()
            for src in sources:
                py_compile.compile(str(src), cfile=str(Path(tmp) / f"{src.stem}.{r}.pyc"),
                                   doraise=True)
            rows.append({"hedef": "python (py_compile)", "tekrar": r,
                         "sure_s": time.perf_counter() - start})
    return rows


# --------------------------------------------------------------------------- ana deney
def run_experiment(degrees: list[int], repeats: int, seed: int) -> list[dict]:
    rows = []
    for lang in LANGUAGES:
        for alg in ALGORITHMS:
            previous_mean_s = 0.0
            for degree in degrees:
                cmd = command_for(lang, alg, degree, seed)
                label = f"{lang:6} {alg:5} derece={degree:<7}"
                if previous_mean_s < WARMUP_SKIP_SECONDS:
                    print(f"{label} isinma...", flush=True)
                    run_once(cmd)
                else:
                    print(f"{label} isinma atlandi (onceki ort. {previous_mean_s:.0f} s)", flush=True)

                results = []
                for r in range(1, repeats + 1):
                    res = run_once(cmd)
                    results.append(res)
                    rows.append({"dil": lang, "algoritma": alg, "derece": degree, "tekrar": r, **res})
                    print(f"{label} tekrar {r}: carpma {res['carpma_ms']:.3f} ms, "
                          f"bellek {res['max_bellek_mb']:.1f} MB", flush=True)
                previous_mean_s = statistics.mean(x["duvar_ms"] for x in results) / 1000
    return rows


def summarize(raw: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = {}
    for row in raw:
        groups.setdefault((row["dil"], row["algoritma"], row["derece"]), []).append(row)

    # Aynı derecedeki tüm çalıştırmalar aynı sağlama değerini vermeli
    expected = {}
    for row in raw:
        expected.setdefault(row["derece"], row["checksum"])

    summary = []
    for (lang, alg, degree), rows in groups.items():
        mult = [r["carpma_ms"] for r in rows]
        summary.append({
            "dil": lang, "algoritma": alg, "derece": degree, "tekrar_sayisi": len(rows),
            "ort_carpma_ms": statistics.mean(mult),
            "std_carpma_ms": statistics.stdev(mult) if len(mult) > 1 else 0.0,
            "min_carpma_ms": min(mult), "max_carpma_ms": max(mult),
            "ort_duvar_ms": statistics.mean(r["duvar_ms"] for r in rows),
            "ort_cpu_yuzde": statistics.mean(r["cpu_yuzde"] for r in rows),
            "ort_max_bellek_mb": statistics.mean(r["max_bellek_mb"] for r in rows),
            "checksum": rows[0]["checksum"],
            "sonuc_dogru": all(r["checksum"] == expected[degree] for r in rows),
        })
    return summary


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in row.items()})


def main() -> int:
    parser = argparse.ArgumentParser(description="Polinom carpimi olcum deneyi")
    parser.add_argument("--dereceler", type=int, nargs="+", default=DEFAULT_DEGREES)
    parser.add_argument("--tekrar", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--cikti", type=Path, default=ROOT / "sonuclar")
    args = parser.parse_args()
    args.cikti.mkdir(parents=True, exist_ok=True)

    env = environment_info()
    with (args.cikti / "ortam.txt").open("w", encoding="utf-8") as f:
        for key, value in env.items():
            f.write(f"{key}: {value}\n")
    print("\n".join(f"{k}: {v}" for k, v in env.items()), "\n", flush=True)

    print("Derleme suresi olculuyor...", flush=True)
    write_csv(args.cikti / "derleme.csv", measure_compile(args.tekrar))  # sonunda güncel ikili kalır

    start = time.perf_counter()
    raw = run_experiment(args.dereceler, args.tekrar, args.seed)
    write_csv(args.cikti / "olcumler_ham.csv", raw)
    summary = summarize(raw)
    write_csv(args.cikti / "ozet.csv", summary)

    wrong = [s for s in summary if not s["sonuc_dogru"]]
    print(f"\nToplam deney suresi: {(time.perf_counter() - start) / 60:.1f} dk")
    print("UYARI: saglama degeri uyusmayan olcumler var!" if wrong else
          "Tum olcumlerde sonuclar (checksum) birbirini tutuyor.")
    print(f"Sonuclar: {args.cikti}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
