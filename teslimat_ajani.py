"""
Yapay Zeka Dönem Projesi: Kendi Haritanda Teslimat Ajanı
Çekirdek Algoritma Modülü (A*, Haversine, Genetik Algoritma, Kaba Kuvvet)
"""

import csv
import heapq
import itertools
import math
import random
from typing import Dict, List, Optional, Sequence, Tuple


DUNYA_YARICAP_KM = 6371.0


def haversine(enlem1: float, boylam1: float, enlem2: float, boylam2: float) -> float:
    """İki coğrafi koordinat arasındaki kuş uçuşu mesafeyi (km) döndürür."""
    phi1 = math.radians(enlem1)
    phi2 = math.radians(enlem2)
    d_phi = math.radians(enlem2 - enlem1)
    d_lambda = math.radians(boylam2 - boylam1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return DUNYA_YARICAP_KM * c


def csv_oku(
    noktalar_yolu: str, yollar_yolu: str
) -> Tuple[Dict[str, Tuple[float, float]], Dict[str, List[Tuple[str, float]]]]:
    """
    noktalar.csv (ad, enlem, boylam) ve yollar.csv (a, b, km) dosyalarını okur.
    Yolları çift yönlü graf olarak döndürür ve tüm noktaların ulaşılabilirliğini doğrular.
    """
    koordinatlar: Dict[str, Tuple[float, float]] = {}
    graf: Dict[str, List[Tuple[str, float]]] = {}

    with open(noktalar_yolu, mode="r", encoding="utf-8-sig", newline="") as f:
        okuyucu = csv.DictReader(f)
        if okuyucu.fieldnames is None:
            raise ValueError("noktalar.csv boş veya başlık satırı eksik.")
        okuyucu.fieldnames = [alan.strip() for alan in okuyucu.fieldnames]
        for satir in okuyucu:
            ad = satir["ad"].strip()
            enlem = float(satir["enlem"].strip())
            boylam = float(satir["boylam"].strip())
            koordinatlar[ad] = (enlem, boylam)
            graf[ad] = []

    with open(yollar_yolu, mode="r", encoding="utf-8-sig", newline="") as f:
        okuyucu = csv.DictReader(f)
        if okuyucu.fieldnames is None:
            raise ValueError("yollar.csv boş veya başlık satırı eksik.")
        okuyucu.fieldnames = [alan.strip() for alan in okuyucu.fieldnames]
        for satir in okuyucu:
            a = satir["a"].strip()
            b = satir["b"].strip()
            km = float(satir["km"].strip())
            if a not in graf or b not in graf:
                raise ValueError(f"Tanımsız nokta içeren yol: {a} - {b}")
            graf[a].append((b, km))
            graf[b].append((a, km))

    for ad in graf:
        graf[ad].sort(key=lambda x: x[0])

    if not graf_bagli_mi(graf):
        raise ValueError("Graf bağlantılı değil! Her noktaya ulaşılabilir olmalıdır.")

    return koordinatlar, graf


def graf_bagli_mi(graf: Dict[str, List[Tuple[str, float]]]) -> bool:
    """BFS ile grafın tüm düğümlerinin birbirine ulaşılabilir olup olmadığını kontrol eder."""
    if not graf:
        return False
    baslangic = next(iter(graf))
    ziyaret = {baslangic}
    kuyruk = [baslangic]
    while kuyruk:
        mevcut = kuyruk.pop(0)
        for komsu, _ in graf[mevcut]:
            if komsu not in ziyaret:
                ziyaret.add(komsu)
                kuyruk.append(komsu)
    return len(ziyaret) == len(graf)


def a_yildiz(
    graf: Dict[str, List[Tuple[str, float]]],
    baslangic: str,
    hedef: str,
    koordinatlar: Optional[Dict[str, Tuple[float, float]]] = None,
    h_sozluk: Optional[Dict[str, float]] = None,
    sifir_sezgisel: bool = False,
) -> Tuple[List[str], float, List[str]]:
    """
    A* en kısa yol algoritması.
    - Hedef testi düğüm öncelik kuyruğundan açılırken (pop edilirken) yapılır.
    - f(n) eşitliğinde alfabetik düğüm adı sırası uygulanır.
    Dönüş: (en_kisa_yol, toplam_km, acilma_sirasi)
    """
    if baslangic not in graf or hedef not in graf:
        raise ValueError(f"Geçersiz başlangıç ({baslangic}) veya hedef ({hedef}).")

    def sezgisel(dugum: str) -> float:
        if sifir_sezgisel:
            return 0.0
        if h_sozluk is not None:
            return float(h_sozluk[dugum])
        if koordinatlar is not None:
            lat1, lon1 = koordinatlar[dugum]
            lat2, lon2 = koordinatlar[hedef]
            return haversine(lat1, lon1, lat2, lon2)
        return 0.0

    # Öncelik kuyruğu öğesi: (f_degeri, dugum_adi, g_degeri, yol)
    h0 = sezgisel(baslangic)
    kuyruk: List[Tuple[float, str, float, List[str]]] = [(h0, baslangic, 0.0, [baslangic])]
    en_iyi_g: Dict[str, float] = {baslangic: 0.0}
    kapali = set()
    acilma_sirasi: List[str] = []

    while kuyruk:
        _, dugum, g, yol = heapq.heappop(kuyruk)
        if dugum in kapali:
            continue

        kapali.add(dugum)
        acilma_sirasi.append(dugum)

        # Hedef testi düğüm açılırken yapılır
        if dugum == hedef:
            return yol, g, acilma_sirasi

        for komsu, mesafe in graf[dugum]:
            if komsu in kapali:
                continue
            yeni_g = g + mesafe
            if yeni_g < en_iyi_g.get(komsu, float("inf")):
                en_iyi_g[komsu] = yeni_g
                f = yeni_g + sezgisel(komsu)
                heapq.heappush(kuyruk, (f, komsu, yeni_g, yol + [komsu]))

    raise ValueError(f"{baslangic} -> {hedef} arasında yol bulunamadı.")


def mesafe_matrisi_olustur(
    graf: Dict[str, List[Tuple[str, float]]],
    secili_noktalar: Sequence[str],
    koordinatlar: Optional[Dict[str, Tuple[float, float]]] = None,
    sifir_sezgisel: bool = False,
) -> Tuple[Dict[Tuple[str, str], float], Dict[Tuple[str, str], List[str]]]:
    """
    Seçili noktalar arasındaki tüm çiftlerin en kısa yol uzunluklarını ve
    yollarını kendi A* fonksiyonumuzla hesaplar.
    """
    mesafeler: Dict[Tuple[str, str], float] = {}
    yollar: Dict[Tuple[str, str], List[str]] = {}

    for i in range(len(secili_noktalar)):
        a = secili_noktalar[i]
        mesafeler[(a, a)] = 0.0
        yollar[(a, a)] = [a]
        for j in range(i + 1, len(secili_noktalar)):
            b = secili_noktalar[j]
            yol, km, _ = a_yildiz(
                graf,
                a,
                b,
                koordinatlar=koordinatlar,
                sifir_sezgisel=sifir_sezgisel,
            )
            mesafeler[(a, b)] = km
            mesafeler[(b, a)] = km
            yollar[(a, b)] = yol
            yollar[(b, a)] = list(reversed(yol))

    return mesafeler, yollar


def tur_uzunlugu(
    depo: str, sira: Sequence[str], mesafeler: Dict[Tuple[str, str], float]
) -> float:
    """Depodan başlayıp tüm adresleri verilen sırayla gezerek depoya dönen tur uzunluğu."""
    if not sira:
        return 0.0
    toplam = mesafeler[(depo, sira[0])]
    for i in range(len(sira) - 1):
        toplam += mesafeler[(sira[i], sira[i + 1])]
    toplam += mesafeler[(sira[-1], depo)]
    return toplam


def rulet_secimi(
    populasyon: List[List[str]], uygunluklar: List[float], rng: random.Random
) -> List[str]:
    """Uygunluk (f = 1 / tur uzunluğu) ile orantılı rulet tekerleği seçimi."""
    toplam_uygunluk = sum(uygunluklar)
    if toplam_uygunluk <= 0:
        return list(rng.choice(populasyon))
    esik = rng.uniform(0.0, toplam_uygunluk)
    birikimli = 0.0
    for birey, f in zip(populasyon, uygunluklar):
        birikimli += f
        if birikimli >= esik:
            return list(birey)
    return list(populasyon[-1])


def sirali_caprazlama(
    ebeveyn1: Sequence[str], ebeveyn2: Sequence[str], rng: random.Random
) -> List[str]:
    """Permütasyon geçerliliğini koruyan Sıralı Çaprazlama (Order Crossover - OX)."""
    n = len(ebeveyn1)
    if n < 2:
        return list(ebeveyn1)

    i, j = sorted(rng.sample(range(n), 2))
    cocuk: List[Optional[str]] = [None] * n
    cocuk[i : j + 1] = ebeveyn1[i : j + 1]
    alinanlar = set(ebeveyn1[i : j + 1])

    # Standart OX: j+1 indeksinden dairesel olarak ebeveyn2 sırasıyla doldur
    kalan = [
        gen
        for gen in list(ebeveyn2[j + 1 :]) + list(ebeveyn2[: j + 1])
        if gen not in alinanlar
    ]
    doldurma_indeksleri = list(range(j + 1, n)) + list(range(0, i))
    for idx, gen in zip(doldurma_indeksleri, kalan):
        cocuk[idx] = gen

    return [str(x) for x in cocuk]


def swap_mutasyonu(birey: List[str], pm: float, rng: random.Random) -> List[str]:
    """pm olasılığıyla rastgele iki genin yerini değiştirir."""
    sonuc = list(birey)
    if len(sonuc) >= 2 and rng.random() < pm:
        i, j = rng.sample(range(len(sonuc)), 2)
        sonuc[i], sonuc[j] = sonuc[j], sonuc[i]
    return sonuc


def genetik_algoritma(
    depo: str,
    adresler: Sequence[str],
    mesafeler: Dict[Tuple[str, str], float],
    pop_boyutu: int = 50,
    nesil_sayisi: int = 200,
    pc: float = 0.9,
    pm: float = 0.1,
    seed: int = 42,
) -> Dict[str, object]:
    """
    Teslimat turu için Genetik Algoritma:
    - Permütasyon kodlama (birey = teslimat adreslerinin sırası)
    - f = 1 / tur_uzunlugu
    - Rulet seçimi, sıralı çaprazlama (OX), iki gen takası mutasyonu, elitizm (en iyi 1 birey)
    """
    rng = random.Random(seed)
    temel_adresler = list(adresler)

    populasyon: List[List[str]] = []
    for _ in range(pop_boyutu):
        birey = list(temel_adresler)
        rng.shuffle(birey)
        populasyon.append(birey)

    nesil_en_iyi: List[float] = []
    nesil_ortalama: List[float] = []

    global_en_iyi_tur: List[str] = []
    global_en_iyi_uzunluk = float("inf")

    for _ in range(nesil_sayisi):
        uzunluklar = [tur_uzunlugu(depo, birey, mesafeler) for birey in populasyon]
        uygunluklar = [1.0 / u for u in uzunluklar]

        en_iyi_idx = min(range(pop_boyutu), key=lambda k: uzunluklar[k])
        nesil_min = uzunluklar[en_iyi_idx]
        nesil_ort = sum(uzunluklar) / pop_boyutu

        nesil_en_iyi.append(nesil_min)
        nesil_ortalama.append(nesil_ort)

        if nesil_min < global_en_iyi_uzunluk:
            global_en_iyi_uzunluk = nesil_min
            global_en_iyi_tur = list(populasyon[en_iyi_idx])

        # Elitizm: en iyi birey aynen sonraki nesle geçer
        yeni_populasyon: List[List[str]] = [list(populasyon[en_iyi_idx])]

        while len(yeni_populasyon) < pop_boyutu:
            e1 = rulet_secimi(populasyon, uygunluklar, rng)
            e2 = rulet_secimi(populasyon, uygunluklar, rng)
            if rng.random() < pc:
                cocuk = sirali_caprazlama(e1, e2, rng)
            else:
                cocuk = list(e1)
            cocuk = swap_mutasyonu(cocuk, pm, rng)
            yeni_populasyon.append(cocuk)

        populasyon = yeni_populasyon

    return {
        "en_iyi_tur": [depo] + global_en_iyi_tur + [depo],
        "en_iyi_sira": global_en_iyi_tur,
        "en_iyi_uzunluk": global_en_iyi_uzunluk,
        "nesil_en_iyi": nesil_en_iyi,
        "nesil_ortalama": nesil_ortalama,
    }


def kaba_kuvvet_optimum(
    depo: str, adresler: Sequence[str], mesafeler: Dict[Tuple[str, str], float]
) -> Tuple[List[str], float, int]:
    """Tüm N! permütasyonu tarayarak kesin optimum turu döndürür."""
    en_iyi_sira: Optional[Tuple[str, ...]] = None
    en_iyi_uzunluk = float("inf")
    sayac = 0

    for perm in itertools.permutations(adresler):
        sayac += 1
        u = tur_uzunlugu(depo, perm, mesafeler)
        if u < en_iyi_uzunluk:
            en_iyi_uzunluk = u
            en_iyi_sira = perm

    if en_iyi_sira is None:
        raise ValueError("Adres listesi boş.")

    return [depo] + list(en_iyi_sira) + [depo], en_iyi_uzunluk, sayac


def deney_calistir(
    depo: str,
    adresler: Sequence[str],
    mesafeler: Dict[Tuple[str, str], float],
    ogrenci_no: int,
    pop_boyutu: int = 50,
    nesil_sayisi: int = 200,
    pc: float = 0.9,
    tekrar: int = 10,
) -> Dict[str, object]:
    """
    seed = ogrenci_no + i (i = 0..9) ile hem pm=0.1 hem pm=0.0 deneylerini çalıştırır,
    kaba kuvvet optimumu ile karşılaştırır.
    """
    opt_tur, opt_uzunluk, perm_sayisi = kaba_kuvvet_optimum(depo, adresler, mesafeler)

    sonuclar_mutasyonlu = []
    sonuclar_mutasyonsuz = []

    for i in range(tekrar):
        seed = ogrenci_no + i
        res_m = genetik_algoritma(
            depo,
            adresler,
            mesafeler,
            pop_boyutu=pop_boyutu,
            nesil_sayisi=nesil_sayisi,
            pc=pc,
            pm=0.1,
            seed=seed,
        )
        res_m["seed"] = seed
        sonuclar_mutasyonlu.append(res_m)

        res_0 = genetik_algoritma(
            depo,
            adresler,
            mesafeler,
            pop_boyutu=pop_boyutu,
            nesil_sayisi=nesil_sayisi,
            pc=pc,
            pm=0.0,
            seed=seed,
        )
        res_0["seed"] = seed
        sonuclar_mutasyonsuz.append(res_0)

    def ozet_cikar(sonuclar: List[Dict[str, object]]) -> Dict[str, object]:
        degerler = [float(s["en_iyi_uzunluk"]) for s in sonuclar]
        opt_sayisi = sum(1 for v in degerler if abs(v - opt_uzunluk) <= 1e-6)
        return {
            "en_iyi": min(degerler),
            "ortalama": sum(degerler) / len(degerler),
            "en_kotu": max(degerler),
            "optimuma_ulasma": opt_sayisi,
        }

    return {
        "optimum_tur": opt_tur,
        "optimum_uzunluk": opt_uzunluk,
        "permutasyon_sayisi": perm_sayisi,
        "mutasyonlu": sonuclar_mutasyonlu,
        "mutasyonsuz": sonuclar_mutasyonsuz,
        "ozet_mutasyonlu": ozet_cikar(sonuclar_mutasyonlu),
        "ozet_mutasyonsuz": ozet_cikar(sonuclar_mutasyonsuz),
    }


def detayli_rota_birlestir(
    tur: Sequence[str], yollar: Dict[Tuple[str, str], List[str]]
) -> List[str]:
    """Turdaki ardışık adresler arasındaki ara yol düğümlerini birleştirerek tam rotayı verir."""
    if not tur:
        return []
    tam_rota = [tur[0]]
    for i in range(len(tur) - 1):
        parca = yollar[(tur[i], tur[i + 1])]
        tam_rota.extend(parca[1:])
    return tam_rota
