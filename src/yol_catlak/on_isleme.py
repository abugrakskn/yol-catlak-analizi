"""Ön işleme: gri ton, histogram eşitleme ve gürültü filtreleri.

Ders karşılıkları:
- gri tona çevirme ............ ders2, ders4
- histogram eşitleme .......... ders6
- medyan ve Gauss filtreleri .. ders7 (konvolüsyon), ders8
"""

import cv2
import numpy as np


def gri_ton(img: np.ndarray) -> np.ndarray:
    """BGR görüntüyü gri tona çevirir. Görüntü zaten griyse olduğu gibi döner."""
    if img.ndim == 2:
        return img
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def histogram_esitle(gri: np.ndarray) -> np.ndarray:
    """Global histogram eşitleme (ders6).

    Asfalt görüntülerinin gri seviyeleri genellikle dar bir aralıkta toplanır.
    Eşitleme bu aralığı 0-255'e yayar ve koyu çatlakla zemin arasındaki farkı büyütür.
    """
    return cv2.equalizeHist(gri)


def gurultu_azalt(gri: np.ndarray, filtre: str = "median", k: int = 5) -> np.ndarray:
    """Asfalt dokusundan gelen gürültüyü bastırır (ders8).

    filtre: "median", "gauss" veya "yok"
    k     : maske boyutu (tek sayı). Büyüdükçe gürültü azalır ama ince çatlaklar da silinir.

    Medyan filtre, asfalttaki tek tük parlak/koyu taneciklere (tuz-biber benzeri) karşı
    daha etkilidir ve kenarları Gauss'tan daha iyi korur.
    """
    if filtre == "yok":
        return gri
    if k % 2 == 0:
        raise ValueError("Maske boyutu tek sayı olmalı.")
    if filtre == "median":
        return cv2.medianBlur(gri, k)
    if filtre == "gauss":
        return cv2.GaussianBlur(gri, (k, k), 0)  # sigma, k'dan otomatik hesaplanır
    raise ValueError(f"Bilinmeyen filtre: {filtre}")


def on_isle(img: np.ndarray, esitle: bool = False, filtre: str = "gauss", k: int = 5) -> np.ndarray:
    """Ön işleme hattı: gri ton -> (histogram eşitleme) -> gürültü filtresi.

    Varsayılanlar CFD doğrulama kümesindeki karşılaştırmadan seçildi
    (scripts/on_isleme_karsilastir.py):
    - Global histogram eşitleme CNR'yi 1,84'ten 1,14'e düşürdü. Asfalt dokusunu da
      çatlakla birlikte güçlendiriyor, bu yüzden varsayılanda kapalı.
    - Gauss 5x5 CNR'yi 2,45'e çıkardı. 7x7 biraz daha yüksek (2,52) ama ince çatlakları
      bulanıklaştırıyor. Nihai seçim bölütleme F1'iyle yapılacak.
    """
    gri = gri_ton(img)
    if esitle:
        gri = histogram_esitle(gri)
    return gurultu_azalt(gri, filtre, k)
