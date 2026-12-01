"""Hasar şiddeti skorunu sınar ve doğrulama verisinde nasıl dağıldığını gösterir.

Elle etiketlenmiş şiddet verisi henüz yok (İstanbul kümesi, görev 14). Bu yüzden üç kontrol
yapılır:
1. Sentetik şekiller: kısa ince çizgi -> düşük, birkaç uzun çatlak -> orta, ağ -> yüksek.
2. CFD doğrulama: skor hem tahmin edilen maskeden hem elle çizilmiş etiket maskesinden
   hesaplanır. İki düzeyin uyumu, skorun bölütleme hatalarına ne kadar dayanıklı olduğunu
   gösterir.
3. RDD2022 doğrulama: türlere göre düzey dağılımı. Timsah sırtı bölgelerinin daha yüksek
   düzey alması beklenir.

Yalnızca doğrulama kümeleri kullanılır.

Çıktılar (outputs/hasar_siddeti/):
    sonuclar.txt  üç kontrolün sonuçları
    ornekler.png  CFD doğrulamadan her düzeyden örnekler (görüntü + maske + puanlar)
"""

import sys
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
from yol_catlak.iskelet import iskelet_ozellikleri
from yol_catlak.siddet import siddet
from yol_catlak.siniflandirma import ESIKLER, kenari_temizle, tur_belirle
from yol_catlak.veri import cfd_adlari, cfd_oku, rdd_bolgeleri, rdd_oku

CIKTI = KOK / "outputs" / "hasar_siddeti"
DUZEY = ("düşük", "orta", "yüksek")


def maske_siddeti(mask: np.ndarray) -> dict:
    """Bir maskeden tür ve şiddet hesaplar."""
    o = iskelet_ozellikleri(mask)
    tur = tur_belirle(o)[0]
    return {"tur": tur, **siddet(o, min(mask.shape), tur)}


def sentetik() -> list[tuple[str, str, str]]:
    """(şekil, beklenen düzey, bulunan düzey) listesi. Tuval CFD boyutunda (480x320)."""
    def tuval():
        return np.zeros((320, 480), np.uint8)

    kisa = tuval()
    cv2.line(kisa, (200, 150), (300, 170), 1, 3)  # görüntüyü geçmeyen kısa ince çatlak
    uzun = tuval()
    for y in (80, 160, 240):  # görüntüyü boydan boya geçen üç çatlak
        cv2.line(uzun, (0, y), (479, y + 30), 1, 5)
    ag = tuval()
    for v in range(40, 480, 50):  # sık ağ (timsah sırtı benzeri)
        cv2.line(ag, (v, 0), (v - 30, 319), 1, 5)
    for v in range(30, 320, 50):
        cv2.line(ag, (0, v), (479, v + 20), 1, 5)
    return [(ad, beklenen, maske_siddeti(m > 0)["duzey"])
            for ad, beklenen, m in (("kısa çizgi", "düşük", kisa), ("üç uzun çatlak", "orta", uzun), ("ağ", "yüksek", ag))]


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    satirlar = ["1) Sentetik şekiller"]
    for ad, beklenen, bulunan in sentetik():
        satirlar.append(f"   {ad:<15} beklenen {beklenen:<7} bulunan {bulunan:<7} {'tamam' if beklenen == bulunan else 'FARKLI'}")

    # 2) CFD doğrulama: tahmin maskesi ile etiket maskesinden çıkan düzeyin uyumu
    cfd = []
    for ad in cfd_adlari("val"):
        img, etiket = cfd_oku(ad)
        tahmin_maske = catlak_maskesi(img)
        cfd.append((ad, img, tahmin_maske, maske_siddeti(tahmin_maske), maske_siddeti(etiket)))
    uyum = np.mean([t["duzey"] == e["duzey"] for _, _, _, t, e in cfd])
    say = Counter((e["duzey"], t["duzey"]) for _, _, _, t, e in cfd)
    satirlar += ["", f"2) CFD doğrulama ({len(cfd)} görüntü): tahmin maskesi ile etiket maskesinin düzey uyumu {uyum:.3f}",
                 "   satır = etiket maskesinden, sütun = tahmin maskesinden",
                 "   " + f"{'':<8}" + "".join(f"{d:>8}" for d in DUZEY)]
    for e in DUZEY:
        satirlar.append("   " + f"{e:<8}" + "".join(f"{say[(e, t)]:>8}" for t in DUZEY))

    # 3) RDD2022 doğrulama: gerçek türe göre düzey dağılımı
    satirlar += ["", "3) RDD2022 doğrulama: gerçek türe göre düzey dağılımı",
                 "   " + f"{'tür':<8}" + "".join(f"{d:>8}" for d in DUZEY) + f"{'ort. puan':>11}"]
    for sinif in ("boyuna", "enine", "timsah"):
        sonuc = [maske_siddeti(kenari_temizle(catlak_maskesi(rdd_oku(b), RDD_PARAMETRELER), ESIKLER["kenar"]))
                 for b in rdd_bolgeleri("val", siniflar=(sinif,))]
        dag = Counter(s["duzey"] for s in sonuc)
        satirlar.append("   " + f"{sinif:<8}" + "".join(f"{dag[d]:>8}" for d in DUZEY)
                        + f"{np.mean([s['toplam'] for s in sonuc]):>11.2f}")

    metin = "\n".join(satirlar)
    (CIKTI / "sonuclar.txt").write_text(metin + "\n", encoding="utf-8")
    print(metin)

    # Her düzeyden en fazla 3 CFD örneği: görüntü ve tahmin maskesi, başlıkta puanlar
    fig, ax = plt.subplots(3, 6, figsize=(15, 7))
    for satir, duzey in zip(ax, DUZEY):
        ornekler = [c for c in cfd if c[3]["duzey"] == duzey][:3]
        for j, (ad, img, maske, s, _) in enumerate(ornekler):
            p = s["puanlar"]
            satir[2 * j].imshow(img[:, :, ::-1])
            satir[2 * j].set_title(f"{ad}: {duzey} ({s['toplam']}/8)", fontsize=8)
            satir[2 * j + 1].imshow(maske, cmap="gray")
            satir[2 * j + 1].set_title(
                f"uz {p['uzunluk']} yoğ {p['yogunluk']} dal {p['dallanma']} tür {p['tur']} ({s['tur']})", fontsize=7)
        for e in satir:
            e.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "ornekler.png", dpi=90)
    plt.close(fig)
    print(f"görsel: {CIKTI / 'ornekler.png'}")


if __name__ == "__main__":
    main()
