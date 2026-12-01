# CLAUDE.md — Yol Çatlak Analizi (YZM209 dönem projesi)

Bu dosya, bu depoda çalışan Claude için kalıcı talimatlardır. Her oturumun başında oku ve uy.

## Proje

**Başlık:** Klasik Görüntü İşleme ile Yol Yüzeyi Çatlaklarının Tespiti, Türlerinin
Sınıflandırılması ve Hasar Şiddetinin Ölçülmesi
**Ders:** YZM209 Sayısal Görüntü İşleme, 2026-2027 Güz (bireysel proje)
**Kaynaklar:** öneri formu ve ders slaytları `D:\School\Sayısal Görüntü İşleme` klasöründe
(`Proje_Oneri_Formu_Ahmet_Bugra_Keskin.docx`, `ders2`–`ders11` .pptx).
Derin öğrenme, Haar Cascade (ders12) ve MediaPipe (ders13) slaytları **kapsam dışı**.

### İşlem hattı

1. **Ön işleme:** gri ton, histogram eşitleme, medyan / Gauss filtre
2. **Bölütleme:** black-hat, adaptif eşikleme / Otsu, Canny
3. **Temizleme:** açma, kapama, küçük bileşenlerin atılması
4. **Analiz:** inceltme (iskelet), bağlı bileşenler, yön, kesişim noktaları, Euler sayısı
5. **Sınıflandırma:** kural tabanlı tür (boyuna / enine / timsah sırtı) + hasar şiddeti skoru
6. **Ek hedef (süre kalırsa):** çukur (D40) tespiti

### Hedefler ve başarı ölçütleri (öneri formundan)

| # | Hedef | Başarı ölçütü | Hafta |
|---|-------|---------------|-------|
| H1 | Ön işleme + çatlak bölütleme | CrackForest (CFD) piksel etiketlerinde F1 ≥ 0,60 | 1–3 |
| H2 | İskelet tabanlı kural sınıflandırıcı | RDD2022'den ≥ 300 çatlak bölgesinde doğruluk ≥ %75 | 4–6 |
| H3 | Hasar şiddeti skoru + İstanbul test kümesi | ≥ 40 fotoğrafta 3 düzeyli elle etiketle uyum ≥ %70; görüntü başına < 1 sn | 7–8 |
| H4 | Ek: çukur tespiti | RDD2022 çukur örneklerinde recall ≥ %60 | 9–10 (opsiyonel) |

**Kapsam değişikliği (01.12.2026):** H3'ün İstanbul saha testi (fotoğraf çekme ve elle
etiketleme) kullanıcının zamanı olmadığı için kapsamdan çıkarıldı. H3'te yalnızca süre
ölçütü ve etiket gerektirmeyen kontroller raporlanır. Kullanıcıdan fotoğraf isteme.

Özgünlük iddiası: tür kararı **eğitim gerektirmeyen, her biri geometrik bir ölçüye dayanan
kurallarla** verilir (baskın yön → boyuna/enine; kesişim sayısı + kapalı hücreler / Euler
sayısı → timsah sırtı) ve yalnızca etiket değil şiddet skoru da üretilir.

### Ders konusu ↔ proje adımı

| Slayt | Konu | Projede |
|-------|------|---------|
| ders2, ders4 | NumPy matrisleri, renk uzayları, gri ton | Görüntü okuma, gri tona çevirme |
| ders5 | Yoğunluk dönüşümleri (kontrast germe, gamma, log) | Düşük kontrastlı/gölgeli görüntüler |
| ders6 | Histogram, histogram eşitleme | Kontrast iyileştirme |
| ders7 | Konvolüsyon | Filtrelerin temeli |
| ders8 | Ortalama, medyan, Gauss filtre | Asfalt dokusu gürültüsünü bastırma |
| ders9 | Gradyan, Sobel, Prewitt, Laplacian, Canny | Kenar tabanlı bölütleme, yön ölçümü |
| ders10 | İkili, Otsu, adaptif eşikleme | Çatlak piksellerini ayırma |
| ders11 | Aşındırma, genleşme, açma, kapama, top/black-hat, inceltme, bağlı bileşenler, delik doldurma | Vurgulama, temizleme, iskelet, analiz |

