"""H4: çukur tespitini RDD2022'de değerlendirir (doğrulamada tarama, testte bir kez ölçüm).

Pozitif örnekler: çukur (D40) bölgeleri. Negatif örnekler: çatlak bölgeleri (boyuna, enine,
timsah). Hedef yalnızca recall (>= %60), ama her şeye "çukur" demek de %100 recall verir. Bu
yüzden çatlak bölgelerinde yanlış alarm oranı da ölçülür ve eşikler ikisini birlikte gözeten
Youden ölçütüyle (recall - yanlış alarm oranı) seçilir.

Çıktılar (outputs/cukur_tespiti/):
    tarama.txt   doğrulamada en iyi 15 ayar
    sonuclar.txt seçili ayarla doğrulama ve test sonuçları
    ornekler.png test kümesinden doğru bulunan, kaçırılan ve yanlış alarm örnekleri

Kullanım:
    .\\.venv\\Scripts\\python.exe scripts\\cukur_degerlendir.py --yalniz-tarama  # yalnızca doğrulama
    .\\.venv\\Scripts\\python.exe scripts\\cukur_degerlendir.py                  # + test ölçümü

Not (dürüstlük kaydı): Test kümesi bir kez, tarama yapılmadan önce elle seçilmiş ön ayarla
(ON_AYAR) yanlışlıkla ölçüldü. Sonra doğrulamada seçilen ayarla (cukur.PARAMETRELER) ikinci
kez ölçüldü. Ayar seçimi yalnızca doğrulama sonucuna göre yapıldı; iki test sonucu da
raporlanır.
"""

import argparse
import itertools
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from yol_catlak.cukur import PARAMETRELER, cukur_bul
from yol_catlak.veri import rdd_bolgeleri, rdd_oku

CIKTI = KOK / "outputs" / "cukur_tespiti"
CATLAK = ("boyuna", "enine", "timsah")

KAT = (0.75, 1.0, 1.5)
ACMA_K = (5, 7, 9)
MIN_ALAN_ORANI = (0.02, 0.04, 0.08)
MIN_DOLULUK = (0.3, 0.4, 0.5)
MIN_KONTRAST = (10, 15, 20, 30)

# Taramadan önce elle seçilmiş ön ayar (bkz. dosya başındaki not)
ON_AYAR = {**PARAMETRELER, "kat": 1.0, "acma_k": 7, "min_alan_orani": 0.04, "min_doluluk": 0.4, "min_kontrast": 15}


def ornekler(kume: str) -> list[tuple[dict, bool]]:
    """(bölge, çukur mu) çiftleri."""
    return ([(b, True) for b in rdd_bolgeleri(kume, siniflar=("cukur",))]
            + [(b, False) for b in rdd_bolgeleri(kume, siniflar=CATLAK)])


def olcum(gercek: list[bool], tahmin: list[bool]) -> dict:
    tp = sum(g and t for g, t in zip(gercek, tahmin))
    fp = sum(t and not g for g, t in zip(gercek, tahmin))
    pozitif, negatif = sum(gercek), len(gercek) - sum(gercek)
    return {"recall": tp / pozitif, "yanlis_alarm": fp / negatif,
            "precision": tp / (tp + fp) if tp + fp else 0.0, "tp": tp, "fp": fp, "poz": pozitif, "neg": negatif}


