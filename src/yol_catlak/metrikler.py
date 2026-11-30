"""Bölütleme başarısını ölçen piksel düzeyinde metrikler.

Precision : tahmin edilen çatlak piksellerinin ne kadarı gerçekten çatlak?
Recall    : gerçek çatlak piksellerinin ne kadarı bulundu?
F1        : ikisinin harmonik ortalaması, 2PR / (P + R).

Tolerans: CFD etiketleri elle çizildiği için çatlak kenarında 1-2 piksel kayık olabilir.
Toleranslı ölçümde, bir tahmin pikseli en yakın etiket pikseline en fazla `tolerans`
piksel uzaklıktaysa doğru sayılır (recall için de tersi). CFD üzerindeki çalışmalar
genellikle 2 piksel tolerans kullanır. Raporda hem toleranssız (0) hem 2 piksel sonucu verilir.

Veri kümesi genelinde sayımlar tüm görüntüler üzerinden toplanır, F1 bu toplamlardan
hesaplanır. Böylece çok küçük çatlaklı tek bir görüntü ortalamayı bozamaz.
"""

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import distance_transform_edt


@dataclass
class Sayim:
    """Bir ya da birden çok görüntü için doğru/yanlış piksel sayıları."""

    dogru_tahmin: int = 0  # etikete yakın tahmin pikselleri (precision payı)
    tahmin: int = 0  # toplam tahmin pikseli
    bulunan_etiket: int = 0  # tahmine yakın etiket pikselleri (recall payı)
    etiket: int = 0  # toplam etiket pikseli

    def __add__(self, diger: "Sayim") -> "Sayim":
        return Sayim(
            self.dogru_tahmin + diger.dogru_tahmin,
            self.tahmin + diger.tahmin,
            self.bulunan_etiket + diger.bulunan_etiket,
            self.etiket + diger.etiket,
        )

    @property
    def precision(self) -> float:
        return self.dogru_tahmin / self.tahmin if self.tahmin else 0.0

    @property
    def recall(self) -> float:
        return self.bulunan_etiket / self.etiket if self.etiket else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if p + r else 0.0


def _uzaklik(mask: np.ndarray) -> np.ndarray:
    """Her pikselin maskedeki en yakın True piksele Öklid uzaklığı."""
    if not mask.any():
        return np.full(mask.shape, np.inf)
    return distance_transform_edt(~mask)


def say(tahmin: np.ndarray, etiket: np.ndarray, tolerans: float = 0) -> Sayim:
    """Bir görüntü için sayımları döndürür. tahmin ve etiket bool (ya da 0/255) maskelerdir."""
    tahmin, etiket = tahmin > 0, etiket > 0
    return Sayim(
        dogru_tahmin=int((tahmin & (_uzaklik(etiket) <= tolerans)).sum()),
        tahmin=int(tahmin.sum()),
        bulunan_etiket=int((etiket & (_uzaklik(tahmin) <= tolerans)).sum()),
        etiket=int(etiket.sum()),
    )


def degerlendir(ciftler, toleranslar=(0, 2)) -> dict[float, Sayim]:
    """(tahmin, etiket) çiftleri üzerinden her tolerans için toplam sayımı döndürür."""
    toplam = {t: Sayim() for t in toleranslar}
    for tahmin, etiket in ciftler:
        for t in toleranslar:
            toplam[t] = toplam[t] + say(tahmin, etiket, t)
    return toplam
