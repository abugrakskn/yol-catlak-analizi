# Klasik Görüntü İşleme ile Yol Yüzeyi Çatlaklarının Tespiti, Türlerinin Sınıflandırılması ve Hasar Şiddetinin Ölçülmesi

YZM209 Sayısal Görüntü İşleme, 2026-2027 Güz, dönem projesi raporu

## Özet

Telefonla çekilmiş bir asfalt fotoğrafından çatlak maskesi, çatlak türü (boyuna, enine,
timsah sırtı) ve 3 düzeyli hasar şiddeti üreten bir işlem hattı geliştirildi. Derin öğrenme
ya da eğitim gerektiren bir sınıflandırıcı kullanılmadı. Tüm adımlar ders konularındaki
klasik yöntemlerle yapıldı: filtreleme, black-hat, eşikleme, morfoloji, iskelet ve bağlı
bileşenler. Kararlar gerekçeli kurallarla verildi.

Sonuçların özeti:

- **H1 (bölütleme):** CrackForest test kümesinde 2 piksel toleransla F1 = 0,759. Hedef
  0,60, sağlandı.
- **H2 (tür sınıflandırma):** RDD2022 Czech test kümesinde 300 bölgede doğruluk 0,607.
  Hedef 0,75, sağlanamadı.
- **H3 (hasar şiddeti):** süre ölçütü sağlandı; 12 MP'lik bir fotoğraf yaklaşık 90 ms'de
  işleniyor. Elle etiketli saha testi zaman yetersizliği nedeniyle kapsamdan çıkarıldı, bu
  yüzden uyum ölçütü ölçülemedi.
- **H4 (çukur tespiti, ek):** test recall'u 0,667, hedef 0,60. Yanlış alarm oranı 0,350.

## 1. Giriş

Yol yüzeyindeki çatlakların erken tespiti bakım maliyetini düşürür. Bu projede şu soruya
cevap arandı: eğitim verisine ihtiyaç duymayan, her adımı açıklanabilen klasik yöntemlerle
çatlaklar ne kadar iyi bulunabilir, türleri ayırt edilebilir ve hasarın şiddeti ölçülebilir?

Projenin özgün yanı, tür kararının eğitimsiz ve her biri geometrik bir ölçüye dayanan
kurallarla verilmesi ve yalnızca bir etiket değil, bir şiddet skoru da üretilmesidir.

## 2. Veri

| Veri kümesi | İçerik | Kullanım | Ayrım |
|-------------|--------|----------|-------|
| CrackForest (CFD) [1] | 118 etiketli asfalt fotoğrafı, 480×320, piksel düzeyinde çatlak etiketi | H1 | 39 doğrulama / 79 test (tohum 42) |
| RDD2022 Czech [2] | 2.829 araç kamerası görüntüsü, 600×600, kutu etiketi | H2, H4 | sınıf başına 1/3 doğrulama, 2/3 test |

**RDD2022 hazırlığı:**

- Etiket kutuları her yönde %10 payla kırpıldı.
- Kısa kenarı 20 pikselden ya da uzun kenarı 40 pikselden küçük kutular atıldı.
- Boyut filtresinden sonra kalan kutu sayıları: boyuna (D00) 943, enine (D10) 306, timsah
  sırtı (D20) 161, çukur (D40) 121.
- Her çatlak sınıfından 150 kutu seçildi: 50 doğrulama, 100 test. Çukurdan 40 doğrulama ve
  81 test kutusu kullanıldı.

**Deney kuralı:** Bütün parametreler yalnızca doğrulama kümelerinde seçildi. Test kümeleri
seçilen ayarla bir kez ölçüldü. Bu kuralın tek istisnası Bölüm 5.4'te açıklanmıştır.

## 3. Yöntem

İşlem hattının adımları Şekil 1'de gösterilmiştir.

### 3.1 Ön işleme (ders4, 5, 6, 8)

Görüntü gri tona çevrildi ve 7×7 Gauss filtreyle yumuşatıldı. Asfalt dokusundaki gürültüyü
bastırmak için farklı filtreler, çatlak ile arka plan arasındaki kontrast-gürültü oranıyla
(CNR) karşılaştırıldı:

| Ön işleme | CNR |
|-----------|-----|
| Yok | 1,84 |
| Histogram eşitleme | 1,14 |
| Medyan 5×5 | 2,34 |
| Gauss 5×5 | 2,45 |
| Gauss 7×7 | 2,52 |

Histogram eşitleme asfalt dokusunu da güçlendirdiği için CNR'yi düşürdü ve kullanılmadı.

### 3.2 Bölütleme (ders9, 10, 11)

