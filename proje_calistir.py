"""
Gerçek bölge haritası (noktalar.csv ve yollar.csv) için tam proje çalıştırıcısı:
1. CSV dosyalarını okur ve graf bağlantılılığını doğrular.
2. Depodan 8 teslimat adresine A* algoritmasını gerçek h (Haversine) ve h=0 ile çalıştırır.
3. Depo + 8 adres arasındaki 36 nokta çifti mesafesini A* ile hesaplar.
4. Genetik Algoritmayı 10 seed (ogrenci_no + i) için pm=0.1 ve pm=0.0 ile çalıştırır.
5. Ek puan (+10): 8! = 40.320 sıralamayı kaba kuvvetle tarayıp GA başarı oranını hesaplar.
6. Rapor ve sunum için grafikleri (PNG), özet Markdown tablosunu ve JSON verisini üretir.
"""

import argparse
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from teslimat_ajani import (
    a_yildiz,
    csv_oku,
    deney_calistir,
    detayli_rota_birlestir,
    mesafe_matrisi_olustur,
)

# Etiket çakışmalarını önlemek için Avcılar harita etiket ofsetleri (dx, dy)
ETIKET_OFSET = {
    "Avcilar_Merkez": (-108, -14),
    "Ambarli": (-78, -8),
    "Avcilar_Sahil": (8, -12),
    "Denizkoskler": (8, -10),
    "Gumuspala": (10, -4),
    "Devlet_Hastanesi": (-24, 15),
    "Cihangir": (-74, -4),
    "Pelican_Mall": (-34, 13),
    "Universite_Mah": (10, 6),
    "MKP": (-56, 4),
    "Firuzkoy": (10, 2),
    "Yesilkent": (-82, 4),
    "Tahtakale": (10, 4),
    "Ispartakule": (10, 2),
}


