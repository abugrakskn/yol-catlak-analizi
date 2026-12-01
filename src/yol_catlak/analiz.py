"""Tam işlem hattı: bir yol fotoğrafından çatlak maskesi, tür ve hasar şiddeti.

Adımlar:
1. Ölçekleme: görüntü, kısa kenarı 320 px olacak şekilde küçültülür (INTER_AREA). Bölütleme
   parametreleri ve şiddet sınırları CFD ölçeğinde (480x320) seçildiği için telefon
   fotoğrafı da bu ölçeğe getirilir. Böylece kesişim sayısı gibi mutlak ölçüler
   karşılaştırılabilir olur ve süre görüntü boyutundan bağımsız kalır.
2. Bölütleme + temizleme (hat.catlak_maskesi, CFD parametreleri)
3. İskelet analizi (iskelet.iskelet_ozellikleri)
4. Tür (siniflandirma.tur_belirle)
5. Hasar şiddeti (siddet.siddet)
"""

import cv2
import numpy as np

from .hat import PARAMETRELER, catlak_maskesi
from .iskelet import iskelet_ozellikleri
from .siddet import siddet
from .siniflandirma import tur_belirle

HEDEF_KISA_KENAR = 320  # CFD görüntülerinin kısa kenarı


def olcekle(img: np.ndarray, kisa: int = HEDEF_KISA_KENAR) -> np.ndarray:
    """Görüntüyü kısa kenarı `kisa` piksel olacak şekilde küçültür. Zaten küçükse dokunmaz."""
    h, w = img.shape[:2]
    oran = kisa / min(h, w)
    if oran >= 1:
        return img
    return cv2.resize(img, (round(w * oran), round(h * oran)), interpolation=cv2.INTER_AREA)


def analiz_et(img: np.ndarray) -> dict:
    """BGR görüntüyü analiz eder.

    Döndürülen sözlük:
        goruntu   ölçeklenmiş görüntü
        maske     çatlak maskesi (ölçeklenmiş görüntüyle aynı boyut)
        olculer   iskelet ölçüleri
        tur, gerekce
        siddet    {"puanlar", "toplam", "duzey"}
    """
    kucuk = olcekle(img)
    maske = catlak_maskesi(kucuk, PARAMETRELER)
    o = iskelet_ozellikleri(maske)
    tur, gerekce = tur_belirle(o)
    return {
        "goruntu": kucuk,
        "maske": maske,
        "olculer": o,
        "tur": tur,
        "gerekce": gerekce,
        "siddet": siddet(o, min(maske.shape), tur),
    }