Çatlak, açık renkli asfaltın üstünde koyu ve ince bir yapıdır. Black-hat dönüşümü (kapama −
görüntü) yapısal elemandan ince koyu yapıları vurgular. Black-hat görüntüsü,
ortalama + k·std eşiğiyle ikili hale getirildi.

Seçenekler CFD doğrulama kümesinde, temizleme yapılmadan karşılaştırıldı. Her yöntemin en
iyi ayarının F1 değeri (2 px tolerans):

| Yöntem | F1 |
|--------|----|
| Black-hat + Otsu | 0,15 |
| Canny (50/150) | 0,41 |
| Adaptif eşik (blok 51, c 15) | 0,53 |
| **Black-hat + istatistik eşik** | **0,67** |

Otsu başarısız oldu. Black-hat histogramı tek tepeli olduğu (çatlak pikselleri çok az
olduğu) için Otsu eşiği gürültünün içine düştü. Canny yalnızca kenarları verdi ve asfalt
dokusunda çok sayıda sahte kenar üretti.

### 3.3 Temizleme (ders11)

- **Kapama (3×3):** çatlak boyunca küçük boşlukları kapatır.
- **Bileşen filtresi:** alanı 30 pikselden ya da uzun kenarı 30 pikselden küçük
  bileşenleri atar.

Bölütleme çatlağı çoğu zaman kopuk parçalar halinde verdiği için bileşenler 7 px genişletilmiş
maske üzerinde gruplanarak değerlendirildi. Gruplama olmadan filtre gerçek çatlak parçalarını
da sildi ve F1 değerini 0,67'den 0,61'e düşürdü; gruplamayla 0,72'ye çıktı. Açma işlemi ince
çatlakları da sildiği için zararlıydı (F1 0,62) ve kullanılmadı.

Son parametreler 288 ayarlık bir ortak taramayla seçildi. En iyi 10 ayarın F1 değeri
0,76–0,78 aralığındaydı, yani seçim kararlıdır.

### 3.4 İskelet analizi (ders7, 9, 11)

Maskedeki 20 pikselden küçük delikler doldurulduktan sonra maske iskelete indirildi
(inceltme [3]). İskeletten şu ölçüler çıkarıldı:

- **Uç ve kesişim noktaları:** 3×3 çekirdekle konvolüsyon yapılarak her pikselin komşu
  sayısı bulundu. 1 komşulu pikseller uç, 3 ve daha fazla komşulu pikseller kesişim sayıldı.
- **Uzunluk:** yatay/dikey adım 1, çapraz adım √2 alınarak hesaplandı.
- **Bileşen sayısı, Euler sayısı ve kapalı hücre sayısı.**
- **Baskın doğrultu ve yön tutarlılığı:** Sobel gradyanının iki katına çıkarılmış
  açılarının ağırlıklı ortalamasıyla hesaplandı. Tutarlılık 0 ile 1 arasında değer alır.

Bütün ölçüler sentetik şekillerle doğrulandı: çizgi, artı, 3×3 ızgara (12 kesişim, 9 hücre)
ve halka.

### 3.5 Tür sınıflandırma

Kurallar sırayla uygulanır:

1. **Timsah sırtı:** (kesişim ≥ 5 veya uç ≥ 40) ve yön tutarlılığı ≤ 0,5. Ağ yapısı çok
   dallıdır ve kenarları her yöne bakar.
2. **Enine:** baskın doğrultu yataydan ≤ 20° sapıyor. Yola dik bir çatlak, araçtan çekilen
   görüntüde yatay görünür.
3. **Boyuna:** geri kalan bölgeler.

**RDD'ye özgü ayarlar:**

- RDD görüntüleri uzaktan çekildiği için çatlaklar 1–3 px kalınlığındadır. Bölütleme ölçeği
  bu yüzden küçültüldü: Gauss 3×3, black-hat 9, eşik 2,0·std. CFD ayarlarıyla 150
  doğrulama bölgesinin 41'inde maske boş çıkıyordu.
- Kırpıntı kenarına giren şerit çizgisi ve kaput kenarı baskın doğrultuyu bozuyordu.
  Bölge maskesinden 6 px'lik kenar şeridi atıldı; bu, boyuna/enine ayrımını doğrulamada
  %65'ten %73'e çıkardı.
- Eşikler, doğrulama kümesinde 7.200 ayarlık taramayla seçildi.

Öneri formunda timsah sırtı için Euler sayısı ve kapalı hücre ölçütü öngörülmüştü. Bu
çözünürlükte bölütleme hücreleri kapatamadığı için ölçüt kullanılamadı: kapalı hücre sayısı
üç sınıfta da medyan 0 çıktı. Yerine kesişim ve uç sayısı kullanıldı.