def satir(ad: str, m: dict) -> str:
    return (f"{ad:<10} recall {m['recall']:.3f} ({m['tp']}/{m['poz']})   yanlış alarm {m['yanlis_alarm']:.3f} "
            f"({m['fp']}/{m['neg']} çatlak bölgesi)   precision {m['precision']:.3f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--yalniz-tarama", action="store_true", help="test kümesine bakmadan yalnızca doğrulamada tara")
    arg = ap.parse_args()
    CIKTI.mkdir(parents=True, exist_ok=True)
    val = ornekler("val")
    val_img = [rdd_oku(b) for b, _ in val]
    gercek = [g for _, g in val]

    # Tarama: aday maskesi (kat, açma) başına bir kez çıkarılır; eşikler bileşen ölçülerine uygulanır
    sonuclar = []
    for kat, acma in itertools.product(KAT, ACMA_K):
        p = {**PARAMETRELER, "kat": kat, "acma_k": acma, "min_alan_orani": 0, "min_doluluk": 0, "min_kontrast": -999}
        adaylar = [cukur_bul(img, p)[2] for img in val_img]
        for a, d, k in itertools.product(MIN_ALAN_ORANI, MIN_DOLULUK, MIN_KONTRAST):
            tahmin = [any(o["alan_orani"] >= a and o["doluluk"] >= d and o["kontrast"] >= k for o in olc) for olc in adaylar]
            m = olcum(gercek, tahmin)
            sonuclar.append((m["recall"] - m["yanlis_alarm"], {"kat": kat, "acma_k": acma, "min_alan_orani": a,
                                                                "min_doluluk": d, "min_kontrast": k}, m))
    sonuclar.sort(key=lambda s: -s[0])
    metin = [f"RDD2022 doğrulama: {sum(gercek)} çukur, {len(gercek) - sum(gercek)} çatlak bölgesi, {len(sonuclar)} ayar",
             "sıralama: Youden = recall - yanlış alarm", ""]
    for j, ayar, m in sonuclar[:15]:
        metin.append(f"J {j:.3f}  recall {m['recall']:.3f}  yanlış alarm {m['yanlis_alarm']:.3f}  {ayar}")
    (CIKTI / "tarama.txt").write_text("\n".join(metin) + "\n", encoding="utf-8")
    print("\n".join(metin))
    if arg.yalniz_tarama:
        return

    # Seçili ayarla (cukur.PARAMETRELER) doğrulama ve test; karşılaştırma için ön ayarla test
    test = ornekler("test")
    test_img = [rdd_oku(b) for b, _ in test]
    test_gercek = [g for _, g in test]
    test_tahmin = [cukur_bul(img)[0] for img in test_img]
    m_val = olcum(gercek, [cukur_bul(img)[0] for img in val_img])
    m_test = olcum(test_gercek, test_tahmin)
    m_on = olcum(test_gercek, [cukur_bul(img, ON_AYAR)[0] for img in test_img])
    rapor = ["H4: çukur tespiti (RDD2022 Czech)", f"seçili parametreler (doğrulamada): {PARAMETRELER}",
             "hedef: test recall >= 0,60", "",
             satir("doğrulama", m_val), satir("TEST", m_test), "",
             "taramadan önceki ön ayarla (test kümesine ilk bakış, bkz. betik başındaki not):",
             satir("TEST", m_on)]
    (CIKTI / "sonuclar.txt").write_text("\n".join(rapor) + "\n", encoding="utf-8")
    print("\n" + "\n".join(rapor))

    # Test örnekleri: doğru bulunan, kaçırılan, yanlış alarm (her birinden 5)
    gruplar = {
        "bulundu": [i for i, (b, g) in enumerate(test) if g and test_tahmin[i]],
        "kaçırıldı": [i for i, (b, g) in enumerate(test) if g and not test_tahmin[i]],
        "yanlış alarm": [i for i, (b, g) in enumerate(test) if not g and test_tahmin[i]],
    }
    fig, ax = plt.subplots(3, 10, figsize=(18, 6))
    for satir_ax, (ad, sira) in zip(ax, gruplar.items()):
        for j, i in enumerate(sira[:5]):
            img = test_img[i]
            _, maske, _ = cukur_bul(img)
            satir_ax[2 * j].imshow(img[:, :, ::-1])
            satir_ax[2 * j].set_title(f"{ad}: {test[i][0]['sinif']}", fontsize=7)
            satir_ax[2 * j + 1].imshow(maske, cmap="gray", vmin=0, vmax=1)
            satir_ax[2 * j + 1].set_title("çukur maskesi", fontsize=7)
        for e in satir_ax:
            e.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "ornekler.png", dpi=85)
    plt.close(fig)
    print(f"görsel: {CIKTI / 'ornekler.png'}")


if __name__ == "__main__":
    main()