def a_yildiz_karsilastirma_ciz(sonuclar, cikti_yolu: str) -> None:
    """Depodan 8 adrese gerçek h ile h=0 açılan düğüm sayılarını çubuk grafik olarak çizer."""
    adresler = [s["hedef"] for s in sonuclar]
    dugum_h = [s["acilan_h"] for s in sonuclar]
    dugum_0 = [s["acilan_0"] for s in sonuclar]

    x = list(range(len(adresler)))
    genislik = 0.36

    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    b1 = ax.bar([i - genislik / 2 for i in x], dugum_h, genislik, label="A* (Haversine h)", color="#1d4ed8")
    b2 = ax.bar([i + genislik / 2 for i in x], dugum_0, genislik, label="A* (h = 0 / Düşük Maliyetli)", color="#94a3b8")

    for bar in b1:
        h_val = bar.get_height()
        ax.annotate(f"{int(h_val)}", (bar.get_x() + bar.get_width() / 2, h_val),
                    ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1e3a8a", xytext=(0, 3), textcoords="offset points")
    for bar in b2:
        h_val = bar.get_height()
        ax.annotate(f"{int(h_val)}", (bar.get_x() + bar.get_width() / 2, h_val),
                    ha="center", va="bottom", fontsize=9, color="#475569", xytext=(0, 3), textcoords="offset points")

    ax.set_xlabel("Teslimat Adresi", fontsize=10, fontweight="bold")
    ax.set_ylabel("Açılan Düğüm Sayısı", fontsize=10, fontweight="bold")
    ax.set_title("Depodan (Avcılar Merkez) 8 Adrese A* Açılan Düğüm Sayısı Karşılaştırması", fontsize=11.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(adresler, rotation=18, ha="right", fontsize=9.5)
    ax.set_ylim(0, max(dugum_0) + 2.5)
    ax.legend(frameon=True)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(cikti_yolu, dpi=220)
    plt.close(fig)


def nesil_grafigi_ciz(calistirma_sonucu, seed: int, opt_uzunluk: float, cikti_yolu: str) -> None:
    """Bir çalıştırma için nesle göre en iyi ve ortalama tur uzunluğu grafiğini çizer."""
    nesiller = list(range(1, len(calistirma_sonucu["nesil_en_iyi"]) + 1))

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.plot(nesiller, calistirma_sonucu["nesil_en_iyi"], label="Neslin En İyisi (km)", color="#15803d", linewidth=2.3)
    ax.plot(nesiller, calistirma_sonucu["nesil_ortalama"], label="Popülasyon Ortalaması (km)", color="#ea580c", linewidth=1.8, linestyle="--")
    ax.axhline(opt_uzunluk, color="#1d4ed8", linestyle=":", linewidth=1.4, label=f"Kaba Kuvvet Optimumu ({opt_uzunluk:.2f} km)")

    ax.set_xlabel("Nesil", fontsize=10, fontweight="bold")
    ax.set_ylabel("Tur Uzunluğu (km)", fontsize=10, fontweight="bold")
    ax.set_title(f"Genetik Algoritma Yakınsama Grafiği (seed={seed}, pm=0.1, pc=0.9)", fontsize=11.5, fontweight="bold")
    ax.legend(frameon=True)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(cikti_yolu, dpi=220)
    plt.close(fig)


def mutasyon_karsilastirma_ciz(res_m, res_0, seed: int, opt_uzunluk: float, cikti_yolu: str) -> None:
    """Aynı seed için pm=0.1 ile pm=0.0 yakınsama eğrilerini karşılaştırır."""
    nesiller = list(range(1, len(res_m["nesil_en_iyi"]) + 1))

    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.plot(nesiller, res_m["nesil_en_iyi"], label=f"pm = 0.1 En İyi (Son: {res_m['en_iyi_uzunluk']:.2f} km)", color="#15803d", linewidth=2.3)
    ax.plot(nesiller, res_0["nesil_en_iyi"], label=f"pm = 0.0 En İyi (Son: {res_0['en_iyi_uzunluk']:.2f} km)", color="#dc2626", linewidth=2.2, linestyle="-.")
    ax.axhline(opt_uzunluk, color="#1d4ed8", linestyle=":", linewidth=1.4, label=f"Gerçek Optimum ({opt_uzunluk:.2f} km)")

    ax.set_xlabel("Nesil", fontsize=10, fontweight="bold")
    ax.set_ylabel("En İyi Tur Uzunluğu (km)", fontsize=10, fontweight="bold")
    ax.set_title(f"Mutasyonun Etkisi: pm=0.1 ve pm=0.0 Karşılaştırması (seed={seed})", fontsize=11.5, fontweight="bold")
    ax.legend(frameon=True)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(cikti_yolu, dpi=220)
    plt.close(fig)


def harita_ve_tur_ciz(
    koordinatlar,
    graf,
    depo: str,
    adresler,
    en_iyi_tur,
    en_iyi_km: float,
    yollar,
    cikti_yolu: str,
) -> None:
    """Bölgedeki tüm yolları, noktaları ve GA'nın bulduğu en iyi teslimat turunu çizer."""
    fig, ax = plt.subplots(figsize=(9.5, 8.2))

    # Tüm yolları gri çiz ve mesafeleri küçük etiketle göster
    cizilen = set()
    for a, komsular in graf.items():
        lat_a, lon_a = koordinatlar[a]
        for b, km in komsular:
            kenar = tuple(sorted((a, b)))
            if kenar in cizilen:
                continue
            cizilen.add(kenar)
            lat_b, lon_b = koordinatlar[b]
            ax.plot([lon_a, lon_b], [lat_a, lat_b], color="#cbd5e1", linewidth=1.6, zorder=1)
            mid_lon, mid_lat = (lon_a + lon_b) / 2.0, (lat_a + lat_b) / 2.0
            ax.text(mid_lon, mid_lat, f"{km:.2f}", fontsize=7, color="#64748b", ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.75), zorder=2)

    # En iyi turun geçtiği tam yol (yön oklarıyla)
    tam_rota = detayli_rota_birlestir(en_iyi_tur, yollar)
    for i in range(len(tam_rota) - 1):
        u, v = tam_rota[i], tam_rota[i + 1]
        lat_u, lon_u = koordinatlar[u]
        lat_v, lon_v = koordinatlar[v]
        ax.plot([lon_u, lon_v], [lat_u, lat_v], color="#2563eb", linewidth=2.8, alpha=0.82, zorder=3)

    # Teslimat sırası numaraları (1..8)
    sira_no = {adr: idx + 1 for idx, adr in enumerate(en_iyi_tur[1:-1])}

    adres_set = set(adresler)
    eklenen_etiket = set()
    for ad, (lat, lon) in koordinatlar.items():
        if ad == depo:
            lbl = "Depo (Başlangıç/Bitiş)" if "depo" not in eklenen_etiket else ""
            eklenen_etiket.add("depo")
            ax.scatter(lon, lat, color="#dc2626", s=180, marker="s", edgecolors="white", linewidth=1.5, zorder=6, label=lbl)
            yazi = f"{ad} (DEPO)"
        elif ad in adres_set:
            lbl = "Teslimat Adresi (1–8)" if "adres" not in eklenen_etiket else ""
            eklenen_etiket.add("adres")
            ax.scatter(lon, lat, color="#16a34a", s=130, marker="o", edgecolors="white", linewidth=1.5, zorder=5, label=lbl)
            yazi = f"[{sira_no[ad]}] {ad}"
        else:
            lbl = "Ara Kavşak" if "ara" not in eklenen_etiket else ""
            eklenen_etiket.add("ara")
            ax.scatter(lon, lat, color="#64748b", s=85, marker="^", edgecolors="white", linewidth=1.2, zorder=4, label=lbl)
            yazi = ad

        dx, dy = ETIKET_OFSET.get(ad, (7, 5))
        ax.annotate(
            yazi,
            (lon, lat),
            textcoords="offset points",
            xytext=(dx, dy),
            fontsize=8.3,
            fontweight="bold" if (ad == depo or ad in adres_set) else "normal",
            color="#0f172a" if (ad == depo or ad in adres_set) else "#475569",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#e2e8f0", alpha=0.88),
            zorder=7,
        )

    ax.set_xlabel("Boylam (Derece)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Enlem (Derece)", fontsize=10, fontweight="bold")
    ax.set_title(f"Avcılar Yol Ağı (14 Nokta, 23 Yol) ve Optimum Teslimat Turu ({en_iyi_km:.2f} km)", fontsize=11.5, fontweight="bold")

    # Kenar boşluğu ekleyerek etiket kesilmesini önle
    lon_vals = [v[1] for v in koordinatlar.values()]
    lat_vals = [v[0] for v in koordinatlar.values()]
    ax.set_xlim(min(lon_vals) - 0.014, max(lon_vals) + 0.015)
    ax.set_ylim(min(lat_vals) - 0.008, max(lat_vals) + 0.009)

    ax.legend(loc="lower left", frameon=True, fontsize=9)
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(cikti_yolu, dpi=220)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Kendi Haritanda Teslimat Ajanı Çalıştırıcısı")
    parser.add_argument("--noktalar", default="noktalar.csv", help="noktalar.csv yolu")
    parser.add_argument("--yollar", default="yollar.csv", help="yollar.csv yolu")
    parser.add_argument("--depo", required=True, help="Depo noktasının adı")
    parser.add_argument("--adresler", nargs=8, required=True, help="8 teslimat adresinin adları")
    parser.add_argument("--ogrenci-no", type=int, required=True, help="Seed için öğrenci numarası")
    parser.add_argument("--cikti-klasor", default="ciktilar", help="Grafik ve özet çıktı klasörü")
    args = parser.parse_args()

    os.makedirs(args.cikti_klasor, exist_ok=True)
    koordinatlar, graf = csv_oku(args.noktalar, args.yollar)

    if args.depo not in graf:
        raise ValueError(f"Depo ({args.depo}) noktalar.csv içinde bulunamadı.")
    for adr in args.adresler:
        if adr not in graf:
            raise ValueError(f"Adres ({adr}) noktalar.csv içinde bulunamadı.")

    # 1. Depodan 8 adrese A* (gerçek h vs h=0)
    a_sonuclari = []
    for adr in args.adresler:
        yol_h, km_h, acilan_h = a_yildiz(graf, args.depo, adr, koordinatlar=koordinatlar)
        yol_0, km_0, acilan_0 = a_yildiz(graf, args.depo, adr, sifir_sezgisel=True)
        assert abs(km_h - km_0) < 1e-6, f"Kabul edilebilirlik ihlali: {adr} ({km_h} vs {km_0})"
        a_sonuclari.append(
            {
                "hedef": adr,
                "yol_h": yol_h,
                "km_h": round(km_h, 2),
                "acilan_h": len(acilan_h),
                "acilan_h_sira": acilan_h,
                "acilan_0": len(acilan_0),
                "acilan_0_sira": acilan_0,
            }
        )

    # 2. 36 nokta çifti için A* mesafe matrisi
    secili_noktalar = [args.depo] + list(args.adresler)
    mesafeler, yollar = mesafe_matrisi_olustur(graf, secili_noktalar, koordinatlar=koordinatlar)

    # 3. 10 seed GA deneyleri (pm=0.1 ve pm=0.0) + Kaba kuvvet (8!)
    deney = deney_calistir(
        depo=args.depo,
        adresler=args.adresler,
        mesafeler=mesafeler,
        ogrenci_no=args.ogrenci_no,
    )

    # Grafikler
    a_yildiz_karsilastirma_ciz(a_sonuclari, os.path.join(args.cikti_klasor, "dugum_karsilastirma.png"))
    ilk_m = deney["mutasyonlu"][0]
    ilk_0 = deney["mutasyonsuz"][0]
    nesil_grafigi_ciz(ilk_m, ilk_m["seed"], deney["optimum_uzunluk"], os.path.join(args.cikti_klasor, "nesil_grafigi.png"))
    mutasyon_karsilastirma_ciz(ilk_m, ilk_0, ilk_m["seed"], deney["optimum_uzunluk"], os.path.join(args.cikti_klasor, "mutasyon_karsilastirma.png"))

    en_iyi_run = min(deney["mutasyonlu"], key=lambda s: s["en_iyi_uzunluk"])
    harita_ve_tur_ciz(
        koordinatlar,
        graf,
        args.depo,
        args.adresler,
        en_iyi_run["en_iyi_tur"],
        en_iyi_run["en_iyi_uzunluk"],
        yollar,
        os.path.join(args.cikti_klasor, "harita_ve_tur.png"),
    )

    # JSON export (rapor ve sunum üretimi için kesin kaynak)
    json_veri = {
        "depo": args.depo,
        "adresler": args.adresler,
        "ogrenci_no": args.ogrenci_no,
        "nokta_sayisi": len(koordinatlar),
        "yol_sayisi": sum(len(v) for v in graf.values()) // 2,
        "a_yildiz": a_sonuclari,
        "optimum_tur": deney["optimum_tur"],
        "optimum_uzunluk": round(deney["optimum_uzunluk"], 2),
        "permutasyon_sayisi": deney["permutasyon_sayisi"],
        "ozet_mutasyonlu": deney["ozet_mutasyonlu"],
        "ozet_mutasyonsuz": deney["ozet_mutasyonsuz"],
        "mutasyonlu": [
            {
                "seed": r["seed"],
                "en_iyi_uzunluk": round(r["en_iyi_uzunluk"], 2),
                "en_iyi_tur": r["en_iyi_tur"],
                "ilk_optimum_nesil": next((i + 1 for i, v in enumerate(r["nesil_en_iyi"]) if abs(v - deney["optimum_uzunluk"]) <= 1e-6), None),
                "nesil1_en_iyi": round(r["nesil_en_iyi"][0], 2),
                "nesil1_ort": round(r["nesil_ortalama"][0], 2),
                "nesil200_ort": round(r["nesil_ortalama"][-1], 2),
            }
            for r in deney["mutasyonlu"]
        ],
        "mutasyonsuz": [
            {
                "seed": r["seed"],
                "en_iyi_uzunluk": round(r["en_iyi_uzunluk"], 2),
                "en_iyi_tur": r["en_iyi_tur"],
                "ilk_optimum_nesil": next((i + 1 for i, v in enumerate(r["nesil_en_iyi"]) if abs(v - deney["optimum_uzunluk"]) <= 1e-6), None),
                "nesil1_en_iyi": round(r["nesil_en_iyi"][0], 2),
                "nesil1_ort": round(r["nesil_ortalama"][0], 2),
                "nesil200_ort": round(r["nesil_ortalama"][-1], 2),
            }
            for r in deney["mutasyonsuz"]
        ],
        "mesafe_matrisi_36": {
            f"{secili_noktalar[i]}|{secili_noktalar[j]}": round(mesafeler[(secili_noktalar[i], secili_noktalar[j])], 2)
            for i in range(len(secili_noktalar))
            for j in range(i + 1, len(secili_noktalar))
        },
    }
    with open(os.path.join(args.cikti_klasor, "sonuclar.json"), "w", encoding="utf-8") as jf:
        json.dump(json_veri, jf, ensure_ascii=False, indent=2)

    # Özet raporu yaz
    ozet_yolu = os.path.join(args.cikti_klasor, "sonuclar_ozeti.md")
    with open(ozet_yolu, "w", encoding="utf-8") as f:
        f.write("# Avcılar Teslimat Ajanı — Deney ve Algoritma Sonuçları Özeti\n\n")
        f.write(f"- **Bölge:** Avcılar, İstanbul ({json_veri['nokta_sayisi']} nokta, {json_veri['yol_sayisi']} çift yönlü yol)\n")
        f.write(f"- **Depo:** `{args.depo}`\n")
        f.write(f"- **Öğrenci No (Taban Seed):** `{args.ogrenci_no}`\n\n")

        f.write("## 1. Depodan 8 Adrese A* Sonuçları (Haversine h vs h=0)\n\n")
        f.write("| Hedef Adres | En Kısa Yol | Mesafe (km) | Açılan Düğüm (Gerçek h) | Açılan Düğüm (h=0) | Azalma (%) |\n")
        f.write("|---|---|---:|---:|---:|---:|\n")
        toplam_h = 0
        toplam_0 = 0
        for s in a_sonuclari:
            toplam_h += s["acilan_h"]
            toplam_0 += s["acilan_0"]
            azalma = ((s["acilan_0"] - s["acilan_h"]) / s["acilan_0"] * 100.0) if s["acilan_0"] else 0.0
            f.write(
                f"| {s['hedef']} | {' -> '.join(s['yol_h'])} | {s['km_h']:.2f} | {s['acilan_h']} | {s['acilan_0']} | %{azalma:.1f} |\n"
            )
        toplam_azalma = ((toplam_0 - toplam_h) / toplam_0 * 100.0) if toplam_0 else 0.0
        f.write(f"| **Toplam** | - | - | **{toplam_h}** | **{toplam_0}** | **%{toplam_azalma:.1f}** |\n\n")

        f.write("## 2. Genetik Algoritma Deneyleri (10 Seed) ve Kaba Kuvvet (+10 Ek Puan)\n\n")
        f.write(f"- **Kaba Kuvvet Optimumu ({deney['permutasyon_sayisi']} permütasyon):** `{' -> '.join(deney['optimum_tur'])}` = **{deney['optimum_uzunluk']:.2f} km**\n\n")
        f.write("| Seed | pm = 0.1 En İyi (km) | pm = 0.1 Tur | pm = 0.0 En İyi (km) | pm = 0.0 Tur |\n")
        f.write("|---|---:|---|---:|---|\n")
        for rm, r0 in zip(deney["mutasyonlu"], deney["mutasyonsuz"]):
            f.write(
                f"| {rm['seed']} | {rm['en_iyi_uzunluk']:.2f} | {' -> '.join(rm['en_iyi_tur'])} | {r0['en_iyi_uzunluk']:.2f} | {' -> '.join(r0['en_iyi_tur'])} |\n"
            )

        om = deney["ozet_mutasyonlu"]
        o0 = deney["ozet_mutasyonsuz"]
        f.write("\n### Özet Karşılaştırma\n\n")
        f.write("| Ayar | En İyi (km) | Ortalama (km) | En Kötü (km) | Optimuma Ulaşma (10 üzerinden) |\n")
        f.write("|---|---:|---:|---:|---:|\n")
        f.write(f"| Mutasyonlu (pm = 0.1) | {om['en_iyi']:.2f} | {om['ortalama']:.2f} | {om['en_kotu']:.2f} | {om['optimuma_ulasma']} / 10 |\n")
        f.write(f"| Mutasyonsuz (pm = 0.0) | {o0['en_iyi']:.2f} | {o0['ortalama']:.2f} | {o0['en_kotu']:.2f} | {o0['optimuma_ulasma']} / 10 |\n")

    print(f"Sonuçlar ve grafikler '{args.cikti_klasor}' klasörüne kaydedildi.")


if __name__ == "__main__":
    main()