### 3.6 Hasar şiddeti skoru

PCI [4] yönteminin basitleştirilmiş, ölçekten bağımsız bir karşılığı olarak bir puan tablosu
kullanıldı:

| Ölçü | 0 puan | 1 puan | 2 puan |
|------|--------|--------|--------|
| uzunluk / kısa kenar | < 1 | 1–2,5 | ≥ 2,5 |
| yoğunluk (%) | < 1 | 1–3 | ≥ 3 |
| kesişim sayısı | < 3 | 3–7 | ≥ 8 |
| tür | diğer | timsah: 1 | — |

Toplam puana göre düzey: 0–2 düşük, 3–5 orta, 6–8 yüksek.

- **Sınırların seçimi:** sınırlar, ölçülerin CFD ve RDD doğrulama verisindeki dağılımına
  bakılarak elle seçildi, çünkü elle etiketlenmiş şiddet verisi yok.
- **Genişliğin dışarıda bırakılması:** çatlak genişliği skora alınmadı, çünkü fotoğrafın
  gerçek ölçeği (mm) bilinmiyor.
- **Ortak ölçek:** analizden önce görüntü, kısa kenarı 320 px olacak şekilde küçültülür.
  Kesişim sayısı gibi mutlak ölçüler ancak böyle karşılaştırılabilir hale gelir.

### 3.7 Çukur tespiti (ders10, 11)

1. Koyu bölge eşiği: ortalama − 0,75·std.
2. Kapama ve delik doldurma.
3. 7×7 açma: ince çatlaklar silinir, dolu lekeler kalır.
4. Bileşen seçimi. Bir bileşen şu üç koşulu sağlarsa çukur sayılır:
   - alanı görüntünün en az %4'ü,
   - doluluğu en az 0,4,
   - çevresinden en az 10 gri düzey koyu.

Eşikler doğrulamada, recall − yanlış alarm oranı (Youden) ölçütüne göre 324 ayar arasından
seçildi.

## 4. Sonuçlar

### 4.1 H1: Bölütleme (CFD)

| Küme | Tolerans | Precision | Recall | F1 |
|------|----------|-----------|--------|----|
| Doğrulama | 2 px | 0,861 | 0,707 | 0,777 |
| **Test** | **2 px** | **0,849** | **0,686** | **0,759** |
| Test | 0 px | 0,587 | 0,507 | 0,544 |

Görüntü başına süre 4,4 ms.

Neden 2 px tolerans kullanıldığını bir deney gösteriyor. Elle çizilmiş etiketin 1 piksellik
iskeletini tahmin olarak kullanınca toleranssız F1 yalnızca 0,42, 2 px toleransla ise 0,94
çıkıyor. Etiketin 2 px kaydırılmış hali de toleranssız F1 = 0,74 veriyor. Yani toleranssız
ölçüm, etiketin kendi çizim belirsizliğini cezalandırıyor.

Hataların çoğu düşük kontrastlı ya da iri dokulu görüntülerde toplanıyor (Şekil 2).

### 4.2 H2: Tür sınıflandırma (RDD2022 Czech)

| Küme | Bölge | Doğruluk | %95 güven aralığı |
|------|-------|----------|-------------------|
| Doğrulama | 150 | 0,660 | 0,584–0,736 |
| **Test** | **300** | **0,607** | **0,551–0,662** |

Test karışıklık matrisi (satır = gerçek sınıf, sütun = tahmin):

| | boyuna | enine | timsah |
|---|---|---|---|
| **boyuna** | 58 | 26 | 14 |
| **enine** | 20 | 59 | 19 |
| **timsah** | 16 | 19 | 65 |

Dört bölgede maske boş çıktı. Şans düzeyi %33. Hedef olan %75'e ulaşılamadı. Nedenler
Bölüm 5.1'de tartışılıyor.

### 4.3 H3: Hasar şiddeti

Öneri formunda skorun, en az 40 İstanbul fotoğrafının elle verilmiş 3 düzeyli etiketiyle
karşılaştırılması öngörülmüştü (uyum ≥ %70). Bu saha testi zaman yetersizliği nedeniyle
kapsamdan çıkarıldı; elle etiketli şiddet verisi olmadığı için uyum ölçütü ölçülemedi.
Skor, etiket gerektirmeyen şu kontrollerle sınandı:

- **Sentetik şekiller:** kısa çizgi düşük, üç uzun çatlak orta, sık ağ yüksek düzey aldı.
- **RDD doğrulamada ortalama puan:** boyuna 1,98, enine 2,60, timsah sırtı 4,24. Yapısal
  hasar beklendiği gibi daha yüksek puan alıyor.
