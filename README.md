# Yol Çatlak Analizi

**Klasik Görüntü İşleme ile Yol Yüzeyi Çatlaklarının Tespiti, Türlerinin Sınıflandırılması ve
Hasar Şiddetinin Ölçülmesi**

YZM209 Sayısal Görüntü İşleme dersi dönem projesi (2026-2027 Güz).

Telefonla çekilmiş bir asfalt görüntüsünden çatlak maskesi, çatlak türü (boyuna, enine,
timsah sırtı) ve hasar şiddeti skoru üretir. Derin öğrenme ya da eğitim gerektiren bir
sınıflandırıcı kullanılmaz; tüm adımlar klasik görüntü işleme yöntemleriyle yapılır.

## İşlem hattı

1. **Ön işleme:** gri ton, histogram eşitleme, medyan / Gauss filtre
2. **Bölütleme:** black-hat, adaptif eşikleme / Otsu, Canny
3. **Temizleme:** açma, kapama
4. **Analiz:** iskelet, bağlı bileşenler, yön, kesişim noktaları, Euler sayısı
5. **Sınıflandırma:** kural tabanlı tür ve hasar şiddeti skoru

Görevlerin planı ve durumu: [ROADMAP.md](ROADMAP.md).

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
| İstanbul test kümesi | Hasar şiddeti saha testi (H3) | Proje kapsamında toplanacak |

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

### RDD2022

Hazırlama adımları `data/rdd2022-alt-kume` görevinde eklenecek. Veri kümesinin tamamı
yaklaşık 13 GB'tır; yalnızca seçilen alt küme indirilecektir.
