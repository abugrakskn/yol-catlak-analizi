"""Tek komutla yol fotoğrafı analizi: maske, çatlak türü, hasar şiddeti ve görsel rapor.

Kullanım:
    .\\.venv\\Scripts\\python.exe scripts\\analiz.py foto.jpg
    .\\.venv\\Scripts\\python.exe scripts\\analiz.py fotograflar\\ --cikti outputs\\analiz

Girdi tek bir görüntü ya da görüntü klasörü olabilir (.jpg, .jpeg, .png).

Çıktılar (--cikti klasörü, varsayılan outputs/analiz/):
    <ad>_rapor.png  görüntü, maske, iskelet ve sonuç metni
    sonuclar.csv    her görüntü: tür, gerekçe, şiddet puanları, düzey, süre

Süre: dosyayı okuma + analiz süresi ölçülür (H3 ölçütü: görüntü başına < 1 sn). Rapor
görselinin çizimi süreye dahil değildir.
"""

import argparse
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

from yol_catlak.analiz import analiz_et
from yol_catlak.iskelet import iskelet, uc_ve_kesisim

UZANTILAR = {".jpg", ".jpeg", ".png"}


def gorselleri_bul(yol: Path) -> list[Path]:
    if yol.is_file():
        return [yol]
    return sorted(p for p in yol.iterdir() if p.suffix.lower() in UZANTILAR)


def rapor_ciz(sonuc: dict, ad: str, hedef: Path) -> None:
    """Görüntü, maske bindirmesi ve iskeletten oluşan rapor görselini kaydeder."""
    img, maske = sonuc["goruntu"], sonuc["maske"]
    rgb = img[:, :, ::-1]
    bindirme = rgb.copy()
    bindirme[maske] = (255, 0, 0)
    isk = iskelet(maske)
    uc, kes = uc_ve_kesisim(isk)
    isk_rgb = np.zeros_like(rgb)
    isk_rgb[isk] = (255, 255, 255)
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    isk_rgb[cv2.dilate(uc.astype(np.uint8), se) > 0] = (0, 255, 0)
    isk_rgb[cv2.dilate(kes.astype(np.uint8), se) > 0] = (255, 0, 0)

    s, o, p = sonuc["siddet"], sonuc["olculer"], sonuc["siddet"]["puanlar"]
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
    for e, resim, baslik in zip(ax, (rgb, bindirme, isk_rgb), ("görüntü", "çatlak maskesi", "iskelet (uç yeşil, kesişim kırmızı)")):
        e.imshow(resim)
        e.set_title(baslik, fontsize=9)
        e.axis("off")
    fig.suptitle(
        f"{ad}  |  tür: {sonuc['tur']} ({sonuc['gerekce']})  |  şiddet: {s['duzey'].upper()} ({s['toplam']}/8)\n"
        f"uzunluk {o['uzunluk']:.0f} px [{p['uzunluk']}], yoğunluk %{100 * o['yogunluk']:.1f} [{p['yogunluk']}], "
        f"kesişim {o['kesisim']} [{p['dallanma']}], tür puanı [{p['tur']}]",
        fontsize=9,
    )
    fig.tight_layout()
    fig.savefig(hedef, dpi=90)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description="Yol fotoğrafında çatlak türü ve hasar şiddeti analizi")
    ap.add_argument("girdi", type=Path, help="görüntü dosyası ya da klasörü")
    ap.add_argument("--cikti", type=Path, default=KOK / "outputs" / "analiz")
    ap.add_argument("--gorselsiz", action="store_true", help="rapor görseli üretme (yalnızca CSV)")
    arg = ap.parse_args()

    dosyalar = gorselleri_bul(arg.girdi)
    if not dosyalar:
        raise SystemExit(f"{arg.girdi} içinde görüntü bulunamadı")
    arg.cikti.mkdir(parents=True, exist_ok=True)

    satirlar, sureler = [], []
    for dosya in dosyalar:
        t0 = time.perf_counter()
        img = cv2.imread(str(dosya))
        if img is None:
            print(f"okunamadı: {dosya}")
            continue
        sonuc = analiz_et(img)
        sure = 1000 * (time.perf_counter() - t0)
        sureler.append(sure)

        s = sonuc["siddet"]
        print(f"{dosya.name:<28} {img.shape[1]}x{img.shape[0]:<6} tür {sonuc['tur']:<9} "
              f"şiddet {s['duzey']:<7} ({s['toplam']}/8)  {sure:6.1f} ms")
        satirlar.append({"dosya": dosya.name, "genislik": img.shape[1], "yukseklik": img.shape[0],
                         "tur": sonuc["tur"], "gerekce": sonuc["gerekce"],
                         **{f"puan_{k}": v for k, v in s["puanlar"].items()},
                         "toplam": s["toplam"], "duzey": s["duzey"], "sure_ms": round(sure, 1)})
        if not arg.gorselsiz:
            rapor_ciz(sonuc, dosya.name, arg.cikti / f"{dosya.stem}_rapor.png")

    with open(arg.cikti / "sonuclar.csv", "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        yazici.writeheader()
        yazici.writerows(satirlar)
    print(f"\n{len(sureler)} görüntü, süre ortalama {np.mean(sureler):.1f} ms, en çok {max(sureler):.1f} ms")
    print(f"çıktılar: {arg.cikti}")


if __name__ == "__main__":
    main()
