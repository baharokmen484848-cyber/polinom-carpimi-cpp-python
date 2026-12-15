# Polinom Çarpımı: Klasik O(n²) ve FFT O(n log n) — C++ ve Python Karşılaştırması

MTM 4661 Nesneye Yönelik İleri Programlama – Araştırma Ödevi (2026 Güz)

## Amaç
Polinom çarpımını klasik (O(n²)) ve FFT tabanlı (O(n log n)) algoritmalarla, hem C++ hem Python'da nesne yönelimli olarak gerçekleyip çalışma süresi, bellek kullanımı ve ölçeklenebilirlik açısından karşılaştırmak.
Test dereceleri: 100, 1.000, 10.000, 100.000.

## Grup
| Üye | Sorumluluk |
|---|---|
| (isim) | C++ gerçekleme |
| (isim) | Python gerçekleme |
| (isim) | Ölçüm deneyi |
| (isim) | Rapor |

## Klasör yapısı
- `cpp/` – C++ kodları (Polynomial, soyut Multiplier, klasik ve FFT çarpıcılar, testler, Makefile)
- `python/` – Python kodları (aynı sınıf yapısı, testler)
- `benchmark/` – ölçüm, doğrulama ve grafik betikleri
- `sonuclar/` – ölçüm sonuçları (CSV), grafikler ve tablolar
- `rapor/` – rapor dosyaları

## Tasarım
İki dilde de aynı sınıf yapısı kullanılır (Strateji deseni): `Multiplier` soyut sınıfından türeyen `NaiveMultiplier` (klasik) ve `FFTMultiplier` (iteratif Cooley-Tukey FFT). `Polynomial` katsayıları tutar, `PolynomialGenerator` aynı tohumdan iki dilde birebir aynı polinomları üretir.

## Derleme ve çalıştırma

Gereksinimler: C++17 derleyicisi (g++ veya clang++) ve `make`, Python 3.10 veya üstü. Grafikler için ayrıca `matplotlib`.

```
# C++: derleme, test ve çalıştırma  (cpp/ klasöründen)
make                        # build/polymul üretir
make test                   # testleri derler ve çalıştırır
./build/polymul <naive|fft> <derece> [seed]
./build/polymul fft 1000 42

# Python  (python/ klasöründen)
python3 -m unittest test_polynomial       # testler
python3 main.py <naive|fft> <derece> [seed]
python3 main.py fft 1000 42
```

Her iki program tek satır yazdırır: `dil,algoritma,derece,çarpma_süresi_ms,sağlama_değeri`. Aynı derece ve tohum için dört kombinasyonun sağlama değeri aynı olmalıdır.

### Ölçüm deneyi (depo kök klasöründen)
```
python3 benchmark/benchmark.py        # tüm ölçümler (3 tekrar), sonuclar/ klasörüne yazar
python3 benchmark/grafik.py           # grafik ve tabloları üretir  (matplotlib gerekir)
python3 benchmark/dogrulama.py        # sonuçların doğruluğunu ve teoriyle uyumu denetler
```
Not: Python klasik yöntem derece 100.000'de yaklaşık 8 dakika sürer; tüm ölçüm deneyi bu yüzden uzundur.

**Platform notu:** `benchmark.py` süreç başına bellek ve CPU ölçümü için `os.wait4` kullandığı için yalnızca **macOS ve Linux**'ta çalışır, Windows'ta çalışmaz. C++ ve Python programlarının kendisi Windows'ta da çalışır (C++ için MinGW veya WSL gerekir). Ölçüm sonuçları `sonuclar/` klasöründe hazırdır, yeniden ölçüm gerekmez.

## Ortam bilgisi (ölçümlerin yapıldığı makine)
Tüm ölçümler aynı makinede yapılmıştır (ayrıntı: `sonuclar/ortam.txt`).

| | |
|---|---|
| İşlemci | Apple M1 (8 çekirdek) |
| RAM | 16 GB |
| İşletim sistemi | macOS 27.0.1, arm64 |
| C++ derleyici | Apple clang 21.0.0, `-std=c++17 -O2 -Wall -Wextra -pedantic` |
| Python | CPython 3.14.7 |

## Sonuçlar
Özet tablolar `sonuclar/tablolar.md`, grafikler `sonuclar/*.png`, ham ölçümler `sonuclar/olcumler_ham.csv` dosyalarındadır.