- **CFD doğrulamada bölütleme hatasına dayanıklılık:** skor bir kez tahmin edilen maskeden,
  bir kez elle çizilmiş etiket maskesinden hesaplandı. İki düzey %59 oranında aynı çıktı.
  Farklı çıktığı her durumda fark yalnızca bir düzeydi.
- **Süre:** 12 MP'lik bir fotoğraf yaklaşık 90 ms'de işleniyor. RDD'nin 2.829 görüntüsünde
  ortalama süre 16 ms. Süre ölçütü (< 1 sn) sağlandı.

Bu kontroller skorun tutarlı davrandığını gösteriyor, ama insan değerlendirmesiyle ne
kadar örtüştüğünü göstermiyor. H3 bu yüzden kısmen sağlanmış sayılmalıdır.

### 4.4 H4: Çukur tespiti (RDD2022 Czech)

| Küme | Recall | Yanlış alarm (çatlak bölgelerinde) | Precision |
|------|--------|------------------------------------|-----------|
| Doğrulama | 0,725 (29/40) | 0,300 (45/150) | 0,392 |
| **Test** | **0,667 (54/81)** | **0,350 (105/300)** | **0,340** |

## 5. Tartışma

### 5.1 H2 neden tutmadı?

Test kümesindeki hata örneklerinde dört neden öne çıkıyor:

1. **Parçalı bölütleme.** Bulanık kırpıntılarda tek bir çatlak çok sayıda kısa parçaya
   bölünüyor. Uç sayısı şişiyor ve çatlak timsah sırtı sanılıyor.
2. **Seyrek bölütleme.** Silik timsah sırtı ağının yalnızca bir kolu yakalanıyor ve geriye
   düz bir çatlak gibi görünen bir parça kalıyor.
3. **Çatlak olmayan yapılar.** Şerit çizgisi, yaya geçidi, bordür ve araç kaputu
   bölütlemeye giriyor.
4. **Perspektif ve etiket belirsizliği.** Yolun kenarındaki boyuna çatlaklar görüntüde
   yataya yakın görünüyor. Bazı kutularda birden çok tür bir arada bulunuyor.

Kurallar, iskeletin geometrisi doğru olduğu sürece anlamlıdır. RDD'nin uzaktan çekilmiş
600×600 görüntülerinde ise bölütlemenin kendisi bu doğruluğu sağlayamıyor. Perspektifi
hesaba katan bir doğrultu kuralı da denendi (kaçış noktasına göre beklenen boyuna doğrultu).
Boyuna/enine ayrımını yalnızca %73'ten %76'ya çıkardığı için kullanılmadı.

### 5.2 Tam görüntüde tür kararı

Tür kuralları RDD kırpıntılarında mutlak sayılarla ayarlandı. 480×320'lik tam görüntüde tek
bir çatlak da kıvrılıp dallandığı için timsah sırtı kararı gereğinden sık çıkıyor: CFD
doğrulama görüntülerinin %64'ü timsah sırtı olarak sınıflandı.

Ölçekten bağımsız bir kural (100 px iskelet başına kesişim) denendi ama sorunu çözmedi.
Tür puanını skordan çıkarmak da denendi: CFD'deki düzey dağılımı neredeyse aynı kaldı, ama
bölütleme hatasına dayanıklılık %59'dan %51'e düştü. Elle etiket olmadan iki seçenekten
birinin daha iyi olduğu gösterilemediği için skor ilk tasarlandığı haliyle bırakıldı.

### 5.3 Ölçek ve çekim koşulları

İşlem hattı, asfaltın yukarıdan ve yakından çekildiği fotoğraflar için tasarlandı (CFD
gibi). RDD'nin araç kamerasıyla çekilmiş geniş sahnelerine uygulanınca araçlar, şerit
çizgileri ve ufuk da çatlak sanılıyor; 2.829 görüntünün 2.532'si timsah sırtı çıktı.
Hattın doğru kullanımı için fotoğraf, telefon yere paralel tutularak, yaklaşık 1–1,5 m
yükseklikten ve kadrajda yalnızca asfalt olacak şekilde çekilmelidir.

### 5.4 Deney kuralından tek sapma

Çukur tespitinde test kümesi bir kez, tarama yapılmadan önce elle seçilmiş ön ayarla
yanlışlıkla ölçüldü (recall 0,494, yanlış alarm 0,227). Bölüm 4.4'teki sonuç, ayar yalnızca
doğrulama kümesine göre seçildikten sonra yapılan ikinci ölçümdür. İki sonuç da
`scripts/cukur_degerlendir.py` tarafından raporlanır.

