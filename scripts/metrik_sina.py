"""Metrik kodunun doğru çalıştığını sınar ve toleransın etkisini gösterir.

1. Yapay örneklerle beklenen sonuçlar (kusursuz tahmin, boş tahmin, kaydırılmış çizgi).
2. CFD doğrulama kümesinde iki "yapay tahmin":
   - etiketin 2 piksel sağa kaydırılmış hali (etiket kaymasını taklit eder)
   - etiketin iskeleti (1 piksel kalınlığında, doğru konumda ama ince bir tahmin)
3. outputs/metrikler/tolerans.png: kaydırılmış tahminde doğru/yanlış pikseller.
"""

import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.morphology import skeletonize

from yol_catlak.metrikler import degerlendir, say
from yol_catlak.veri import cfd_adlari, cfd_oku

CIKTI = KOK / "outputs" / "metrikler"


def kaydir(mask: np.ndarray, dx: int) -> np.ndarray:
    sonuc = np.zeros_like(mask)
    sonuc[:, dx:] = mask[:, :-dx]
    return sonuc


def yapay_sinamalar() -> None:
    etiket = np.zeros((50, 50), bool)
    etiket[:, 20:23] = True  # 3 piksel kalın dikey çizgi
    durumlar = {
        "kusursuz tahmin": (etiket, {0: 1.0, 2: 1.0}),
        "boş tahmin": (np.zeros_like(etiket), {0: 0.0, 2: 0.0}),
        "2 px kaydırılmış": (kaydir(etiket, 2), {0: 1 / 3, 2: 1.0}),
    }
    for ad, (tahmin, beklenen) in durumlar.items():
        for t, f1 in beklenen.items():
            sonuc = say(tahmin, etiket, t).f1
            assert abs(sonuc - f1) < 1e-9, f"{ad}, tolerans {t}: {sonuc} != {f1}"
    print("yapay sınamalar: tamam (kusursuz=1, boş=0, 2 px kayma: tol0=0,33 / tol2=1)")


def gorsellestir(etiket: np.ndarray, tahmin: np.ndarray) -> None:
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    for eksen, t in zip(ax, (0, 2)):
        yakin_etiket = distance_transform_edt(~etiket) <= t
        yakin_tahmin = distance_transform_edt(~tahmin) <= t
        renk = np.zeros(etiket.shape + (3,))
        renk[tahmin & yakin_etiket] = (0, 0.8, 0)  # doğru tahmin: yeşil
        renk[tahmin & ~yakin_etiket] = (1, 0, 0)  # yanlış tahmin: kırmızı
        renk[etiket & ~yakin_tahmin] = (0.2, 0.4, 1)  # kaçırılan etiket: mavi
        s = say(tahmin, etiket, t)
        eksen.imshow(renk)
        eksen.set_title(f"tolerans {t} px  -  P={s.precision:.2f} R={s.recall:.2f} F1={s.f1:.2f}")
        eksen.axis("off")
    fig.suptitle("Etiketin 2 px kaydırılmış hali (yeşil: doğru, kırmızı: yanlış tahmin, mavi: kaçırılan)")
    fig.tight_layout()
    fig.savefig(CIKTI / "tolerans.png", dpi=100)
    plt.close(fig)


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    yapay_sinamalar()

    etiketler = [cfd_oku(ad)[1] for ad in cfd_adlari("val")]
    tahminler = {
        "etiket, 2 px kaydırılmış": [kaydir(m, 2) for m in etiketler],
        "etiketin iskeleti (1 px)": [skeletonize(m) for m in etiketler],
    }
    print("\nCFD doğrulama kümesi (39 görüntü):")
    print(f"{'yapay tahmin':<26} {'tol':>3}  {'P':>5} {'R':>5} {'F1':>5}")
    for ad, liste in tahminler.items():
        for t, s in degerlendir(zip(liste, etiketler)).items():
            print(f"{ad:<26} {t:>3}  {s.precision:5.2f} {s.recall:5.2f} {s.f1:5.2f}")

    gorsellestir(etiketler[0], tahminler["etiket, 2 px kaydırılmış"][0])
    print(f"\ngörsel: {CIKTI / 'tolerans.png'}")


if __name__ == "__main__":
    main()
