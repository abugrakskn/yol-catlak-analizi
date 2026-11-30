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


def cfd_oku(ad: str) -> tuple[np.ndarray, np.ndarray]:
    """Bir CFD örneğini (BGR görüntü, bool maske) olarak okur. Maskede True = çatlak."""
    img = cv2.imread(str(CFD / "images" / f"{ad}.jpg"))
    mask = cv2.imread(str(CFD / "masks" / f"{ad}.png"), cv2.IMREAD_GRAYSCALE) > 0
    return img, mask