### 5.5 Olası iyileştirmeler

Bunlar proje kapsamı dışında bırakıldı:

- RDD için daha yüksek çözünürlüklü kırpma ya da görüntü başına uyarlanan bölütleme ölçeği.
- Şerit çizgisi gibi açık renkli, düz yapıların ayrıca bastırılması.
- Çukur tespitinde kırpıntı kenarına dayanan bileşenlerin elenmesi.
- Elle etiketlenmiş bir saha kümesiyle şiddet skorunun insan değerlendirmesiyle
  karşılaştırılması (öneri formundaki H3 saha testi).
- Elle ölçülmüş bir kalibrasyon nesnesiyle piksel–mm dönüşümü yapılıp çatlak genişliğinin
  skora katılması.

## 6. Sonuç

Klasik yöntemlerle yapılan çatlak bölütlemesi, yakından çekilmiş asfalt fotoğraflarında
hedefin belirgin şekilde üzerinde bir başarı verdi (F1 0,76).

İskelet geometrisine dayanan eğitimsiz tür kuralları şans düzeyinin çok üzerinde kaldı
(%61), ancak uzaktan çekilmiş, düşük çözünürlüklü RDD görüntülerinde hedefe ulaşamadı.
Darboğaz kuralların kendisinden çok, bu görüntülerde bölütlemenin iskelet geometrisini doğru
verememesi.

Hasar şiddeti skoru açıklanabilir bir puan tablosuyla üretiliyor ve görüntü başına 0,1
saniyenin altında çalışıyor. Elle etiketli saha verisi toplanamadığı için skorun insan
değerlendirmesiyle uyumu ölçülemedi; bu, çalışmanın en önemli eksiği olarak kalıyor.

## Şekiller

| No | İçerik | Üreten betik | Dosya (`outputs/`) |
|----|--------|--------------|--------------------|
| 1 | İşlem hattının adımları | `scripts/rapor_sekilleri.py` | `rapor/hat_adimlari.png` |
| 2 | H1: en iyi ve en kötü test görüntüleri | `scripts/bolutleme_degerlendir.py` | `bolutleme_degerlendirme/en_iyi_en_kotu.png` |
| 3 | Ön işleme adımları ve filtre karşılaştırması | `scripts/on_isleme_karsilastir.py` | `on_isleme/adimlar.png`, `filtre_karsilastirma.png` |
| 4 | Bölütleme yöntemleri | `scripts/bolutleme_karsilastir.py` | `bolutleme/yontemler.png` |
| 5 | Toleransın etkisi | `scripts/metrik_sina.py` | `metrikler/tolerans.png` |
| 6 | RDD2022 kırpılmış bölge örnekleri | `scripts/rdd2022_hazirla.py` | `rdd2022_hazirlama/ornekler.png` |
| 7 | İskelet ölçüleri ve doğrultu dağılımı | `scripts/iskelet_analizi.py` | `iskelet_analizi/ornekler.png`, `yon_dagilimi.png` |
| 8 | H2: karışıklık matrisi ve hata örnekleri | `scripts/siniflandirma_degerlendir.py` | `siniflandirma_degerlendirme/karisiklik.png`, `hatalar.png` |
| 9 | Hasar şiddeti örnekleri | `scripts/siddet_incele.py` | `hasar_siddeti/ornekler.png` |
| 10 | Analiz raporu örneği | `scripts/analiz.py` | `analiz/<ad>_rapor.png` |
| 11 | H4: çukur tespiti örnekleri | `scripts/cukur_degerlendir.py` | `cukur_tespiti/ornekler.png` |

## Kaynaklar

1. Y. Shi, L. Cui, Z. Qi, F. Meng, Z. Chen, "Automatic Road Crack Detection Using Random
   Structured Forests," *IEEE Transactions on Intelligent Transportation Systems*, 17(12),
   2016. (CrackForest veri kümesi)
2. D. Arya, H. Maeda, S. K. Ghosh, D. Toshniwal, Y. Sekimoto, "RDD2022: A multi-national
   image dataset for automatic Road Damage Detection," arXiv:2209.08538, 2022.
3. T. Y. Zhang, C. Y. Suen, "A Fast Parallel Algorithm for Thinning Digital Patterns,"
   *Communications of the ACM*, 27(3), 1984.
4. ASTM D6433, *Standard Practice for Roads and Parking Lots Pavement Condition Index
   Surveys*.
5. R. C. Gonzalez, R. E. Woods, *Digital Image Processing*, Pearson.
6. YZM209 ders slaytları (ders2–ders11).
