# ROADMAP

Her satır bir görev = bir branch. Branch bitince `git merge --no-ff` ile `main`'e alınır.
Durum: ⬜ bekliyor · 🟨 sürüyor · ✅ bitti · ✖ kapsamdan çıkarıldı

## Hafta 0–1 · Altyapı

| # | Branch | Ne yapılacak | Ders | Hedef | Durum |
|---|--------|--------------|------|-------|-------|
| 1 | `chore/proje-kurulumu` | Python kurulumu, `.venv`, `requirements.txt`, klasör yapısı, `.gitignore`, README iskeleti | — | — | ✅ |
| 2 | `data/cfd-hazirlama` | CrackForest'i indirme talimatı, `.mat` etiketlerini PNG maskeye çevirme, doğrulama/test ayrımı, görüntü+maske görselleştirme | ders2 | H1 | ✅ |

## Hafta 1–3 · H1: Bölütleme (CFD'de F1 ≥ 0,60)

| # | Branch | Ne yapılacak | Ders | Durum |
|---|--------|--------------|------|-------|
| 3 | `feature/on-isleme` | Gri ton, histogram eşitleme, medyan/Gauss; filtre ve maske boyutu karşılaştırması | ders4, 5, 6, 8 | ✅ |
| 4 | `eval/bolutleme-metrikleri` | Piksel düzeyinde precision/recall/F1 (toleranslı ve toleranssız) ölçen değerlendirme kodu | — | ✅ |
| 5 | `feature/catlak-bolutleme` | Black-hat ile koyu ince yapıları vurgulama; Otsu, adaptif eşik ve Canny seçenekleri | ders9, 10, 11 | ✅ |
| 6 | `feature/morfolojik-temizleme` | Açma, kapama, alan ve uzama ölçütüyle küçük bileşenleri atma | ders11 | ✅ |
| 7 | `eval/bolutleme-degerlendirme` | Doğrulama kümesinde parametre taraması, test kümesinde nihai F1, hata örnekleri | — | ✅ |

## Hafta 4–6 · H2: Tür sınıflandırma (≥ 300 bölgede doğruluk ≥ %75)

| # | Branch | Ne yapılacak | Ders | Durum |
|---|--------|--------------|------|-------|
| 8 | `data/rdd2022-alt-kume` | RDD2022'den yalnızca seçilen ülke(ler)i indirme, D00/D10/D20 kutularını kırpma, dengeli ≥ 300 bölge | — | ✅ |
| 9 | `feature/iskelet-analizi` | İnceltme, bağlı bileşenler, uzunluk, baskın yön, uç ve kesişim noktaları, Euler sayısı | ders9, 11 | ✅ |
| 10 | `feature/catlak-turu-siniflandirma` | RDD kırpıntıları için bölütleme ölçeğinin (filtre, SE, eşik) doğrulamada ayarlanması; boyuna / enine / timsah sırtı kuralları ve her kuralın gerekçesi | ders10, 11 | ✅ |
| 11 | `eval/siniflandirma-degerlendirme` | Karışıklık matrisi, sınıf bazında doğruluk, yanlış sınıflanan örneklerin analizi | — | ✅ |

## Hafta 7–8 · H3: Hasar şiddeti ve saha testi (uyum ≥ %70, < 1 sn/görüntü)

| # | Branch | Ne yapılacak | Ders | Durum |
|---|--------|--------------|------|-------|
| 12 | `feature/hasar-siddet-skoru` | Uzunluk, yoğunluk, dallanma ve türden 3 düzeyli (düşük/orta/yüksek) skor | — | ✅ |
| 13 | `feature/islem-hatti-cli` | Tek komutla görüntü → maske, tür, skor ve görsel rapor; süre ölçümü | — | ✅ |
| 14 | `data/istanbul-test-kumesi` | ≥ 40 fotoğraf, çekim kuralları, elle 3 düzeyli etiket dosyası. Kapsamdan çıkarıldı (01.12.2026, zaman yetersizliği); rehber ve betik kaldırıldı | — | ✖ |
| 15 | `eval/saha-testi` | Skor–etiket uyumu, işlem süresi, RDD2022 ile karşılaştırma. Saha testi kapsamdan çıkarıldı; süre ölçümü `feature/islem-hatti-cli`'de yapıldı | — | ✖ |

## Hafta 9–10 · H4 (opsiyonel): Çukur tespiti (recall ≥ %60)

| # | Branch | Ne yapılacak | Ders | Durum |
|---|--------|--------------|------|-------|
| 16 | `feature/cukur-tespiti` | Koyu kapalı bölgeler, delik doldurma, doluluk, çevreye göre koyuluk; RDD2022 D40 recall | ders10, 11 | ✅ |

## Hafta 10+ · Teslim

| # | Branch | Ne yapılacak | Durum |
|---|--------|--------------|-------|
| 17 | `docs/rapor-ve-sunum` | README'nin son hali, rapor için şekiller ve tablolar, sunum | ✅ |

## Önerilen sıradan farklar

- **`data/veri-kumesi-hazirlama` ikiye ayrıldı.** CFD ilk haftada lazım, RDD2022 ise
  4. haftada lazım. Ayrı branch'ler hem işleri küçültüyor hem de büyük indirmeyi
  gerçekten ihtiyaç olduğu zamana bırakıyor.
- **`eval/bolutleme-metrikleri` eklendi ve öne alındı.** Bölütlemeyi yazarken parametreleri
  karşılaştırmak için F1'i şimdiden ölçebilmemiz gerekiyor. Toleranslı F1 de var, çünkü
  CFD'nin elle çizilmiş etiketleri 1–2 piksel kayık olabiliyor ve CFD'yi kullanan
  çalışmalar genellikle 2 piksel tolerans kullanıyor. Raporda iki sonucu da vereceğiz.
- **`feature/islem-hatti-cli` eklendi.** H3'teki "< 1 sn/görüntü" ölçütü ve saha testi için
  tüm adımları tek komutta çalıştıran bir giriş noktası gerekiyor.
- **Saha testi kapsamdan çıkarıldı (01.12.2026).** İstanbul fotoğraflarını çekip elle
  etiketlemeye zaman kalmadığı için 14. ve 15. görevler çıkarıldı. H3'ün süre ölçütü
  sağlandı; elle etiketle uyum ölçütü ölçülemedi. Şiddet skoru, etiket gerektirmeyen
  kontrollerle sınandı (`scripts/siddet_incele.py`).
