"""İskelet analizini cevabı bilinen sentetik şekillerle sınar.

Şekiller: yatay çizgi, dikey çizgi, 45° çizgi, artı (+), ızgara (3x3 hücre), halka.
Her şekil için beklenen uç / kesişim / hücre sayısı, uzunluk ve doğrultu kontrol edilir.
"""

import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import cv2
import numpy as np

from yol_catlak.iskelet import iskelet_ozellikleri


def tuval():
    return np.zeros((200, 200), np.uint8)


def cizgi(p1, p2, kalinlik=5):
    t = tuval()
    cv2.line(t, p1, p2, 1, kalinlik)
    return t > 0


def arti():
    return cizgi((20, 100), (180, 100)) | cizgi((100, 20), (100, 180))


def izgara():
    t = tuval()
    for v in (20, 70, 120, 170):
        cv2.line(t, (v, 20), (v, 170), 1, 5)
        cv2.line(t, (20, v), (170, v), 1, 5)
    return t > 0


def halka():
    t = tuval()
    cv2.circle(t, (100, 100), 60, 1, 5)
    return t > 0


def main() -> None:
    # ad: (maske, beklenen uç, kesişim, hücre, doğrultu, yaklaşık uzunluk)
    durumlar = {
        "yatay": (cizgi((20, 100), (180, 100)), 2, 0, 0, 0, 160),
        "dikey": (cizgi((100, 20), (100, 180)), 2, 0, 0, 90, 160),
        "capraz_45": (cizgi((30, 170), (170, 30)), 2, 0, 0, 45, 198),
        "arti": (arti(), 4, 1, 0, None, 320),
        "izgara_3x3": (izgara(), 0, 12, 9, None, 1200),  # 4 iç + 8 kenar kesişimi; köşeler dönüş
        "halka": (halka(), 0, 0, 1, None, 377),
    }
    hata = 0
    print(f"{'şekil':<11} {'uç':>3} {'kes':>4} {'hücre':>5} {'euler':>5} {'uzunluk':>8} {'açı':>6} {'tutarl':>6}")
    for ad, (m, uc, kes, hucre, aci, uzunluk) in durumlar.items():
        o = iskelet_ozellikleri(m)
        print(
            f"{ad:<11} {o['uc']:>3} {o['kesisim']:>4} {o['hucre']:>5} {o['euler']:>5} "
            f"{o['uzunluk']:>8.1f} {o['aci']:>6.1f} {o['tutarlilik']:>6.2f}"
        )
        kontroller = [
            o["uc"] == uc,
            kes is None or o["kesisim"] == kes,
            o["hucre"] == hucre,
            abs(o["uzunluk"] - uzunluk) / uzunluk < 0.08,
            aci is None or min(abs(o["aci"] - aci), 180 - abs(o["aci"] - aci)) < 3,
        ]
        if not all(kontroller):
            print(f"  !! {ad}: beklenmeyen sonuç {kontroller}")
            hata += 1
    print("tamam" if hata == 0 else f"{hata} şekilde hata var")


if __name__ == "__main__":
    main()
