# Polinom Çarpımı: Klasik O(n²) ve FFT O(n log n) — C++ ve Python Karşılaştırması

MTM 4661 Nesneye Yönelik İleri Programlama – Araştırma Ödevi (2026 Güz)

## Özet
Bu çalışmada klasik ve FFT tabanlı polinom çarpımı, C++ ve Python dillerinde aynı nesne yönelimli tasarımla karşılaştırılmıştır. Dört farklı polinom derecesinde (100, 1.000, 10.000, 100.000) üç tekrarlı toplam 48 ölçüm yapılmıştır. Aynı algoritmada C++, Python'dan 44–145 kat hızlı bulunmuştur. Derece 100.000'de Python FFT (1,273 s), C++ klasik yöntemden (3,186 s) daha hızlıdır. Dört gerçeklemenin 200.001 sonuç katsayısı birebir eşleşmiştir.

**Rapor:** [`rapor/taslaklar/MTM4661_Polinom_Carpimi_Guncel_Rapor.docx`](rapor/taslaklar/MTM4661_Polinom_Carpimi_Guncel_Rapor.docx)

## Grup üyeleri ve görev dağılımı
| Üye | Sorumluluk |
|---|---|
| Hatice Karakuş | C++ gerçeklemesi (`cpp/`): Polynomial, Multiplier, NaiveMultiplier, FFTMultiplier, PolynomialGenerator sınıfları, testler ve Makefile |
| Bahar Ökmen | Python gerçeklemesi (`python/`): aynı sınıf yapısı ve unittest testleri |
| Hakan Karanlık | Ölçüm deneyi (`benchmark/`, `sonuclar/`): ölçüm, doğrulama ve grafik betikleri, ölçümlerin yapılması |
| Rana Girgin | Rapor: bölümlerin yazımı, literatür taraması, tablo ve şekillerin hazırlanması |

## Klasör yapısı
- `cpp/` – C++ kodları (Polynomial, soyut Multiplier, klasik ve FFT çarpıcılar, testler, Makefile)
- `python/` – Python kodları (aynı sınıf yapısı, testler)
- `benchmark/` – ölçüm, doğrulama ve grafik betikleri
- `sonuclar/` – ölçüm sonuçları (CSV), grafikler, tablolar, ortam bilgisi ve doğrulama çıktısı
- `rapor/` – rapor dosyaları (`taslaklar/` altında Bölüm 1–2 taslağı ve güncel rapor)

## Tasarım
İki dilde de aynı sınıf yapısı kullanılır (Strateji deseni): `Multiplier` soyut sınıfından türeyen `NaiveMultiplier` (klasik) ve `FFTMultiplier` (iteratif Cooley-Tukey FFT). `Polynomial` katsayıları tutar, `PolynomialGenerator` aynı tohumdan iki dilde birebir aynı polinomları üretir.

| Özellik | C++ | Python |
|---|---|---|
| Soyut sınıf | Saf sanal fonksiyon (`= 0`), derleme anında denetim | `abc.ABC` + `@abstractmethod`, çalışma anında `TypeError` |
| Çok biçimlilik | `virtual` / `override`, işaretçi ya da referans üzerinden | Tüm metotlar dinamik bağlanır |
| Nesnenin yaşam süresi | RAII, `std::unique_ptr` | Referans sayımı + çöp toplayıcı |
| Tamsayı | Sabit genişlik (`int64_t`), taşabilir | Sınırsız; her değer bir nesne |
| Çalıştırma | Makine koduna derlenir | Bayt koduna derlenir ve yorumlanır |

## Derleme ve çalıştırma

Gereksinimler: C++17 derleyicisi (g++ veya clang++) ve `make`, Python 3.10 veya üstü. Grafikler için ayrıca `matplotlib`.

```
# C++: derleme, test ve çalıştırma  (cpp/ klasöründen)
make                        # build/polymul üretir
make test                   # testleri derler ve çalıştırır (22 denetim)
./build/polymul <naive|fft> <derece> [seed]
./build/polymul fft 1000 42

# Python  (python/ klasöründen)
python3 -m unittest test_polynomial       # testler (10 test)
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
Her ölçüm ayrı bir süreçte çalışır: önce sonuca katılmayan bir ısınma çalıştırması, ardından 3 ölçüm yapılır ve ortalaması alınır. Çarpma süresi yalnızca `multiply()` çağrısını kapsar; bellek (max RSS) ve CPU kullanımı süreç dışından `os.wait4` ile okunur.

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

### Ortalama çarpma süresi (ms, 3 ölçüm)
| Derece | C++ klasik | C++ FFT | Python klasik | Python FFT |
|---|---:|---:|---:|---:|
| 100 | 0,0046 | 0,0133 | 0,494 | 0,591 |
| 1.000 | 0,384 | 0,0901 | 46,4 | 6,31 |
| 10.000 | 31,8 | 1,85 | 4.470 | 129 |
| 100.000 | 3.186 | 18,08 | 462.450 | 1.273 |

### En yüksek bellek kullanımı (MB)
| Derece | C++ klasik | C++ FFT | Python klasik | Python FFT |
|---|---:|---:|---:|---:|
| 100 | 1,58 | 1,58 | 15,86 | 15,93 |
| 100.000 | 4,66 | 13,16 | 27,80 | 49,80 |

![Çarpma süresi](sonuclar/sure_karsilastirma.png)

### Öne çıkan bulgular
- **Dil farkı:** Aynı algoritmada C++, Python'dan klasik yöntemde 107–145 kat, FFT'de 44–70 kat hızlıdır.
- **Algoritma farkı daha büyük:** Derece 100.000'de FFT, klasik yönteme göre C++'ta 176 kat, Python'da 363 kat hızlıdır. Python FFT, yaklaşık derece 40.000'den itibaren C++ klasik yöntemden hızlıdır.
- **Klasik/FFT eşiği:** FFT, C++'ta yaklaşık derece 264'ten, Python'da yaklaşık derece 121'den itibaren klasik yöntemden hızlıdır.
- **Ölçeklenme:** Derece 10.000 → 100.000 geçişinde süre klasik yöntemde ~100 kat, FFT'de ~10 kat artmıştır; teoriyle (O(n²), O(n log n)) uyumludur.
- **Bellek:** Taban bellek C++'ta ~1,6 MB, Python'da ~15,9 MB'tır. FFT dizilerinde eleman başına bellek C++'ta 16 bayt, Python'da 40 bayttır.
- **Derleme:** C++ tam derleme ~1,48 s; Python bayt kodu üretimi ~2,5 ms.
- **Doğruluk:** Tüm ölçümlerde sağlama değerleri tutmuş, derece 100.000'de 200.001 katsayının tamamı dört gerçeklemede birebir aynı çıkmıştır.

Özet tablolar `sonuclar/tablolar.md`, grafikler `sonuclar/*.png`, ham ölçümler `sonuclar/olcumler_ham.csv`, doğrulama çıktısı `sonuclar/dogrulama.txt` dosyalarındadır.

## Yapay zekâ kullanımı
Raporun 3–8. bölümlerinin ilk taslağında Claude (Anthropic), depodaki kodlar ve ölçüm sonuçlarının açıklanması ve rapor metninin oluşturulması amacıyla kullanılmıştır. ChatGPT (OpenAI), son raporun ödev yönergesi ve alternatif raporla karşılaştırılması, özetin hazırlanması, teknik ifadelerin düzeltilmesi ve eksik açıklamaların tamamlanması amacıyla kullanılmıştır. Son düzenlemede yeni deney yapılmamış, mevcut ölçüm değerleri korunmuştur.
