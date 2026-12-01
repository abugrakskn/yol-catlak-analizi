"""Hazırlanmış veri kümelerini okuma yardımcıları."""

from pathlib import Path

import cv2
import numpy as np

KOK = Path(__file__).resolve().parents[2]
CFD = KOK / "data" / "cfd"


def cfd_adlari(kume: str) -> list[str]:
    """CFD'nin 'val' ya da 'test' kümesindeki görüntü adlarını döndürür (ör. '002')."""
    dosya = CFD / f"{kume}.txt"
    if not dosya.exists():
        raise FileNotFoundError(f"{dosya} yok. Önce scripts/cfd_hazirla.py çalıştırın.")
    return dosya.read_text(encoding="utf-8").split()


RDD = KOK / "data" / "rdd2022"


def rdd_bolgeleri(kume: str | None = None, siniflar=("boyuna", "enine", "timsah")) -> list[dict]:
    """RDD2022 kırpılmış bölgelerinin listesi (bolgeler.csv). kume: 'val', 'test' ya da None."""
    import csv

    dosya = RDD / "bolgeler.csv"
    if not dosya.exists():
        raise FileNotFoundError(f"{dosya} yok. Önce scripts/rdd2022_hazirla.py çalıştırın.")
    with open(dosya, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    return [s for s in satirlar if s["sinif"] in siniflar and (kume is None or s["kume"] == kume)]


def rdd_oku(bolge: dict) -> np.ndarray:
    """Bir RDD2022 bölgesinin kırpılmış BGR görüntüsünü okur."""
    return cv2.imread(str(RDD / "bolgeler" / bolge["sinif"] / f"{bolge['ad']}.jpg"))


def cfd_oku(ad: str) -> tuple[np.ndarray, np.ndarray]:
    """Bir CFD örneğini (BGR görüntü, bool maske) olarak okur. Maskede True = çatlak."""
    img = cv2.imread(str(CFD / "images" / f"{ad}.jpg"))
    mask = cv2.imread(str(CFD / "masks" / f"{ad}.png"), cv2.IMREAD_GRAYSCALE) > 0
    return img, mask