Slaytta olmayan bir yöntem (ör. CLAHE, Hough) kullanılacaksa önce kullanıcıya söyle,
neden gerektiğini ve hangi ders konusunun uzantısı olduğunu açıkla.

## Kısıtlar

- **Sadece klasik görüntü işleme.** Derin öğrenme, hazır eğitilmiş model veya eğitim
  gerektiren sınıflandırıcı (SVM, karar ağacı, random forest vb.) yok. Kurallar ve eşikler
  elle, gerekçesiyle seçilir. Parametre ayarı için doğrulama alt kümesinde ızgara taraması
  yapılabilir; test kümesine bakarak ayar yapılmaz.
- **Teknoloji:** Python + OpenCV, NumPy, scikit-image, matplotlib (gerekirse SciPy).
  Windows, proje içinde `.venv` sanal ortamı.
- **Veri:** CrackForest (CFD) ve RDD2022'nin küçük bir alt kümesi (RDD2022 ~13 GB, tamamını
  indirme). Veri kümeleri, çıktı görüntüleri ve büyük dosyalar repoya girmez
  (`.gitignore`). İndirme adımları README'de yazılı olmalı.
- **Kullanıcının çalıştığı şirketin verisi, kodu veya yöntemi hiçbir şekilde kullanılmaz.**
- İletişim dili Türkçe. Kod içi adlar İngilizce ya da Türkçe olabilir ama tutarlı olmalı;
  yorumlar ve docstring'ler Türkçe.

## Çalışma şekli

**Güncel mod (30.11.2026'dan beri):** Kullanıcı şirket işine odaklandığı için projeyi Claude
geliştiriyor; öncelik projeyi bitirip teslim etmek. Kullanıcı sonra kendisi tekrar yapacak.

- ROADMAP'teki görevleri sırayla, **her turda bir görev (aşama)** olacak şekilde yap.
  Büyük adımlar atma.
- Her aşamanın sonunda kısa bir **rapor** ver: ne yapıldı, hangi ders konusu kullanıldı,
  parametreler neden seçildi, sonuç görselleri nerede (`outputs/`), ölçüm sonuçları.
- Kod okunabilir ve sade olsun, Türkçe docstring'lerle anlaşılır kalsın. Kullanıcı sonra
  kodu okuyup kendisi yeniden yazacak.
- **Kapsamı büyütme.** Planın dışına çıkma; basit ve işini gören çözüm yeterli.
- Parametre seçimlerinin gerekçesini kodda veya raporda kısaca yaz.

## Git kuralları

- Proje klasörü: `D:\Projects\School\yol-catlak-analizi`.
- **Her görev ayrı bir branch'te** yapılır; bitince `git merge --no-ff` ile `main`'e
  alınır. **`main`'e doğrudan commit atılmaz.**
- Branch adları: küçük harf, kelimeler tireyle, türe göre önek:
  `feature/` (yeni işlev), `data/` (veri hazırlama), `eval/` (deney ve ölçüm),
  `fix/` (hata düzeltme), `docs/` (dokümantasyon), `chore/` (kurulum, yapılandırma).
  Örnek: `feature/catlak-bolutleme`.
- Bir branch'te **yalnızca adıyla ilgili** iş yapılır. Başka bir iş çıkarsa not al ve yeni
  bir branch'e bırak.
- Commit mesajları **Conventional Commits, Türkçe**: kısa açıklayıcı başlık
  (ör. `feat: adaptif eşikleme ile çatlak bölütleme eklendi`), gerekirse gövdede neyin
  neden yapıldığı. Commit'ler küçük ve tek amaçlı.
- **Commit, merge ve push öncesi** ne yapılacağını söyle ve **onay al**.
- GitHub'a ekleme işini kullanıcı yapar; remote bağlamak gerektiğinde adımları anlat.
- Görevlerin sırası ve durumu `ROADMAP.md`'de; bir görev bitince oradaki durumu güncelle.

## Ortam notları

- Python 3.13.17 kurulu; proje ortamı `.venv` (komutlar `.\.venv\Scripts\python.exe` ile).
- Git kurulu; remote: `origin` → `https://github.com/abugrakskn/yol-catlak-analizi.git`.
