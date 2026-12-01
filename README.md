# Yol Çatlak Analizi

**Klasik Görüntü İşleme ile Yol Yüzeyi Çatlaklarının Tespiti, Türlerinin Sınıflandırılması ve
Hasar Şiddetinin Ölçülmesi**

YZM209 Sayısal Görüntü İşleme dersi dönem projesi (2026-2027 Güz).

Telefonla çekilmiş bir asfalt görüntüsünden çatlak maskesi, çatlak türü (boyuna, enine,
timsah sırtı) ve hasar şiddeti skoru üretir. Derin öğrenme ya da eğitim gerektiren bir
sınıflandırıcı kullanılmaz; tüm adımlar klasik görüntü işleme yöntemleriyle yapılır.

## Sonuç özeti

| Hedef | Ölçüt | Sonuç | Durum |
|-------|-------|-------|-------|
| H1 Bölütleme (CFD) | F1 ≥ 0,60 | test F1 0,759 (2 px tolerans) | sağlandı |
| H2 Tür sınıflandırma (RDD2022) | doğruluk ≥ %75, ≥ 300 bölge | test doğruluk 0,607 (300 bölge) | sağlanamadı |
| H3 Hasar şiddeti (İstanbul) | uyum ≥ %70, < 1 sn | süre ~90 ms; uyum fotoğraflar bekleniyor | bekliyor |
| H4 Çukur tespiti (ek) | recall ≥ %60 | test recall 0,667 (yanlış alarm 0,350) | sağlandı |

Rapor taslağı: [docs/rapor.md](docs/rapor.md) · Sunum taslağı: [docs/sunum.md](docs/sunum.md) ·
Görevler: [ROADMAP.md](ROADMAP.md)

## İşlem hattı

1. **Ön işleme:** gri ton, Gauss 7×7 (histogram eşitleme denendi, kontrastı düşürdü)
2. **Bölütleme:** black-hat (elips 15) + ortalama + 2,5·std eşiği (Otsu, adaptif eşik ve
   Canny karşılaştırıldı)
3. **Temizleme:** kapama, gruplamalı bağlı bileşen filtresi
4. **Analiz:** delik doldurma, iskelet, uç ve kesişim noktaları, uzunluk, baskın doğrultu,
   yön tutarlılığı, Euler sayısı
5. **Sınıflandırma:** kural tabanlı tür ve 3 düzeyli hasar şiddeti skoru
6. **Ek:** çukur tespiti (koyu bölge, delik doldurma, açma, doluluk)

## Kullanım

Tek bir fotoğrafı ya da bir klasörü analiz etmek için:

```powershell
.\.venv\Scripts\python.exe scripts\analiz.py foto.jpg
.\.venv\Scripts\python.exe scripts\analiz.py fotograflar\ --cikti outputs\analiz
```

Her görüntü için `<ad>_rapor.png` (görüntü, maske, iskelet, tür ve şiddet) ve tüm görüntüler
için `sonuclar.csv` üretilir. Görüntü önce kısa kenarı 320 px olacak şekilde küçültülür,
çünkü parametreler bu ölçekte seçildi. Süre görüntü başına yaklaşık 15–30 ms; 12 MP'lik bir
telefon fotoğrafı yaklaşık 90 ms'de işlenir.

Hat, asfaltın **yukarıdan ve yakından** çekildiği fotoğraflar için tasarlandı (CrackForest
gibi). Araç kamerasıyla çekilmiş geniş yol sahnelerinde araçlar, şerit çizgileri ve ufuk da
çatlak sanılır.

Hasar şiddeti puan tablosu (bkz. `src/yol_catlak/siddet.py`): uzunluk, yoğunluk ve dallanma
0–2 puan, timsah sırtı türü 1 puan verir. Toplam 0–2 düşük, 3–5 orta, 6–8 yüksek.

## Sonuçlar

### H1: Çatlak bölütleme (CrackForest)

Parametreler 39 görüntülük doğrulama kümesinde seçildi, ölçüm 79 görüntülük test
kümesinde yapıldı. Hedef: F1 ≥ 0,60.

