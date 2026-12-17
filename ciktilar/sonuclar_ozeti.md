# Avcılar Teslimat Ajanı — Deney ve Algoritma Sonuçları Özeti

- **Bölge:** Avcılar, İstanbul (14 nokta, 23 çift yönlü yol)
- **Depo:** `Avcilar_Merkez`
- **Öğrenci No (Taban Seed):** `2322120090`

## 1. Depodan 8 Adrese A* Sonuçları (Haversine h vs h=0)

| Hedef Adres | En Kısa Yol | Mesafe (km) | Açılan Düğüm (Gerçek h) | Açılan Düğüm (h=0) | Azalma (%) |
|---|---|---:|---:|---:|---:|
| Ambarli | Avcilar_Merkez -> Ambarli | 1.77 | 2 | 3 | %33.3 |
| Avcilar_Sahil | Avcilar_Merkez -> Avcilar_Sahil | 2.05 | 2 | 5 | %60.0 |
| Gumuspala | Avcilar_Merkez -> Devlet_Hastanesi -> Gumuspala | 2.83 | 3 | 7 | %57.1 |
| Cihangir | Avcilar_Merkez -> Ambarli -> Cihangir | 3.65 | 6 | 9 | %33.3 |
| Universite_Mah | Avcilar_Merkez -> Universite_Mah | 2.39 | 2 | 6 | %66.7 |
| MKP | Avcilar_Merkez -> Pelican_Mall -> MKP | 4.16 | 3 | 10 | %70.0 |
| Yesilkent | Avcilar_Merkez -> Pelican_Mall -> MKP -> Yesilkent | 8.32 | 7 | 12 | %41.7 |
| Tahtakale | Avcilar_Merkez -> Pelican_Mall -> MKP -> Firuzkoy -> Tahtakale | 14.03 | 13 | 13 | %0.0 |
| **Toplam** | - | - | **38** | **65** | **%41.5** |

## 2. Genetik Algoritma Deneyleri (10 Seed) ve Kaba Kuvvet (+10 Ek Puan)

- **Kaba Kuvvet Optimumu (40320 permütasyon):** `Avcilar_Merkez -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Gumuspala -> Avcilar_Merkez` = **42.47 km**

| Seed | pm = 0.1 En İyi (km) | pm = 0.1 Tur | pm = 0.0 En İyi (km) | pm = 0.0 Tur |
|---|---:|---|---:|---|
| 2322120090 | 42.47 | Avcilar_Merkez -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Gumuspala -> Avcilar_Merkez | 43.25 | Avcilar_Merkez -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Gumuspala -> Avcilar_Sahil -> Avcilar_Merkez |
| 2322120091 | 42.47 | Avcilar_Merkez -> Gumuspala -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Gumuspala -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Avcilar_Merkez |
| 2322120092 | 42.47 | Avcilar_Merkez -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Gumuspala -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Gumuspala -> Avcilar_Merkez |
| 2322120093 | 42.47 | Avcilar_Merkez -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Gumuspala -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Gumuspala -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Avcilar_Merkez |
| 2322120094 | 42.47 | Avcilar_Merkez -> Gumuspala -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Gumuspala -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Avcilar_Merkez |
| 2322120095 | 42.47 | Avcilar_Merkez -> Gumuspala -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Gumuspala -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Avcilar_Merkez |
| 2322120096 | 42.47 | Avcilar_Merkez -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Gumuspala -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Gumuspala -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Avcilar_Merkez |
| 2322120097 | 42.47 | Avcilar_Merkez -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Gumuspala -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Gumuspala -> Avcilar_Merkez |
| 2322120098 | 42.47 | Avcilar_Merkez -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Gumuspala -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Gumuspala -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Avcilar_Merkez |
| 2322120099 | 42.47 | Avcilar_Merkez -> Avcilar_Sahil -> Ambarli -> Cihangir -> MKP -> Yesilkent -> Tahtakale -> Universite_Mah -> Gumuspala -> Avcilar_Merkez | 42.47 | Avcilar_Merkez -> Gumuspala -> Universite_Mah -> Tahtakale -> Yesilkent -> MKP -> Cihangir -> Ambarli -> Avcilar_Sahil -> Avcilar_Merkez |

### Özet Karşılaştırma

| Ayar | En İyi (km) | Ortalama (km) | En Kötü (km) | Optimuma Ulaşma (10 üzerinden) |
|---|---:|---:|---:|---:|
| Mutasyonlu (pm = 0.1) | 42.47 | 42.47 | 42.47 | 10 / 10 |
| Mutasyonsuz (pm = 0.0) | 42.47 | 42.55 | 43.25 | 9 / 10 |
