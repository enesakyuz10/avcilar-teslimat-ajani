# Bölüm 2: Ajan ve Problem Tanımı

Bu belge, ödev yönergesinin 2. maddesi (**Ajan ve problem: PEAS tablosu, 6 ortam özelliği ve ajan türü; durum, eylem, hedef testi ve maliyetin tanımı**) için doğrudan rapora ve sunuma aktarılabilir teknik tanımı içerir.

---

## 1. PEAS Tablosu

Teslimat ajanı iki görev üstlenir:
1. **Tekli En Kısa Yol Görevi (A\*):** Depodan belirli bir teslimat adresine en kısa rotayı bulmak.
2. **Çoklu Teslimat Turu Görevi (Genetik Algoritma):** Depodan çıkıp 8 teslimat adresinin tamamını dolaşarak depoya dönen en kısa kapalı turu planlamak.

| Bileşen | Açıklama |
|---|---|
| **P — Performance Measure (Başarım Ölçütü)** | Toplam kat edilen yol uzunluğunun (km) en aza indirilmesi, tüm 8 teslimat adresinin eksiksiz ziyaret edilip depoya dönülmesi, algoritma çalışma süresi ve A\* için açılan düğüm sayısının (hesaplama maliyetinin) düşük tutulması. |
| **E — Environment (Ortam)** | Seçilen gerçek bölgenin (mahalle/ilçe/kampüs) 10–15 nokta ve 15–25 çift yönlü yoldan oluşan yol ağı grafı; düğümlerin enlem-boylam koordinatları (`noktalar.csv`) ve yol uzunlukları (`yollar.csv`). |
| **A — Actuators (Eyleyiciler)** | Harita üzerinde komşu bir noktaya geçiş komutu (rota adımı seçimi), belirlenen en kısa yol / teslimat turu sırasının sürücüye veya sisteme çıktı olarak verilmesi. |
| **S — Sensors (Algılayıcılar)** | Konum bilgisi (mevcut nokta ve koordinatlar: enlem, boylam), komşu yol bağlantıları ve gerçek yol mesafeleri (km) ile kalan teslimat adreslerinin listesi. |

---

## 2. Ortamın 6 Özelliği (Russell & Norvig Sınıflandırması)

| Ortam Özelliği | Sınıflandırma | Gerekçe |
|---|---|---|
| **1. Gözlemlenebilirlik** | **Tam Gözlemlenebilir (Fully Observable)** | Ajan tüm harita grafını, noktaların koordinatlarını, yol uzunluklarını ve ziyaret edilen/kalan adresleri her adımda eksiksiz bilmektedir. |
| **2. Ajan Sayısı** | **Tek Ajanlı (Single-Agent)** | Harita üzerinde yalnızca tek bir teslimat ajanı rota ve tur planlaması yapmaktadır; rakip veya işbirlikçi başka otonom ajan yoktur. |
| **3. Belirlenimlilik** | **Belirlenimci (Deterministic)** | Bir noktadan komşu başka bir noktaya geçme eyleminin sonucu ve yol maliyeti (km) kesindir; trafik kazası veya rastgele sapma modellenmemektedir. |
| **4. Epizodik / Ardışıl** | **Ardışıl (Sequential)** | Seçilen her bir yol adımı veya teslimat sırası, sonraki konumları, kalan adresleri ve toplam tur maliyetini doğrudan etkiler. |
| **5. Durağanlık** | **Durağan (Static)** | Ajan rota/tur araması yaparken harita grafı, yol uzunlukları ve teslimat adresleri değişmez. |
| **6. Ayrıklık** | **Ayrık (Discrete)** | Durumlar sonlu sayıdaki noktalardan (10–15 düğüm) ve ziyaret kümelerinden; eylemler ise sonlu sayıdaki komşu yol geçişlerinden oluşur. |

*(Not: Çalışma zamanı değerlendirilmediği sürece ortam durağandır; zaman kısıtı eklenirse yarı-durağan kabul edilebilir.)*

---

## 3. Ajan Türü

Bu ajan, **Hedef Tabanlı ve Fayda Tabanlı (Goal-Based / Utility-Based) Arama ve Optimizasyon Ajanı**dır:
- **Hedef Tabanlı (Goal-Based):** A\* aşamasında hedef adrese ulaşmayı, tur aşamasında ise tüm adreslerin teslim edilip depoya dönülmesini hedefler.
- **Fayda Tabanlı (Utility-Based):** Yalnızca hedefe ulaşan herhangi bir yolu değil, **toplam km maliyetini en aza indiren** (ve GA'da uygunluk fonksiyonu $f = 1 / \text{tur uzunluğu}$ değerini maksimize eden) çözümü seçer.

---

## 4. Problem Formülasyonu

### A. Tekli En Kısa Yol Problemi (A\* Arama Uzayı)
- **Durum (State):** Ajanın o an haritada bulunduğu nokta (düğüm adı, örn. `Depo`, `Nokta_3`).
- **Başlangıç Durumu (Initial State):** `Depo` noktası.
- **Eylemler (Actions):** Bulunulan $u$ düğümünden yol bağlantısı bulunan komşu $v$ düğümüne gitmek ($\text{Git}(u \to v)$).
- **Geçiş Modeli (Transition Model):** $\text{Sonuç}(u, \text{Git}(u \to v)) = v$.
- **Hedef Testi (Goal Test):** Düğüm öncelik kuyruğundan açılırken `mevcut_dugum == hedef_adres` koşulunun sağlanması.
- **Adım Maliyeti (Path Cost):** İki komşu nokta arasındaki `yollar.csv` dosyasından alınan gerçek yol uzunluğu $c(u, v) \ge 0$ (km).
- **Sezgisel Fonksiyon ($h(n)$):** Mevcut nokta ile hedef nokta arasındaki Haversine formülüyle hesaplanan kuş uçuşu mesafe (km). Kuş uçuşu mesafe gerçek yol uzunluğundan büyük olamayacağı için ($h(n) \le h^*(n)$) **kabul edilebilir (admissible)** bir sezgiseldir; dolayısıyla A\* en kısa yolu garanti eder.

### B. 8 Adreslik Teslimat Turu Problemi (Gezgin Satıcı / TSP Uzayı)
- **Durum (State):** Ajanın bulunduğu nokta, o ana kadar teslimatı tamamlanmış adresler kümesi ve izlenen sıra. GA kodlamasında bir durum (birey), 8 teslimat adresinin bir permütasyonudur: $[a_1, a_2, \dots, a_8]$.
- **Başlangıç Durumu:** Depodan çıkış (henüz hiçbir adres teslim edilmemiş).
- **Eylemler:** Henüz teslim edilmemiş bir sonraki teslimat adresine A\* ile bulunan en kısa rota üzerinden gitmek. (İki adres arasındaki rota başka bir adresin önünden geçse bile adres yalnızca kendi sırası geldiğinde teslim edilmiş sayılır.)
- **Hedef Testi:** 8 adresin tamamının verilen sırada ziyaret edilip tekrar depoya dönülmüş olması.
- **Maliyet (Cost):** Tur boyunca ardışık duraklar arasındaki A\* en kısa yol uzunluklarının toplamı:
  $$\text{Maliyet} = d(\text{Depo}, a_1) + \sum_{i=1}^{7} d(a_i, a_{i+1}) + d(a_8, \text{Depo})$$
  Genetik algoritmada maksimize edilen uygunluk: $f = \frac{1}{\text{Maliyet}}$.
