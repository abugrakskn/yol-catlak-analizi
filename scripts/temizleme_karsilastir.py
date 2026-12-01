"""Morfolojik temizleme parametrelerini CFD doğrulama kümesinde karşılaştırır.

Ön işleme ve bölütleme varsayılanlarla sabit (Gauss 5x5, black-hat 21 + ort+3*std).

Çıktılar (outputs/temizleme/):
    sonuclar.txt   her ayar için P, R, F1 (0 ve 2 px), F1_2'ye göre sıralı
    adimlar.png    bir örnekte: ham maske -> kapama -> bileşen filtresi
"""

import itertools
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from yol_catlak.bolutleme import bolutle
from yol_catlak.metrikler import degerlendir, say
from yol_catlak.on_isleme import on_isle
from yol_catlak.temizleme import bilesen_filtrele, kapama, temizle
from yol_catlak.veri import cfd_adlari, cfd_oku

CIKTI = KOK / "outputs" / "temizleme"
ORNEK = "002"

KAPAMA = (0, 3)
ACMA = (0, 3)
MIN_ALAN = (30, 60)
MIN_UZUNLUK = (0, 30, 60)
GRUP = (0, 7, 11, 15)


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    hamlar = [(bolutle(on_isle(img)), m) for img, m in map(cfd_oku, cfd_adlari("val"))]

    sonuclar = []
    for ayar in itertools.product(KAPAMA, ACMA, MIN_ALAN, MIN_UZUNLUK, GRUP):
        s = degerlendir((temizle(h, *ayar), m) for h, m in hamlar)
        sonuclar.append((ayar, s))
    sonuclar.sort(key=lambda x: x[1][2].f1, reverse=True)

    satirlar = [f"{'kapama acma min_alan min_uzunluk grup':<39} {'P0':>5} {'R0':>5} {'F1_0':>5} | {'P2':>5} {'R2':>5} {'F1_2':>5}"]
    for (kk, ak, ma, mu, gk), s in sonuclar:
        a, b = s[0], s[2]
        satirlar.append(
            f"{kk:>6} {ak:>4} {ma:>8} {mu:>11} {gk:>4}       {a.precision:5.2f} {a.recall:5.2f} {a.f1:5.2f} | "
            f"{b.precision:5.2f} {b.recall:5.2f} {b.f1:5.2f}"
        )
    tablo = "\n".join(satirlar)
    (CIKTI / "sonuclar.txt").write_text(tablo + "\n", encoding="utf-8")
    print("\n".join(satirlar[:11]))
    print("...")
    ham = degerlendir(hamlar)
    print(f"temizlemesiz: F1_2={ham[2].f1:.2f}  F1_0={ham[0].f1:.2f}")
    gruplamasiz = max((s for a, s in sonuclar if a[4] == 0), key=lambda s: s[2].f1)
    print(f"gruplamasız ayarların en iyisi: F1_2={gruplamasiz[2].f1:.2f}")
    acmali = max((s for a, s in sonuclar if a[1] == 3), key=lambda s: s[2].f1)
    print(f"açmalı ayarların en iyisi: F1_2={acmali[2].f1:.2f}")

    img, mask = cfd_oku(ORNEK)
    h = bolutle(on_isle(img))
    kk, ak, ma, mu, gk = 3, 0, 30, 30, 11  # temizle() varsayılanları (en iyi ayarla eşit F1)
    adimlar = [
        (img[:, :, ::-1], "görüntü"),
        (mask, "etiket"),
        (h, "ham maske (bölütleme)"),
        (kapama(h, kk), f"kapama {kk}x{kk}"),
        (bilesen_filtrele(kapama(h, kk), ma, mu, gk), f"bileşen filtresi (alan≥{ma}, uzunluk≥{mu}, grup {gk})"),
    ]
    fig, ax = plt.subplots(1, 5, figsize=(20, 3.3))
    for eksen, (resim, baslik) in zip(ax, adimlar):
        if resim.ndim == 2 and resim is not mask:
            baslik += f"\nF1_2={say(resim, mask, 2).f1:.2f}"
        eksen.imshow(resim, cmap="gray")
        eksen.set_title(baslik, fontsize=9)
        eksen.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "adimlar.png", dpi=100)
    plt.close(fig)
    print(f"\ngörsel: {CIKTI / 'adimlar.png'}")


if __name__ == "__main__":
    main()
