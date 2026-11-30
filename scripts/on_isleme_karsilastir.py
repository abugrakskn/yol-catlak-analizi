"""Ön işleme seçeneklerini CFD doğrulama kümesinde karşılaştırır.

Ölçü: kontrast-gürültü oranı (CNR) = (zemin ortalaması - çatlak ortalaması) / zemin std.
Çatlak ile zemin arasındaki fark ne kadar büyük, zemindeki doku ne kadar sakinse CNR o kadar
yüksek olur ve sonraki eşikleme o kadar kolaylaşır. Etiket maskesi yalnızca bu ölçüm için
kullanılır; ön işleme hiçbir şekilde etikete bakmaz.

Çıktılar (outputs/on_isleme/):
    adimlar.png              bir örnekte gri -> eşitleme -> filtre ve histogramlar
    filtre_karsilastirma.png medyan / Gauss, 3-5-7 maske boyutları (yakın plan)
    cnr.txt                  tüm seçeneklerin ortalama CNR tablosu
"""

import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from yol_catlak.on_isleme import gri_ton, gurultu_azalt, histogram_esitle, on_isle
from yol_catlak.veri import cfd_adlari, cfd_oku

CIKTI = KOK / "outputs" / "on_isleme"
ORNEK = "002"  # doğrulama kümesinden, dallanan çatlakları olan bir görüntü


def cnr(gri: np.ndarray, mask: np.ndarray) -> float:
    """Kontrast-gürültü oranı. Etiket kenarındaki kaymalardan etkilenmemek için
    zemin olarak çatlağa 5 pikselden uzak pikseller alınır."""
    uzak = cv2.dilate(mask.astype(np.uint8), np.ones((11, 11), np.uint8)) == 0
    zemin, catlak = gri[uzak].astype(float), gri[mask].astype(float)
    return (zemin.mean() - catlak.mean()) / zemin.std()


def adimlari_ciz(img: np.ndarray) -> None:
    gri = gri_ton(img)
    esit = histogram_esitle(gri)
    son = gurultu_azalt(esit, "median", 5)
    fig, ax = plt.subplots(2, 3, figsize=(13, 6.5))
    for i, (resim, baslik) in enumerate(
        [(gri, "gri ton"), (esit, "histogram eşitleme"), (son, "eşitleme + medyan 5x5")]
    ):
        ax[0, i].imshow(resim, cmap="gray", vmin=0, vmax=255)
        ax[0, i].set_title(baslik)
        ax[0, i].axis("off")
        ax[1, i].hist(resim.ravel(), bins=256, range=(0, 255), color="gray")
        ax[1, i].set_yticks([])
        ax[1, i].set_xlabel("gri seviye")
    fig.tight_layout()
    fig.savefig(CIKTI / "adimlar.png", dpi=100)
    plt.close(fig)


def filtreleri_ciz(img: np.ndarray) -> None:
    esit = histogram_esitle(gri_ton(img))
    y, x = 150, 180  # çatlakların kesiştiği bölgeden 120x160'lık yakın plan
    kirp = lambda r: r[y : y + 120, x : x + 160]
    fig, ax = plt.subplots(2, 4, figsize=(14, 5.5))
    for satir, filtre in enumerate(["median", "gauss"]):
        ax[satir, 0].imshow(kirp(esit), cmap="gray", vmin=0, vmax=255)
        ax[satir, 0].set_title("filtresiz")
        for sutun, k in enumerate([3, 5, 7], start=1):
            ax[satir, sutun].imshow(kirp(gurultu_azalt(esit, filtre, k)), cmap="gray", vmin=0, vmax=255)
            ax[satir, sutun].set_title(f"{filtre} {k}x{k}")
    for a in ax.ravel():
        a.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "filtre_karsilastirma.png", dpi=100)
    plt.close(fig)


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    img, _ = cfd_oku(ORNEK)
    adimlari_ciz(img)
    filtreleri_ciz(img)

    secenekler = [(e, "yok", 1) for e in (False, True)]
    secenekler += [(e, f, k) for e in (False, True) for f in ("median", "gauss") for k in (3, 5, 7)]
    ornekler = [cfd_oku(ad) for ad in cfd_adlari("val")]

    satirlar = ["eşitleme  filtre   k   ortalama CNR"]
    for esitle, filtre, k in secenekler:
        deger = np.mean([cnr(on_isle(i, esitle, filtre, k), m) for i, m in ornekler])
        satirlar.append(f"{'evet' if esitle else 'hayır':<9} {filtre:<8} {k:<3} {deger:.3f}")
    tablo = "\n".join(satirlar)
    (CIKTI / "cnr.txt").write_text(tablo + "\n", encoding="utf-8")
    print(tablo)
    print(f"\ngörseller: {CIKTI}")


if __name__ == "__main__":
    main()