| Küme | Tolerans | Precision | Recall | F1 |
|------|----------|-----------|--------|----|
| Doğrulama | 2 px | 0,861 | 0,707 | 0,777 |
| **Test** | **2 px** | **0,849** | **0,686** | **0,759** |
| Test | 0 px | 0,587 | 0,507 | 0,544 |

Görüntü başına işlem süresi yaklaşık 4 ms (480×320). Seçilen hat: Gauss 7×7 → black-hat
(elips 15×15) → ortalama + 2,5·std eşiği → kapama 3×3 → gruplamalı bileşen filtresi
(bkz. `src/yol_catlak/hat.py`). Yeniden üretmek için:

```powershell
.\.venv\Scripts\python.exe scripts\bolutleme_tara.py         # doğrulamada parametre taraması
.\.venv\Scripts\python.exe scripts\bolutleme_degerlendir.py  # test kümesinde ölçüm
```

### H2: Çatlak türü sınıflandırma (RDD2022 Czech)

Kural tabanlı, eğitimsiz sınıflandırıcı (bkz. `src/yol_catlak/siniflandirma.py`). Kurallar
sırayla uygulanır:

1. **Timsah sırtı:** (kesişim ≥ 5 veya uç ≥ 40) ve yön tutarlılığı ≤ 0,5
2. **Enine:** baskın doğrultu yataydan ≤ 20° sapıyor
3. **Boyuna:** geri kalanlar

Bölütleme ölçeği ve eşikler 150 bölgelik doğrulama kümesinde seçildi. Ölçüm 300 bölgelik
test kümesinde bir kez yapıldı. Hedef: doğruluk ≥ %75. **Hedefe ulaşılamadı.**

| Küme | Bölge | Doğruluk | %95 güven aralığı |
|------|-------|----------|-------------------|
| Doğrulama | 150 | 0,660 | 0,584–0,736 |
| **Test** | **300** | **0,607** | **0,551–0,662** |

Test karışıklık matrisi (satır = gerçek, sütun = tahmin):

| | boyuna | enine | timsah |
|---|---|---|---|
| **boyuna** | 58 | 26 | 14 |
| **enine** | 20 | 59 | 19 |
| **timsah** | 16 | 19 | 65 |

Dört test bölgesinde maske boş çıktı ve bunlar yanlış sayıldı. Bölge başına süre ortalama
3,5 ms. Şans düzeyi %33.

Başlıca hata nedenleri:

- **Parçalı bölütleme:** bulanık kırpıntılarda tek bir çatlak çok sayıda kısa parçaya
  bölünüyor. Uç sayısı şişiyor ve boyuna ya da enine çatlak timsah sırtı sanılıyor.
- **Seyrek bölütleme:** silik timsah sırtı ağının yalnızca bir parçası yakalanıyor. Kalan
  parça düz bir çatlak gibi görünüyor.
- **Çatlak olmayan yapılar:** şerit çizgisi, yaya geçidi, bordür ve kaput kenarı
  bölütlemeye giriyor ve baskın doğrultuyu belirliyor.
- **Perspektif ve etiket belirsizliği:** yolun kenarındaki boyuna çatlaklar görüntüde
  yataya yakın görünüyor. Bazı kutularda birden çok tür bir arada bulunuyor.

Öneri formunda timsah sırtı için Euler sayısı ve kapalı hücre ölçütü öngörülmüştü. Bu
çözünürlükte bölütleme hücreleri kapatamadığı için ölçüt kullanılamadı (hücre sayısı üç
sınıfta da medyan 0). Yerine kesişim ve uç sayısı kullanıldı.

```powershell
.\.venv\Scripts\python.exe scripts\siniflandirma_tara.py         # doğrulamada ayar taraması
.\.venv\Scripts\python.exe scripts\siniflandirma_degerlendir.py  # test kümesinde ölçüm
```

### H3: Hasar şiddeti saha testi (İstanbul)

