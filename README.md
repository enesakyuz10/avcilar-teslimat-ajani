# Kendi Haritanda Teslimat Ajanı — Avcılar, İstanbul

**Yapay Zeka Dönem Projesi**  
**Öğrenci:** Muhammed Enes Akyüz (`2322120090`)  
**Bölge:** Avcılar, İstanbul (**14 nokta**, **23 çift yönlü yol**)

Bu proje, İstanbul **Avcılar** ilçesinin gerçek koordinatları ve sürüş mesafeleri üzerinde iki temel görevi çözen Python 3 tabanlı bir teslimat ajanını içerir:
1. **En Kısa Yol (A\*):** Haversine kuş uçuşu sezgisel fonksiyonu ile depodan (`Avcilar_Merkez`) 8 teslimat adresine en kısa sürüş rotasını bulmak ve $h = 0$ (Düşük Maliyetli Arama / UCS) ile karşılaştırmak.
2. **8 Adreslik Teslimat Turu (Genetik Algoritma + Kaba Kuvvet):** Depo ve 8 adres arasındaki 36 nokta çiftinin A\* mesafesi üzerinde permütasyon kodlamalı Genetik Algoritma ile en kısa kapalı turu bulmak; 10 farklı seed (`2322120090–2322120099`) için mutasyonlu ($p_m = 0{,}1$) ve mutasyonsuz ($p_m = 0{,}0$) deneyleri kaba kuvvet ($8! = 40\,320$) kesin optimumuyla karşılaştırmak.

---

## Özet Sonuçlar

| Metrik | Sonuç |
|---|---|
| **Örnekşehir A\* Doğrulaması (`S → G`)** | `S-B-D-F-G` (`17 km`) — gerçek $h$: **5 düğüm** (`S B D F G`), $h=0$: **8 düğüm** (`S A B C D E F G`) |
| **Örnekşehir Teslimat Turu** | `35 km` (`S-A-G-F-B-S` / `S-B-F-G-A-S`) |
| **Avcılar A\* Açılan Düğüm (8 Adres Toplam)** | Gerçek $h$: **38 düğüm** vs $h=0$: **65 düğüm** (**-%41,5 azalma**) |
| **Avcılar Kesin Optimum Tur (Kaba Kuvvet, $8!$)** | **`42,47 km`** |
| **GA ($p_m = 0{,}1$, 10 Seed)** | En iyi: `42,47 km` · Ortalama: `42,47 km` · Optimum: **10 / 10 (%100)** |
| **GA ($p_m = 0{,}0$, 10 Seed)** | En iyi: `42,47 km` · Ortalama: `42,55 km` · Optimum: **9 / 10 (%90)** (`seed=2322120090`: `43,25 km`) |

### Avcılar Yol Ağı ve Optimum Teslimat Turu (42,47 km)

![Avcılar Yol Ağı ve Optimum Teslimat Turu](ciktilar/harita_ve_tur.png)

### A\* Düğüm Karşılaştırması ve GA Yakınsama Grafikleri

![A* Açılan Düğüm Karşılaştırması](ciktilar/dugum_karsilastirma.png)
![GA Yakınsama Grafiği](ciktilar/nesil_grafigi.png)
![Mutasyonun Etkisi](ciktilar/mutasyon_karsilastirma.png)

---

## Dosya Yapısı

- `teslimat_ajani.ipynb` — Örnekşehir doğrulaması ve Avcılar deneylerinin tamamını içeren Google Colab defteri
- `teslimat_ajani.py` — Çekirdek algoritmalar (`haversine`, `a_yildiz`, `mesafe_matrisi_olustur`, `genetik_algoritma`, `kaba_kuvvet_optimum`, `deney_calistir`)
- `orneksehir_testi.py` — Örnekşehir doğrulama testi
- `proje_calistir.py` — Avcılar haritası üzerinde tüm deneyleri çalıştıran ve grafikleri üreten betik
- `noktalar.csv` — 14 nokta (`ad, enlem, boylam`)
- `yollar.csv` — 23 çift yönlü yol (`a, b, km`)
- `ajan_tanimi.md` — PEAS tablosu, 6 ortam özelliği, ajan türü ve problem formülasyonu
- `ciktilar/` — Üretilen PNG grafikler, `sonuclar_ozeti.md` ve `sonuclar.json`

## Çalıştırma

```bash
# 1) Örnekşehir doğrulaması
python orneksehir_testi.py

# 2) Avcılar deneyleri ve grafik üretimi
python proje_calistir.py \
  --noktalar noktalar.csv \
  --yollar yollar.csv \
  --depo Avcilar_Merkez \
  --adresler Ambarli Avcilar_Sahil Gumuspala Cihangir Universite_Mah MKP Yesilkent Tahtakale \
  --ogrenci-no 2322120090 \
  --cikti-klasor ciktilar
```
