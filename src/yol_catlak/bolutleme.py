"""Çatlak bölütleme: koyu ince yapıları zeminden ayırıp ikili maske üretir.

Ders karşılıkları:
- black-hat dönüşümü ........... ders11 (kapama - görüntü)
- Otsu ve adaptif eşikleme ..... ders10
- Canny kenar bulma ............ ders9

Bütün fonksiyonlar ön işlenmiş gri görüntü alır (bkz. on_isleme.on_isle) ve
True = çatlak olan bool maske döndürür.
"""

import cv2
import numpy as np


def black_hat(gri: np.ndarray, k: int = 21) -> np.ndarray:
    """Black-hat dönüşümü: kapama(görüntü) - görüntü.

    Kapama, yapısal elemandan (SE) dar koyu yapıları zeminin rengiyle doldurur.
    Kapanmış görüntüden asıl görüntü çıkarılınca geriye yalnızca bu dar koyu yapılar,
    yani çatlaklar parlak olarak kalır. Geniş gölgeler ve yavaş aydınlık değişimleri
    SE'den büyük olduğu için kaybolur.

    k: elips SE çapı. Çatlak genişliğinden (CFD'de ~3-10 px) büyük olmalı. Doğrulama kümesinde
       9 / 15 / 21 denendi, 21 en iyi sonucu verdi (scripts/bolutleme_karsilastir.py).
    """
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(gri, cv2.MORPH_BLACKHAT, se)


def otsu_esik(resim: np.ndarray) -> np.ndarray:
    """Otsu ile global eşik (ders10). Parlak = çatlak varsayılır (black-hat çıktısı için)."""
    _, ikili = cv2.threshold(resim, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return ikili > 0


def istatistik_esik(resim: np.ndarray, kat: float = 3.0) -> np.ndarray:
    """Ortalama + kat * std üzerindeki pikselleri seçer.

    Black-hat histogramı sıfır yakınında yığılır, çatlaklar uzun bir kuyrukta kalır.
    Otsu iki dengeli tepe varsaydığı için burada eşiği çok düşük seçebilir. Bu eşik
    "zeminden kaç std uzak" sorusunu sorar ve az piksel kaplayan nesneler için daha uygundur.
    """
    return resim > resim.mean() + kat * resim.std()


def adaptif_esik(gri: np.ndarray, blok: int = 31, c: int = 10) -> np.ndarray:
    """Adaptif Gauss eşikleme (ders10). Her piksel kendi komşuluğunun ağırlıklı
    ortalamasından c kadar koyuysa çatlak sayılır.

    blok: komşuluk boyutu (tek sayı). Çatlak genişliğinden belirgin biçimde büyük olmalı,
          yoksa çatlağın içi "zemin" sanılır.
    c   : ortalamadan ne kadar koyu olunca çatlak sayılacağı. Büyüdükçe daha az ama daha
          kesin piksel seçilir.
    """
    ikili = cv2.adaptiveThreshold(
        gri, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, blok, c
    )
    return ikili > 0


def canny_kenar(gri: np.ndarray, alt: int = 30, ust: int = 90) -> np.ndarray:
    """Canny kenar bulma (ders9). Çatlağın iki kenarını ince çizgiler olarak verir;
    karşılaştırma için var. Alt/üst eşik oranı 1:3 (Canny'nin önerisi)."""
    return cv2.Canny(gri, alt, ust) > 0


def bolutle(gri: np.ndarray, yontem: str = "blackhat_istatistik", **p) -> np.ndarray:
    """Seçilen yöntemle çatlak maskesi üretir.

    yontem:
        "blackhat_otsu"        black-hat + Otsu           (p: k)
        "blackhat_istatistik"  black-hat + ort+kat*std    (p: k, kat)
        "adaptif"              adaptif Gauss eşik         (p: blok, c)
        "canny"                Canny kenarları            (p: alt, ust)
    """
    if yontem == "blackhat_otsu":
        return otsu_esik(black_hat(gri, p.get("k", 21)))
    if yontem == "blackhat_istatistik":
        return istatistik_esik(black_hat(gri, p.get("k", 21)), p.get("kat", 3.0))
    if yontem == "adaptif":
        return adaptif_esik(gri, p.get("blok", 31), p.get("c", 10))
    if yontem == "canny":
        return canny_kenar(gri, p.get("alt", 30), p.get("ust", 90))
    raise ValueError(f"Bilinmeyen yöntem: {yontem}")
