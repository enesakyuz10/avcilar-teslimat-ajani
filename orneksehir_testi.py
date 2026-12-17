"""
PDF'teki 'Test haritası: Örnekşehir' doğrulama betiği.
PDF çıktılarıyla birebir eşleşmeyi doğrular:
1) A* (h = kuş uçuşu): S-B-D-F-G, 17 km, açılma sırası S B D F G (5 düğüm)
2) A* (h = 0):         S-B-D-F-G, 17 km, açılma sırası S A B C D E F G (8 düğüm)
3) Teslimat turu (depo S; adresler A, B, F, G): S-A-G-F-B-S (veya tersi S-B-F-G-A-S) = 35 km
"""

from teslimat_ajani import (
    a_yildiz,
    genetik_algoritma,
    kaba_kuvvet_optimum,
    mesafe_matrisi_olustur,
)


ORNEKSEHIR_YOLLAR = [
    ("S", "A", 5),
    ("S", "B", 5),
    ("A", "C", 4),
    ("A", "E", 8),
    ("B", "C", 5),
    ("B", "D", 4),
    ("C", "E", 4),
    ("D", "E", 5),
    ("D", "F", 4),
    ("E", "G", 5),
    ("F", "G", 4),
]

ORNEKSEHIR_H_G = {
    "S": 15,
    "A": 13,
    "B": 11,
    "C": 9,
    "D": 7,
    "E": 5,
    "F": 3,
    "G": 0,
}


def orneksehir_grafi_olustur():
    graf = {}
    for a, b, km in ORNEKSEHIR_YOLLAR:
        graf.setdefault(a, []).append((b, float(km)))
        graf.setdefault(b, []).append((a, float(km)))
    for k in graf:
        graf[k].sort(key=lambda x: x[0])
    return graf


def main():
    graf = orneksehir_grafi_olustur()

    print("=== Örnekşehir A* Testleri (S -> G) ===")
    yol_h, km_h, acilan_h = a_yildiz(graf, "S", "G", h_sozluk=ORNEKSEHIR_H_G)
    print(f"A*, h = kuş uçuşu : Yol = {'-'.join(yol_h)}, km = {km_h:.0f}, Açılma = {' '.join(acilan_h)} ({len(acilan_h)} düğüm)")

    yol_0, km_0, acilan_0 = a_yildiz(graf, "S", "G", sifir_sezgisel=True)
    print(f"A*, h = 0         : Yol = {'-'.join(yol_0)}, km = {km_0:.0f}, Açılma = {' '.join(acilan_0)} ({len(acilan_0)} düğüm)")

    assert yol_h == ["S", "B", "D", "F", "G"]
    assert km_h == 17.0
    assert acilan_h == ["S", "B", "D", "F", "G"]

    assert yol_0 == ["S", "B", "D", "F", "G"]
    assert km_0 == 17.0
    assert acilan_0 == ["S", "A", "B", "C", "D", "E", "F", "G"]

    print("\n=== Örnekşehir Teslimat Turu (Depo: S, Adresler: A, B, F, G) ===")
    secili = ["S", "A", "B", "F", "G"]
    mesafeler, _ = mesafe_matrisi_olustur(graf, secili, sifir_sezgisel=True)

    opt_tur, opt_km, sayac = kaba_kuvvet_optimum("S", ["A", "B", "F", "G"], mesafeler)
    print(f"Kaba kuvvet ({sayac} sıra): {'-'.join(opt_tur)} = {opt_km:.0f} km")
    assert opt_km == 35.0
    assert opt_tur in (
        ["S", "A", "G", "F", "B", "S"],
        ["S", "B", "F", "G", "A", "S"],
    )

    ga_sonuc = genetik_algoritma(
        depo="S",
        adresler=["A", "B", "F", "G"],
        mesafeler=mesafeler,
        pop_boyutu=50,
        nesil_sayisi=200,
        pc=0.9,
        pm=0.1,
        seed=42,
    )
    print(f"Genetik Algoritma  : {'-'.join(ga_sonuc['en_iyi_tur'])} = {ga_sonuc['en_iyi_uzunluk']:.0f} km")
    assert ga_sonuc["en_iyi_uzunluk"] == 35.0
    assert ga_sonuc["en_iyi_tur"] in (
        ["S", "A", "G", "F", "B", "S"],
        ["S", "B", "F", "G", "A", "S"],
    )

    print("\nTÜM ÖRNEKŞEHİR DOĞRULAMA TESTLERİ BAŞARIYLA GEÇTİ!")


if __name__ == "__main__":
    main()
