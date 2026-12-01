"""Çukur (RDD2022 D40) tespiti: koyu, dolu ve toplu bölgeler.

Çukur, yol yüzeyinde çevresinden koyu görünen (gölge, nem, açıkta kalan alt tabaka) dolu
bir lekedir. Çatlak ise ince ve uzundur. Yöntem bu farka dayanır:

1. Gri ton + Gauss filtre (ders4, ders8)
2. Koyu bölge eşiği: piksel < ortalama - kat * std (ders10)
3. Kapama + delik doldurma: lekenin içindeki boşlukları doldurur (ders11)
4. Açma: yapısal elemandan ince yapıları, yani çatlakları siler; dolu lekeler kalır (ders11)
5. Bağlı bileşenler (ders11). Bir bileşen şu üç koşulu sağlarsa çukur sayılır:
   - alanı görüntünün en az min_alan_orani kadarı (küçük lekeler değil)
   - doluluğu (alan / sınırlayıcı kutu alanı) en az min_doluluk (elips ~0,79; çapraz ince
     şerit ise çok düşük çıkar)
   - çevresinden en az min_kontrast gri düzeyi koyu (timsah sırtı ağı doldurulunca leke
     gibi görünebilir ama içi asfalt rengindedir, koyu değildir)

Eşikler RDD2022 doğrulama kümesinde, recall - yanlış alarm oranı (Youden) en yüksek olacak
şekilde seçildi (scripts/cukur_degerlendir.py, 324 ayar).
"""

import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes

PARAMETRELER = {
    "filtre_k": 5,  # Gauss maske boyutu
    "kat": 0.75,  # koyu bölge eşiği: ortalama - kat * std
    "kapama_k": 5,  # kapama SE çapı
    "acma_k": 7,  # açma SE çapı: bundan ince yapılar (çatlaklar) silinir
    "min_alan_orani": 0.04,  # bileşen alanı / görüntü alanı
    "min_doluluk": 0.4,  # bileşen alanı / sınırlayıcı kutu alanı
    "min_kontrast": 10,  # çevre ortalaması - bileşen ortalaması (gri düzey)
}


def _se(k: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))


def aday_maskesi(gri: np.ndarray, p: dict = PARAMETRELER) -> np.ndarray:
    """Koyu, dolu ve çatlaktan kalın bölgelerin maskesi (adımlar 2-4)."""
    koyu = gri < gri.mean() - p["kat"] * gri.std()
    m = cv2.morphologyEx(koyu.astype(np.uint8), cv2.MORPH_CLOSE, _se(p["kapama_k"]))
    m = binary_fill_holes(m).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, _se(p["acma_k"]))
    return m > 0


def cukur_bul(img: np.ndarray, p: dict = PARAMETRELER) -> tuple[bool, np.ndarray, list[dict]]:
    """BGR görüntüde çukur arar.

    Döndürür: (çukur var mı, kabul edilen çukurların maskesi, tüm adayların ölçüleri)
    """
    gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    gri = cv2.GaussianBlur(gri, (p["filtre_k"], p["filtre_k"]), 0).astype(np.float32)
    aday = aday_maskesi(gri, p)
    n, etiket, ist, _ = cv2.connectedComponentsWithStats(aday.astype(np.uint8), connectivity=8)

    sonuc = np.zeros_like(aday)
    olculer = []
    for i in range(1, n):
        bilesen = etiket == i
        alan = ist[i, cv2.CC_STAT_AREA]
        kutu = ist[i, cv2.CC_STAT_WIDTH] * ist[i, cv2.CC_STAT_HEIGHT]
        # çevre: bileşenin 7 px genişletilmiş halkası
        halka = cv2.dilate(bilesen.astype(np.uint8), _se(15)).astype(bool) & ~bilesen
        kontrast = float(gri[halka].mean() - gri[bilesen].mean()) if halka.any() else 0.0
        o = {"alan_orani": alan / aday.size, "doluluk": alan / kutu, "kontrast": kontrast}
        o["cukur"] = (o["alan_orani"] >= p["min_alan_orani"] and o["doluluk"] >= p["min_doluluk"]
                      and o["kontrast"] >= p["min_kontrast"])
        if o["cukur"]:
            sonuc |= bilesen
        olculer.append(o)
    return bool(sonuc.any()), sonuc, olculer
