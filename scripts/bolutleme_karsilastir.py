"""Bölütleme yöntemlerini ve parametrelerini CFD doğrulama kümesinde karşılaştırır.

Ön işleme sabit: on_isle varsayılanları (eşitleme yok, Gauss 5x5).
Morfolojik temizleme henüz yok; o bir sonraki aşamada eklenecek, bu yüzden buradaki
precision değerleri gürültü nedeniyle düşük kalabilir.

Çıktılar (outputs/bolutleme/):
    sonuclar.txt    her yöntem/parametre için P, R, F1 (tolerans 0 ve 2 px)
    yontemler.png   bir örnekte en iyi ayarlı yöntemlerin maskeleri
    blackhat.png    black-hat ara adımı ve SE boyutunun etkisi
"""

import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from yol_catlak.bolutleme import black_hat, bolutle
from yol_catlak.metrikler import degerlendir
from yol_catlak.on_isleme import on_isle
from yol_catlak.veri import cfd_adlari, cfd_oku

CIKTI = KOK / "outputs" / "bolutleme"
ORNEK = "002"

DENEMELER = (
    [("blackhat_otsu", {"k": k}) for k in (9, 15, 21)]
    + [("blackhat_istatistik", {"k": k, "kat": kat}) for k in (9, 15, 21) for kat in (2.0, 3.0, 4.0)]
    + [("adaptif", {"blok": b, "c": c}) for b in (15, 31, 51) for c in (5, 10, 15)]
    + [("canny", {"alt": a, "ust": 3 * a}) for a in (20, 30, 50)]
)


def etiket(yontem: str, p: dict) -> str:
    return yontem + " " + ",".join(f"{k}={v}" for k, v in p.items())


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    ornekler = [(on_isle(img), mask) for img, mask in map(cfd_oku, cfd_adlari("val"))]

    sonuclar = []
    for yontem, p in DENEMELER:
        s = degerlendir((bolutle(g, yontem, **p), m) for g, m in ornekler)
        sonuclar.append((yontem, p, s))

    satirlar = [f"{'deneme':<42} {'P0':>5} {'R0':>5} {'F1_0':>5} | {'P2':>5} {'R2':>5} {'F1_2':>5}"]
    for yontem, p, s in sonuclar:
        a, b = s[0], s[2]
        satirlar.append(
            f"{etiket(yontem, p):<42} {a.precision:5.2f} {a.recall:5.2f} {a.f1:5.2f} | "
            f"{b.precision:5.2f} {b.recall:5.2f} {b.f1:5.2f}"
        )
    tablo = "\n".join(satirlar)
    (CIKTI / "sonuclar.txt").write_text(tablo + "\n", encoding="utf-8")
    print(tablo)

    # her yöntemin 2 px toleranslı F1'e göre en iyi ayarı
    enler = {}
    for yontem, p, s in sonuclar:
        if yontem not in enler or s[2].f1 > enler[yontem][1][2].f1:
            enler[yontem] = (p, s)
    print("\nher yöntemin en iyi ayarı (F1, 2 px):")
    for yontem, (p, s) in enler.items():
        print(f"  {etiket(yontem, p):<42} F1_2={s[2].f1:.2f}  F1_0={s[0].f1:.2f}")

    img, mask = cfd_oku(ORNEK)
    gri = on_isle(img)
    fig, ax = plt.subplots(2, 3, figsize=(14, 6.5))
    paneller = [(img[:, :, ::-1], "görüntü"), (mask, "etiket")]
    paneller += [(bolutle(gri, y, **p), etiket(y, p)) for y, (p, _) in enler.items()]
    for eksen, (resim, baslik) in zip(ax.ravel(), paneller):
        eksen.imshow(resim, cmap="gray")
        eksen.set_title(baslik, fontsize=9)
        eksen.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "yontemler.png", dpi=100)
    plt.close(fig)

    fig, ax = plt.subplots(1, 4, figsize=(16, 3.3))
    ax[0].imshow(gri, cmap="gray")
    ax[0].set_title("ön işlenmiş gri")
    for eksen, k in zip(ax[1:], (9, 15, 21)):
        eksen.imshow(black_hat(gri, k), cmap="gray")
        eksen.set_title(f"black-hat, elips SE {k}x{k}")
    for eksen in ax:
        eksen.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "blackhat.png", dpi=100)
    plt.close(fig)
    print(f"\ngörseller: {CIKTI}")


if __name__ == "__main__":
    main()
