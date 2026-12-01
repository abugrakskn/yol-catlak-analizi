# Sunum taslağı (yaklaşık 10 dakika, 12 slayt)

Her slayt için başlık, içerik ve kullanılacak şekil. Şekil numaraları `docs/rapor.md`
dosyasındaki "Şekiller" tablosuyla aynıdır.

---

**1. Başlık**
- Klasik Görüntü İşleme ile Yol Yüzeyi Çatlaklarının Tespiti, Türlerinin Sınıflandırılması
  ve Hasar Şiddetinin Ölçülmesi
- YZM209, ad soyad, tarih

**2. Problem ve hedefler**
- Girdi: yol fotoğrafı. Çıktı: çatlak maskesi, tür (boyuna / enine / timsah sırtı) ve
  hasar şiddeti (düşük / orta / yüksek).
- Kısıt: derin öğrenme yok, eğitim yok. Kararlar kurallarla verilir.
- Hedef tablosu: H1–H4 ve başarı ölçütleri.

**3. Veri**
- CrackForest: 118 görüntü, piksel etiketi (H1).
- RDD2022 Czech: 450 çatlak ve 121 çukur bölgesi (H2, H4).
- Doğrulama/test ayrımı: ayar doğrulamada seçildi, test kümesi bir kez ölçüldü.
- Şekil 6.

**4. İşlem hattı**
- Ön işleme → black-hat → eşik → temizleme → iskelet → tür ve şiddet.
- Her adımın ders karşılığı.
- Şekil 1.

**5. Ön işleme ve bölütleme**
- Histogram eşitleme CNR'yi düşürdü (1,84 → 1,14). Gauss 7×7 en iyisiydi (2,52).
- Yöntemlerin F1 değerleri: Otsu 0,15, Canny 0,41, adaptif eşik 0,53, black-hat +
  istatistik eşik 0,67.
- Otsu neden başarısız oldu: black-hat histogramı tek tepeli.
- Şekil 3, 4.

**6. Temizleme ve H1 sonucu**
- Gruplamalı bileşen filtresi, kopuk parçaların silinmesini önlüyor.
- Test F1 (2 px tolerans) 0,759; hedef 0,60. Süre 4 ms.
- Neden 2 px tolerans: etiketin kendi iskeleti bile toleranssız F1 = 0,42 alıyor.
- Şekil 2, 5.

**7. İskelet analizi**
- Uç ve kesişim noktaları 3×3 konvolüsyonla, uzunluk √2 düzeltmesiyle, baskın doğrultu ve
  tutarlılık Sobel gradyanıyla.
- Sentetik şekillerle doğrulama.
- Şekil 7.

**8. Tür kuralları ve H2 sonucu**
- Üç kural: timsah sırtı (kesişim/uç sayısı ve düşük tutarlılık), enine (yataya yakın
  doğrultu), boyuna (geri kalanlar).
- Test doğruluğu 0,607; hedef 0,75, sağlanamadı.
- Karışıklık matrisi.
- Şekil 8.

**9. H2 neden tutmadı?**
- Bulanık ve uzak görüntüler: parçalı ya da seyrek bölütleme.
- Şerit çizgisi, bordür ve kaput çatlak sanılıyor; perspektif doğrultuyu değiştiriyor.
- Euler sayısı ve kapalı hücre ölçütü bu çözünürlükte kullanılamadı.
- Hata örnekleri (Şekil 8, `hatalar.png`).

**10. Hasar şiddeti ve H3 sonucu**
- Puan tablosu: uzunluk, yoğunluk, dallanma, tür (0–8 puan).
- RDD'de ortalama puan: timsah sırtı 4,24, boyuna 1,98.
- Süre 12 MP fotoğrafta ~90 ms (< 1 sn): sağlandı.
- Elle etiketli saha testi zaman yetersizliği nedeniyle kapsamdan çıkarıldı; uyum ölçütü
  ölçülemedi. H3 kısmen sağlandı.
- Şekil 9, 10.

**11. Ek hedef: çukur tespiti (H4)**
- Koyu bölge → delik doldurma → açma → doluluk ve kontrast ölçütleri.
- Test recall 0,667 (hedef 0,60), yanlış alarm 0,35.
- Dürüstlük notu: test kümesi bir kez ön ayarla da ölçüldü.
- Şekil 11.

**12. Sonuç**
- H1 sağlandı, H2 sağlanamadı, H3 kısmen sağlandı (süre evet, saha uyumu ölçülemedi), H4 sağlandı.
- Klasik yöntemler yakından çekilmiş fotoğrafta güçlü; uzaktan çekilmiş görüntülerde
  bölütleme darboğaz oluyor.
- Olası iyileştirmeler: ölçeğe uyarlanan bölütleme, şerit bastırma, mm kalibrasyonu,
  elle etiketli saha kümesiyle şiddet doğrulaması.
