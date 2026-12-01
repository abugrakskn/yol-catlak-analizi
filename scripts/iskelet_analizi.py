"""RDD2022 doğrulama bölgelerinde iskelet ölçülerini hesaplar ve sınıflara göre özetler.

Amaç, bir sonraki aşamada (tür kuralları) hangi ölçünün sınıfları ayırdığını görmek.
Yalnızca doğrulama kümesi kullanılır; test kümesine bakılmaz.

Çatlak maskesi CFD'de seçilmiş hatla (hat.catlak_maskesi) üretilir.

Çıktılar (outputs/iskelet_analizi/):
    ozellikler_val.csv  her bölge için tüm ölçüler
    ozet.txt            sınıf bazında medyan ve çeyrekler
    ornekler.png        her sınıftan örnekler: görüntü, maske, iskelet (uç = yeşil, kesişim = kırmızı)
    yon_dagilimi.png    sınıflara göre baskın doğrultu ve tutarlılık dağılımı
"""

import csv
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from yol_catlak.hat import catlak_maskesi
from yol_catlak.iskelet import iskelet, iskelet_ozellikleri, uc_ve_kesisim
from yol_catlak.veri import rdd_bolgeleri, rdd_oku

CIKTI = KOK / "outputs" / "iskelet_analizi"
SINIFLAR = ("boyuna", "enine", "timsah")
OZET_ALANLARI = ("uzunluk", "yogunluk", "ort_genislik", "bilesen", "uc", "kesisim", "hucre", "aci", "tutarlilik")


def iskelet_gorseli(img, mask):
    """Görüntünün üstüne iskeleti (beyaz), uçları (yeşil) ve kesişimleri (kırmızı) çizer."""
    isk = iskelet(mask)
    uc, kes = uc_ve_kesisim(isk)
    rgb = img[:, :, ::-1].copy() // 2  # arka planı karart
    rgb[isk] = (255, 255, 255)
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    rgb[cv2.dilate(uc.astype(np.uint8), se) > 0] = (0, 255, 0)
    rgb[cv2.dilate(kes.astype(np.uint8), se) > 0] = (255, 0, 0)
    return rgb


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    bolgeler = rdd_bolgeleri("val")
    kayitlar, sure = [], 0.0
    for b in bolgeler:
        img = rdd_oku(b)
        t0 = time.perf_counter()
        mask = catlak_maskesi(img)
        o = iskelet_ozellikleri(mask)
        sure += time.perf_counter() - t0
        kayitlar.append({"ad": b["ad"], "sinif": b["sinif"], "boyut": f"{img.shape[1]}x{img.shape[0]}", **o})

    with open(CIKTI / "ozellikler_val.csv", "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=list(kayitlar[0]))
        yazici.writeheader()
        yazici.writerows(kayitlar)

    satirlar = [f"RDD2022 doğrulama bölgeleri: {len(kayitlar)}, bölge başına {1000 * sure / len(kayitlar):.1f} ms",
                "Her hücre: medyan [1. çeyrek - 3. çeyrek]", ""]
    satirlar.append(f"{'ölçü':<13}" + "".join(f"{s:>24}" for s in SINIFLAR))
    for alan in OZET_ALANLARI:
        hucreler = []
        for s in SINIFLAR:
            d = np.array([k[alan] for k in kayitlar if k["sinif"] == s], dtype=float)
            d = d[~np.isnan(d)]
            q1, med, q3 = np.percentile(d, [25, 50, 75])
            hucreler.append(f"{med:.3g} [{q1:.3g}-{q3:.3g}]")
        satirlar.append(f"{alan:<13}" + "".join(f"{h:>24}" for h in hucreler))
    bos = {s: sum(1 for k in kayitlar if k["sinif"] == s and k["alan"] == 0) for s in SINIFLAR}
    satirlar += ["", "maskesi boş çıkan bölge: " + ", ".join(f"{s} {n}" for s, n in bos.items())]
    metin = "\n".join(satirlar)
    (CIKTI / "ozet.txt").write_text(metin + "\n", encoding="utf-8")
    print(metin)

    # Örnek görsel: her sınıftan ilk 4 bölge, her biri için görüntü / maske / iskelet
    fig, ax = plt.subplots(len(SINIFLAR) * 2, 6, figsize=(15, 13))
    for i, s in enumerate(SINIFLAR):
        ornekler = [b for b in bolgeler if b["sinif"] == s][:4]
        for j, b in enumerate(ornekler):
            img = rdd_oku(b)
            mask = catlak_maskesi(img)
            o = next(k for k in kayitlar if k["ad"] == b["ad"])
            satir, sutun = 2 * i + j // 2, 3 * (j % 2)
            ax[satir, sutun].imshow(img[:, :, ::-1])
            ax[satir, sutun].set_title(f"{s}: {b['ad']}", fontsize=8)
            ax[satir, sutun + 1].imshow(mask, cmap="gray")
            ax[satir, sutun + 1].set_title("maske", fontsize=8)
            ax[satir, sutun + 2].imshow(iskelet_gorseli(img, mask))
            ax[satir, sutun + 2].set_title(
                f"açı {o['aci']:.0f}°, tutarl. {o['tutarlilik']:.2f}\n"
                f"kesişim {o['kesisim']}, hücre {o['hucre']}", fontsize=8)
    for e in ax.flat:
        e.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "ornekler.png", dpi=90)
    plt.close(fig)

    # Doğrultu ve tutarlılık dağılımı
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for s in SINIFLAR:
        d = [k for k in kayitlar if k["sinif"] == s and k["alan"] > 0]
        ax[0].hist([k["aci"] for k in d], bins=12, range=(0, 180), histtype="step", lw=2, label=s)
        ax[1].hist([k["tutarlilik"] for k in d], bins=10, range=(0, 1), histtype="step", lw=2, label=s)
    ax[0].set_xlabel("baskın doğrultu (°)  0 = yatay, 90 = dikey")
    ax[1].set_xlabel("yön tutarlılığı")
    for e in ax:
        e.set_ylabel("bölge sayısı")
        e.legend()
    fig.tight_layout()
    fig.savefig(CIKTI / "yon_dagilimi.png", dpi=90)
    plt.close(fig)
    print(f"görseller: {CIKTI}")


if __name__ == "__main__":
    main()
