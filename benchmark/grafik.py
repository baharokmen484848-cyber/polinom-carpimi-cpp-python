"""Ölçüm sonuçlarından (sonuclar/ozet.csv) grafik ve tablo üretir.

Çıktılar (sonuclar/ klasörüne):
  sure_karsilastirma.png  - derece / çarpma süresi (log-log), 4 seri
  bellek.png              - derece / en yüksek bellek kullanımı
  hiz_orani.png           - C++'ın Python'a göre kaç kat hızlı olduğu
  tablolar.md             - rapora aktarılacak özet tablolar

Gereksinim: matplotlib   (pip install matplotlib)
Kullanım:   python3 benchmark/grafik.py [--cikti sonuclar]
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # ekran olmadan dosyaya çiz
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

SERIES = [  # (dil, algoritma, etiket, renk, çizgi)
    ("cpp", "naive", "C++ klasik", "#1f4e9c", "-"),
    ("cpp", "fft", "C++ FFT", "#1f4e9c", "--"),
    ("python", "naive", "Python klasik", "#d9822b", "-"),
    ("python", "fft", "Python FFT", "#d9822b", "--"),
]


def load(path: Path) -> dict[tuple[str, str], list[dict]]:
    data: dict[tuple[str, str], list[dict]] = {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for key in ("ort_carpma_ms", "std_carpma_ms", "ort_duvar_ms",
                        "ort_cpu_yuzde", "ort_max_bellek_mb"):
                row[key] = float(row[key])
            row["derece"] = int(row["derece"])
            data.setdefault((row["dil"], row["algoritma"]), []).append(row)
    for rows in data.values():
        rows.sort(key=lambda r: r["derece"])
    return data


def style(ax, title: str, ylabel: str, log_y: bool = True) -> None:
    ax.set_xscale("log")
    if log_y:
        ax.set_yscale("log")
    ax.set_title(title)
    ax.set_xlabel("Polinom derecesi (n)")
    ax.set_ylabel(ylabel)
    ax.grid(True, which="major", alpha=0.35)
    ax.grid(True, which="minor", alpha=0.12)
    ax.legend()


def plot_time(data, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for lang, alg, label, color, ls in SERIES:
        rows = data.get((lang, alg), [])
        if rows:
            ax.errorbar([r["derece"] for r in rows], [r["ort_carpma_ms"] for r in rows],
                        yerr=[r["std_carpma_ms"] for r in rows], label=label, color=color,
                        linestyle=ls, marker="o", capsize=3)
    style(ax, "Çarpma süresi (3 ölçüm ortalaması)", "Süre (ms, log ölçek)")
    fig.tight_layout()
    fig.savefig(out / "sure_karsilastirma.png", dpi=200)
    plt.close(fig)


def plot_memory(data, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for lang, alg, label, color, ls in SERIES:
        rows = data.get((lang, alg), [])
        if rows:
            ax.plot([r["derece"] for r in rows], [r["ort_max_bellek_mb"] for r in rows],
                    label=label, color=color, linestyle=ls, marker="o")
    style(ax, "En yüksek bellek kullanımı (max RSS)", "Bellek (MB)", log_y=False)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.08)
    fig.tight_layout()
    fig.savefig(out / "bellek.png", dpi=200)
    plt.close(fig)


def plot_ratio(data, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for alg, label, ls in (("naive", "Klasik", "-"), ("fft", "FFT", "--")):
        cpp = {r["derece"]: r for r in data.get(("cpp", alg), [])}
        py = {r["derece"]: r for r in data.get(("python", alg), [])}
        degrees = sorted(set(cpp) & set(py))
        if degrees:
            ratio = [py[d]["ort_carpma_ms"] / cpp[d]["ort_carpma_ms"] for d in degrees]
            ax.plot(degrees, ratio, label=label, color="#444444", linestyle=ls, marker="o")
            for d, r in zip(degrees, ratio):
                ax.annotate(f"{r:.0f}x", (d, r), textcoords="offset points", xytext=(0, 7),
                            ha="center", fontsize=9)
    style(ax, "C++'ın Python'a göre hız oranı (Python süresi / C++ süresi)", "Kat", log_y=False)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.08)
    fig.tight_layout()
    fig.savefig(out / "hiz_orani.png", dpi=200)
    plt.close(fig)


def fmt(x: float) -> str:
    """Türkçe sayı biçimi: binlik ayırıcı nokta, ondalık virgül."""
    if x >= 100:
        s = f"{x:,.0f}"
    elif x >= 1:
        s = f"{x:,.2f}"
    else:
        s = f"{x:.4f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def write_tables(data, out: Path) -> None:
    degrees = sorted({r["derece"] for rows in data.values() for r in rows})
    lines = []

    def table(title: str, key: str, unit: str) -> None:
        lines.append(f"### {title}\n")
        lines.append("| Derece | " + " | ".join(s[2] for s in SERIES) + " |")
        lines.append("|---" * (len(SERIES) + 1) + "|")
        for d in degrees:
            cells = []
            for lang, alg, *_ in SERIES:
                row = next((r for r in data.get((lang, alg), []) if r["derece"] == d), None)
                cells.append(fmt(row[key]) if row else "-")
            lines.append(f"| {d:,}".replace(",", ".") + " | " + " | ".join(cells) + " |")
        lines.append(f"\n_Birim: {unit}_\n")

    table("Ortalama çarpma süresi", "ort_carpma_ms", "ms")
    table("Çarpma süresinin standart sapması", "std_carpma_ms", "ms")
    table("Ortalama toplam (duvar) süre — süreç açılışı dahil", "ort_duvar_ms", "ms")
    table("Ortalama en yüksek bellek kullanımı", "ort_max_bellek_mb", "MB")
    table("Ortalama CPU kullanımı", "ort_cpu_yuzde", "%")
    (out / "tablolar.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cikti", type=Path, default=ROOT / "sonuclar")
    args = parser.parse_args()
    data = load(args.cikti / "ozet.csv")
    plot_time(data, args.cikti)
    plot_memory(data, args.cikti)
    plot_ratio(data, args.cikti)
    write_tables(data, args.cikti)
    print(f"Grafikler ve tablolar yazildi: {args.cikti}")


if __name__ == "__main__":
    main()
