"""Hasar şiddeti skoru: çatlak ölçülerinden 3 düzeyli (düşük / orta / yüksek) karar.

Eğitim yok, puan tablosu kullanılır. Yol bakımında kullanılan PCI (Pavement Condition Index)
yöntemi de hasarı yoğunluk, uzunluk ve hasar türüne göre puanlar. Buradaki tablo onun çok
basitleştirilmiş, ölçeksiz bir karşılığıdır. Dört ölçünün her biri 0, 1 ya da 2 puan verir;
toplam 0-8 arasıdır.

| Ölçü      | Tanım                                   | 0 puan | 1 puan  | 2 puan |
|-----------|-----------------------------------------|--------|---------|--------|
| uzunluk   | iskelet uzunluğu / görüntünün kısa kenarı | < 1    | 1 - 2,5 | >= 2,5 |
| yoğunluk  | çatlak pikseli / tüm pikseller (%)      | < 1    | 1 - 3   | >= 3   |
| dallanma  | kesişim sayısı                          | < 3    | 3 - 7   | >= 8   |
| tür       | sınıflandırıcının kararı                | boyuna, enine, belirsiz | timsah | — |

Düzey: toplam 0-2 düşük, 3-5 orta, 6-8 yüksek.

Sınırların gerekçesi (elle etiketli şiddet verisi henüz yok; İstanbul kümesi sonra gelecek):
- uzunluk 1: görüntüyü bir kez boydan boya geçen tek çatlak. 2,5: birkaç uzun çatlak.
- yoğunluk: CFD doğrulama görüntülerinde çatlak alanı medyan %1,3 (tek bir çatlak, düşük-orta
  hasar). %3 bunun iki katından fazla: geniş ya da çok sayıda çatlak.
- dallanma: tek çatlakta da birkaç küçük dal oluşur; CFD'de medyan kesişim 5. 8 ve üstü ağ
  şeklinde yayılmaya işaret eder.
- tür: timsah sırtı alt tabakanın taşıyamadığını gösteren yapısal bir hasardır, bu yüzden ek
  puan alır. Ama tür kuralları RDD kırpıntılarında ayarlandı ve tam görüntüde timsah
  sırtını gereğinden sık veriyor; bu yüzden ağırlığı 1 puanla sınırlı tutuldu.

Kesişim sayısı mutlak bir sayıdır, görüntü çözünürlüğüne bağlıdır. Bu yüzden skor, görüntü
CFD ile aynı ölçeğe (kısa kenar 320 px) getirildikten sonra hesaplanmalıdır. Bu dönüşüm
işlem hattı komutunda yapılır.

Çatlak genişliği skora alınmadı: piksel cinsinden genişlik kamera uzaklığına bağlı ve
fotoğraflarda gerçek ölçek (mm) bilinmiyor.
"""

SINIRLAR = {
    "uzunluk": (1.0, 2.5),  # iskelet uzunluğu / kısa kenar
    "yogunluk": (1.0, 3.0),  # yüzde
    "dallanma": (3, 8),  # kesişim sayısı
}
DUZEYLER = ((2, "düşük"), (5, "orta"), (8, "yüksek"))  # (en yüksek toplam, düzey)


def puanla(deger: float, sinirlar: tuple) -> int:
    """Değer ilk sınırın altındaysa 0, iki sınır arasındaysa 1, ikinci sınır ve üstündeyse 2."""
    alt, ust = sinirlar
    return 0 if deger < alt else (1 if deger < ust else 2)


def siddet(o: dict, kisa_kenar: int, tur: str) -> dict:
    """İskelet ölçüleri (iskelet_ozellikleri), görüntünün kısa kenarı ve türden şiddet hesaplar.

    Döndürülen sözlük: puanlar (ölçü başına), toplam (0-8), duzey (düşük / orta / yüksek).
    """
    puanlar = {
        "uzunluk": puanla(o["uzunluk"] / kisa_kenar, SINIRLAR["uzunluk"]),
        "yogunluk": puanla(100 * o["yogunluk"], SINIRLAR["yogunluk"]),
        "dallanma": puanla(o["kesisim"], SINIRLAR["dallanma"]),
        "tur": 1 if tur == "timsah" else 0,
    }
    toplam = sum(puanlar.values())
    duzey = next(ad for ust, ad in DUZEYLER if toplam <= ust)
    return {"puanlar": puanlar, "toplam": toplam, "duzey": duzey}
