"""RDD2022 Czech kutu etiketlerinden çatlak ve çukur bölgelerini kırpar.

Sınıflar (RDD2022 etiketleri):
    D00 -> boyuna   (yol doğrultusunda uzanan çatlak)
    D10 -> enine    (yola dik uzanan çatlak)
    D20 -> timsah   (timsah sırtı / ağ şeklinde çatlak)
    D40 -> cukur    (H4 için, ayrı tutulur)

Seçim:
- Çok küçük kutular atılır: kısa kenar < 20 px ya da uzun kenar < 40 px. Bu boyutta
  iskelet ölçümleri anlamlı olmuyor.
- Çatlak sınıflarından en fazla 150'şer kutu sabit tohumla rastgele seçilir. D20 sayısı
  bunun altında kaldığı için hepsi alınır. Toplam ~440 bölge (H2 ölçütü: >= 300).
- Kırpılan bölge kutunun her yönde %10 genişletilmiş halidir (çatlağın ucu kutu
  kenarına denk gelmesin diye).
- Bölgeler 1/3 doğrulama (kural eşiklerini ayarlamak için) ve 2/3 test olarak ayrılır.

Girdi : data/raw/rdd2022/Czech/train/  (scripts/rdd2022_indir.py ile indirilir)
Çıktı : data/rdd2022/bolgeler/<sinif>/<goruntu>_<n>.jpg
        data/rdd2022/bolgeler.csv     ad, sinif, kume, kaynak görüntü, kutu
        outputs/rdd2022_hazirlama/ornekler.png
"""

import csv
import random
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

KOK = Path(__file__).resolve().parents[1]
HAM = KOK / "data" / "raw" / "rdd2022" / "Czech" / "train"
HEDEF = KOK / "data" / "rdd2022"
CIKTI = KOK / "outputs" / "rdd2022_hazirlama"

SINIFLAR = {"D00": "boyuna", "D10": "enine", "D20": "timsah", "D40": "cukur"}
CATLAK_SINIFI_BASINA = 150
MIN_KISA, MIN_UZUN = 20, 40
PAY = 0.10
DOGRULAMA_ORANI = 1 / 3
TOHUM = 42


def kutulari_oku() -> list[dict]:
    kutular = []
    for xml in sorted((HAM / "annotations" / "xmls").glob("*.xml")):
        for n, nesne in enumerate(ET.parse(xml).getroot().iter("object")):
            etiket = nesne.findtext("name")
            if etiket not in SINIFLAR:
                continue
            b = nesne.find("bndbox")
            x1, y1, x2, y2 = (int(float(b.findtext(k))) for k in ("xmin", "ymin", "xmax", "ymax"))
            w, h = x2 - x1, y2 - y1
            if min(w, h) < MIN_KISA or max(w, h) < MIN_UZUN:
                continue
            kutular.append({"goruntu": xml.stem, "n": n, "sinif": SINIFLAR[etiket], "kutu": (x1, y1, x2, y2)})
    return kutular


def kirp(img, kutu):
    x1, y1, x2, y2 = kutu
    px, py = round((x2 - x1) * PAY), round((y2 - y1) * PAY)
    h, w = img.shape[:2]
    return img[max(0, y1 - py) : min(h, y2 + py), max(0, x1 - px) : min(w, x2 + px)]


def main() -> None:
    if not HAM.exists():
        raise SystemExit(f"{HAM} yok. Önce scripts/rdd2022_indir.py çalıştırın.")
    rng = random.Random(TOHUM)
    tum = kutulari_oku()
    print("boyut filtresinden sonra:", Counter(k["sinif"] for k in tum))

    secilen = []
    for sinif in SINIFLAR.values():
        grup = [k for k in tum if k["sinif"] == sinif]
        rng.shuffle(grup)
        if sinif != "cukur":
            grup = grup[:CATLAK_SINIFI_BASINA]
        n_val = round(len(grup) * DOGRULAMA_ORANI)
        for i, k in enumerate(grup):
            k["kume"] = "val" if i < n_val else "test"
        secilen += grup

    satirlar = []
    for k in sorted(secilen, key=lambda k: (k["goruntu"], k["n"])):
        img = cv2.imread(str(HAM / "images" / f"{k['goruntu']}.jpg"))
        ad = f"{k['goruntu']}_{k['n']}"
        yol = HEDEF / "bolgeler" / k["sinif"] / f"{ad}.jpg"
        yol.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(yol), kirp(img, k["kutu"]))
        satirlar.append([ad, k["sinif"], k["kume"], k["goruntu"], *k["kutu"]])

    with open(HEDEF / "bolgeler.csv", "w", newline="", encoding="utf-8") as f:
        yazici = csv.writer(f)
        yazici.writerow(["ad", "sinif", "kume", "goruntu", "xmin", "ymin", "xmax", "ymax"])
        yazici.writerows(satirlar)

    sayim = Counter((s[1], s[2]) for s in satirlar)
    print(f"\n{'sınıf':<8} {'val':>4} {'test':>5}")
    for sinif in SINIFLAR.values():
        print(f"{sinif:<8} {sayim[(sinif, 'val')]:>4} {sayim[(sinif, 'test')]:>5}")
    catlak = sum(v for (s, _), v in sayim.items() if s != "cukur")
    print(f"çatlak bölgesi toplamı: {catlak}")

    CIKTI.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(4, 5, figsize=(14, 11))
    for satir, sinif in zip(ax, SINIFLAR.values()):
        ornekler = [s for s in satirlar if s[1] == sinif][:5]
        for eksen, s in zip(satir, ornekler):
            eksen.imshow(cv2.imread(str(HEDEF / "bolgeler" / sinif / f"{s[0]}.jpg"))[:, :, ::-1])
            eksen.set_title(f"{sinif}: {s[0]}", fontsize=8)
        for eksen in satir:
            eksen.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "ornekler.png", dpi=90)
    plt.close(fig)
    print(f"örnek görsel: {CIKTI / 'ornekler.png'}")


if __name__ == "__main__":
    main()
