"""H2 ölçümü: kural tabanlı tür sınıflandırıcıyı RDD2022 test kümesinde değerlendirir.

Ayarlar doğrulama kümesinde seçildi ve sabit (hat.RDD_PARAMETRELER, siniflandirma.ESIKLER).
Test kümesi (300 bölge) yalnızca burada, bir kez kullanılır. Karşılaştırma için doğrulama
sonucu da yazılır.

Hedef (öneri formu, H2): >= 300 çatlak bölgesinde doğruluk >= %75.

Çıktılar (outputs/siniflandirma_degerlendirme/):
    sonuclar.txt       doğruluk, %95 güven aralığı, sınıf bazında precision/recall, matris, süre
    tahminler_test.csv her test bölgesi: gerçek, tahmin, gerekçe, ölçüler
    karisiklik.png     test karışıklık matrisi
    hatalar.png        her hata türünden örnekler: görüntü ve iskelet (uç yeşil, kesişim kırmızı)
"""

import csv
import math
import sys
import time
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from yol_catlak.hat import RDD_PARAMETRELER, catlak_maskesi
from yol_catlak.iskelet import iskelet, uc_ve_kesisim
from yol_catlak.siniflandirma import ESIKLER, TURLER, bolge_turu, kenari_temizle
from yol_catlak.veri import rdd_bolgeleri, rdd_oku

CIKTI = KOK / "outputs" / "siniflandirma_degerlendirme"
HATA_ORNEGI = 3  # her (gerçek, tahmin) hata çifti için gösterilecek örnek sayısı


def degerlendir(kume: str) -> list[dict]:
    """Bir kümedeki tüm bölgeleri sınıflandırır; her bölge için bir kayıt döndürür."""
    kayitlar = []
    for b in rdd_bolgeleri(kume):
        img = rdd_oku(b)
        t0 = time.perf_counter()
        tur, gerekce, o = bolge_turu(img)
        sure = time.perf_counter() - t0
        kayitlar.append({"ad": b["ad"], "gercek": b["sinif"], "tahmin": tur, "gerekce": gerekce,
                         "sure_ms": 1000 * sure, **o})
    return kayitlar


def ozet(kayitlar: list[dict], baslik: str) -> list[str]:
    """Doğruluk, güven aralığı, sınıf bazında P/R ve karışıklık matrisini metin olarak verir."""
    n = len(kayitlar)
    dogru = sum(k["gercek"] == k["tahmin"] for k in kayitlar)
    d = dogru / n
    # Doğruluğun %95 güven aralığı (normal yaklaşımı): n bölgelik örneklemin belirsizliği
    yari = 1.96 * math.sqrt(d * (1 - d) / n)
    say = Counter((k["gercek"], k["tahmin"]) for k in kayitlar)
    satirlar = [f"== {baslik}: {n} bölge",
                f"doğruluk: {d:.3f} ({dogru}/{n}), %95 güven aralığı {d - yari:.3f}-{d + yari:.3f}",
                f"belirsiz (boş maske): {sum(k['tahmin'] == 'belirsiz' for k in kayitlar)}",
                "", f"{'sınıf':<8} {'precision':>9} {'recall':>7}"]
    for t in TURLER:
        tp = say[(t, t)]
        tahmin_t = sum(v for (g, h), v in say.items() if h == t)
        gercek_t = sum(v for (g, h), v in say.items() if g == t)
        satirlar.append(f"{t:<8} {tp / max(tahmin_t, 1):>9.3f} {tp / max(gercek_t, 1):>7.3f}")
    satirlar += ["", "karışıklık matrisi (satır = gerçek, sütun = tahmin)",
                 f"{'':<8}" + "".join(f"{t:>8}" for t in TURLER)]
    for g in TURLER:
        satirlar.append(f"{g:<8}" + "".join(f"{say[(g, t)]:>8}" for t in TURLER))
    sureler = [k["sure_ms"] for k in kayitlar]
    satirlar += ["", f"bölge başına süre: ortalama {np.mean(sureler):.1f} ms, en çok {max(sureler):.1f} ms", ""]
    return satirlar


def iskelet_gorseli(img):
    """Görüntünün üstüne sınıflandırıcının gördüğü iskeleti çizer."""
    mask = kenari_temizle(catlak_maskesi(img, RDD_PARAMETRELER), ESIKLER["kenar"])
    isk = iskelet(mask)
    uc, kes = uc_ve_kesisim(isk)
    rgb = img[:, :, ::-1].copy() // 2
    rgb[isk] = (255, 255, 255)
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    rgb[cv2.dilate(uc.astype(np.uint8), se) > 0] = (0, 255, 0)
    rgb[cv2.dilate(kes.astype(np.uint8), se) > 0] = (255, 0, 0)
    return rgb


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    val = degerlendir("val")
    test = degerlendir("test")

    satirlar = ["H2: kural tabanlı çatlak türü sınıflandırma (RDD2022 Czech)",
                f"bölütleme: {RDD_PARAMETRELER}", f"eşikler: {ESIKLER}", ""]
    satirlar += ozet(val, "doğrulama (ayar burada seçildi)")
    satirlar += ozet(test, "TEST")
    metin = "\n".join(satirlar)
    (CIKTI / "sonuclar.txt").write_text(metin, encoding="utf-8")
    print(metin)

    with open(CIKTI / "tahminler_test.csv", "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=list(test[0]))
        yazici.writeheader()
        yazici.writerows(test)

    # Karışıklık matrisi görseli
    say = Counter((k["gercek"], k["tahmin"]) for k in test)
    m = np.array([[say[(g, t)] for t in TURLER] for g in TURLER])
    fig, ax = plt.subplots(figsize=(4.5, 4))
    ax.imshow(m, cmap="Blues")
    for i in range(3):
        for j in range(3):
            ax.text(j, i, m[i, j], ha="center", va="center", color="white" if m[i, j] > m.max() / 2 else "black")
    ax.set_xticks(range(3), TURLER)
    ax.set_yticks(range(3), TURLER)
    ax.set_xlabel("tahmin")
    ax.set_ylabel("gerçek")
    dogruluk = np.trace(m) / m.sum()
    ax.set_title(f"RDD2022 test, doğruluk {dogruluk:.3f}")
    fig.tight_layout()
    fig.savefig(CIKTI / "karisiklik.png", dpi=100)
    plt.close(fig)

    # Hata örnekleri: her (gerçek, tahmin) hata çifti bir satır
    ciftler = [(g, t) for g in TURLER for t in TURLER if g != t]
    bolge = {b["ad"]: b for b in rdd_bolgeleri("test")}
    fig, ax = plt.subplots(len(ciftler), 2 * HATA_ORNEGI, figsize=(15, 2.6 * len(ciftler)))
    for satir, (g, t) in zip(ax, ciftler):
        hatalar = [k for k in test if k["gercek"] == g and k["tahmin"] == t][:HATA_ORNEGI]
        for j, k in enumerate(hatalar):
            img = rdd_oku(bolge[k["ad"]])
            satir[2 * j].imshow(img[:, :, ::-1])
            satir[2 * j].set_title(f"gerçek {g} -> tahmin {t}\n{k['ad']}", fontsize=7)
            satir[2 * j + 1].imshow(iskelet_gorseli(img))
            satir[2 * j + 1].set_title(k["gerekce"], fontsize=7)
        for e in satir:
            e.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "hatalar.png", dpi=80)
    plt.close(fig)
    print(f"görseller: {CIKTI}")


if __name__ == "__main__":
    main()