**Fotoğraflar bekleniyor.** Hedef: en az 40 fotoğrafta elle verilen 3 düzeyli etiketle uyum
≥ %70 ve görüntü başına süre < 1 sn. Skorun sınırları fotoğraflardan önce belirlendi ve
saha testinde değiştirilmez. Fotoğraflar etiketlendikten sonra:

```powershell
.\.venv\Scripts\python.exe scripts\saha_testi.py
```

Betik uyumu, komşu uyumu (en fazla bir düzey fark), karışıklık matrisini ve süreyi
`outputs/saha_testi/` altına yazar. Süre ölçütü şimdiden sağlanıyor: 12 MP'lik bir fotoğraf
yaklaşık 90 ms'de işleniyor.

Bilinen risk: tür kuralları RDD kırpıntılarında ayarlandı. Tam görüntüde tek bir çatlak da
kıvrılıp dallandığı için timsah sırtı kararı gereğinden sık çıkıyor (CFD doğrulamada
görüntülerin %64'ü). Timsah türü skora 1 puan eklediğinden tek çatlaklı fotoğraflar
düşükten ortaya kayabilir. Ölçekten bağımsız bir timsah kuralı denendi ama sorunu çözmedi.
Asıl ölçüt değiştirilmedi. Betik ikincil analiz olarak skoru bir de tür puanı olmadan
(0–2 düşük, 3–4 orta, 5–6 yüksek) hesaplar ve iki uyumu birlikte raporlar.

### H4 (ek hedef): Çukur tespiti (RDD2022 Czech)

Koyu bölge eşiği → kapama ve delik doldurma → açma (ince çatlakları siler) → alan, doluluk
ve çevresine göre koyuluk ölçütüyle bileşen seçimi (bkz. `src/yol_catlak/cukur.py`).
Negatif örnek olarak çatlak bölgeleri kullanıldı. Eşikler doğrulamada recall − yanlış alarm
oranı en yüksek olacak şekilde seçildi. Hedef: recall ≥ %60.

| Küme | Recall | Yanlış alarm (çatlak bölgelerinde) | Precision |
|------|--------|------------------------------------|-----------|
| Doğrulama | 0,725 (29/40) | 0,300 (45/150) | 0,392 |
| **Test** | **0,667 (54/81)** | **0,350 (105/300)** | **0,340** |

Recall hedefi sağlandı, ancak yanlış alarm oranı yüksek. Yanlış alarmların çoğu kırpıntı
kenarına dayanan büyük koyu alanlardan geliyor: araç, gölge, bordür, yolun koyu yarısı.

Dürüstlük notu: test kümesi bir kez, tarama yapılmadan önce elle seçilmiş ön ayarla
yanlışlıkla ölçüldü (recall 0,494, yanlış alarm 0,227). Yukarıdaki sonuç, ayar yalnızca
doğrulama kümesine göre seçildikten sonra yapılan ikinci ölçümdür. İki sonuç da
`scripts/cukur_degerlendir.py` tarafından raporlanır.

```powershell
.\.venv\Scripts\python.exe scripts\cukur_degerlendir.py --yalniz-tarama  # doğrulamada tarama
.\.venv\Scripts\python.exe scripts\cukur_degerlendir.py                  # test ölçümü
```

## Kurulum (Windows)

Gerekenler: [Python 3.13](https://www.python.org/downloads/) ve Git.

```powershell
git clone https://github.com/abugrakskn/yol-catlak-analizi.git
cd yol-catlak-analizi
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

PowerShell betik çalıştırmayı engellerse sanal ortamı etkinleştirmeden önce bir kez şunu
çalıştırın:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Klasör yapısı

```
src/yol_catlak/   işlem hattının modülleri
scripts/          veri hazırlama ve deney betikleri
docs/             rapor ve sunum taslakları, İstanbul çekim rehberi
notebooks/        denemeler ve görselleştirmeler
data/             veri kümeleri (repoya girmez)
outputs/          ara adım görüntüleri ve sonuçlar (repoya girmez)
```

## Veri

Veri kümeleri lisansları ve boyutları nedeniyle repoya eklenmez. Hepsi `data/` altına indirilir.

| Veri kümesi | Kullanım | Kaynak |
|-------------|----------|--------|
| CrackForest (CFD) | Piksel düzeyinde bölütleme değerlendirmesi (H1) | https://github.com/cuilimeng/CrackForest-dataset |
| RDD2022 (küçük alt küme) | Çatlak türü sınıflandırma (H2), çukur tespiti (H4) | https://github.com/sekilab/RoadDamageDetector |
| İstanbul test kümesi | Hasar şiddeti saha testi (H3) | Proje kapsamında çekiliyor ([rehber](docs/istanbul_test_kumesi.md)) |

### CrackForest (CFD)

118 etiketli görüntü (480×320). Arşiv yaklaşık 10 MB'tır. Veri yalnızca ticari olmayan
araştırma amacıyla kullanılabilir.

```powershell
New-Item -ItemType Directory -Force data\raw
Invoke-WebRequest https://github.com/cuilimeng/CrackForest-dataset/archive/refs/heads/master.zip -OutFile data\raw\CrackForest-dataset-master.zip
Expand-Archive data\raw\CrackForest-dataset-master.zip -DestinationPath data\raw
.\.venv\Scripts\python.exe scripts\cfd_hazirla.py
```

Betik `.mat` etiketlerini PNG maskeye çevirir (`data/cfd/masks/`, 255 = çatlak). Ayrıca
görüntüleri sabit tohumla (42) ikiye ayırır:

- `val.txt`: 39 görüntü, parametre ayarı için.
- `test.txt`: 79 görüntü, yalnızca nihai F1 ölçümü için.

Etiketi olmayan görüntüler (201–208, 301–329) atlanır.

### RDD2022 (yalnızca Czech)

RDD2022'nin tamamı yaklaşık 13 GB'tır. Projede yalnızca Çek Cumhuriyeti eğitim verisi
kullanılır: 2.829 görüntü (600×600) ve Pascal VOC kutu etiketleri. Veri CC BY 4.0
lisanslıdır. Eski ülke bazlı S3 bağlantıları erişime kapalı olduğu için betik figshare'deki
12,6 GB'lık arşivden HTTP Range istekleriyle yalnızca `Czech.zip`'i (245 MB) indirir.

```powershell
.\.venv\Scripts\python.exe scripts\rdd2022_indir.py
.\.venv\Scripts\python.exe scripts\rdd2022_hazirla.py
```

`rdd2022_hazirla.py` kutuları kırpar (`data/rdd2022/bolgeler/<sinif>/`) ve etiketleri
`data/rdd2022/bolgeler.csv` dosyasına yazar. Kırpılan bölgelerin sınıf ve küme dağılımı:

| Sınıf (RDD2022 kodu) | Doğrulama | Test |
|----------------------|-----------|------|
| boyuna (D00) | 50 | 100 |
| enine (D10) | 50 | 100 |
| timsah sırtı (D20) | 50 | 100 |
| çukur (D40, H4 için) | 40 | 81 |

Kısa kenarı 20 pikselden ya da uzun kenarı 40 pikselden küçük kutular atılır. Çatlak
sınıflarından sabit tohumla (42) 150'şer kutu seçilir.

### İstanbul test kümesi

En az 40 telefon fotoğrafı, her biri elle düşük / orta / yüksek olarak etiketlenir. Çekim
kuralları ve etiketleme rehberi: [docs/istanbul_test_kumesi.md](docs/istanbul_test_kumesi.md).
Fotoğraflar `data/istanbul/fotograflar/` klasörüne konur, sonra:

```powershell
.\.venv\Scripts\python.exe scripts\istanbul_hazirla.py
```

Betik `data/istanbul/etiketler.csv` şablonunu oluşturur. Etiketler doldurulduktan sonra
tekrar çalıştırıldığında eksik ya da hatalı etiketleri ve düzey dağılımını raporlar.
