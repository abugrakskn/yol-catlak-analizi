"""Bölütleme ölçeğini ve tür kuralı eşiklerini RDD2022 doğrulama kümesinde birlikte tarar.

Yalnızca doğrulama kümesi (150 bölge) kullanılır. Test kümesindeki ölçüm ayrı bir aşamada,
seçilen ayarla bir kez yapılacak (eval/siniflandirma-degerlendirme).

Tarananlar:
    bölütleme : Gauss boyutu, black-hat SE, eşik katsayısı, bileşen boyu (4 aday)
    kenar     : bölge maskesinden atılan kenar şeridi (0, 3, 6 px)
    eşikler   : timsah_kesisim, timsah_uc, timsah_tutarlilik, enine_aci

Çıktılar (outputs/siniflandirma/):
    tarama.txt   en iyi 30 ayar (doğruluk, ayarlar, karışıklık matrisi)
    ornekler.png seçilen ayarla her sınıftan doğrulama örnekleri (gerçek / tahmin)
"""

import itertools
import sys
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from yol_catlak.hat import PARAMETRELER, RDD_PARAMETRELER, catlak_maskesi
from yol_catlak.iskelet import iskelet_ozellikleri
from yol_catlak.siniflandirma import ESIKLER, TURLER, bolge_turu, kenari_temizle, tur_belirle
from yol_catlak.veri import rdd_bolgeleri, rdd_oku

CIKTI = KOK / "outputs" / "siniflandirma"

# (filtre_k, se, kat, min_uzunluk); min_alan = 15, grup_k = 5
BOLUTLEME = [(3, 9, 2.0, 15), (3, 11, 2.0, 20), (5, 11, 2.0, 20), (3, 9, 2.5, 15)]
KENAR = (0, 3, 6)
TIMSAH_KESISIM = (2, 3, 4, 5, 6, 99)  # 99 = kesişim koşulu kapalı
TIMSAH_UC = (30, 40, 60, 80, 9999)  # 9999 = uç koşulu kapalı
TIMSAH_TUTARLILIK = (0.3, 0.4, 0.5, 1.0)  # 1.0 = tutarlılık koşulu kapalı
ENINE_ACI = (10, 15, 20, 25, 30)


def matris(gercek, tahmin) -> list[list[int]]:
    """Satır = gerçek sınıf, sütun = tahmin (boyuna, enine, timsah)."""
    say = Counter(zip(gercek, tahmin))
    return [[say[(g, t)] for t in TURLER] for g in TURLER]


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    bolgeler = rdd_bolgeleri("val")
    gercek = [b["sinif"] for b in bolgeler]
    goruntuler = [rdd_oku(b) for b in bolgeler]

    sonuclar = []
    for fk, se, kat, mu in BOLUTLEME:
        p = {**PARAMETRELER, "filtre_k": fk, "se": se, "kat": kat, "min_uzunluk": mu, "min_alan": 15, "grup_k": 5}
        maskeler = [catlak_maskesi(img, p) for img in goruntuler]
        for kenar in KENAR:
            # ölçüler bölütleme + kenar başına bir kez hesaplanır, eşikler bunların üstünde denenir
            olculer = [iskelet_ozellikleri(kenari_temizle(m, kenar)) for m in maskeler]
            for k, u, c, t in itertools.product(TIMSAH_KESISIM, TIMSAH_UC, TIMSAH_TUTARLILIK, ENINE_ACI):
                e = {"kenar": kenar, "timsah_kesisim": k, "timsah_uc": u, "timsah_tutarlilik": c, "enine_aci": t}
                tahmin = [tur_belirle(o, e)[0] for o in olculer]
                dogruluk = sum(g == t for g, t in zip(gercek, tahmin)) / len(gercek)
                sonuclar.append((dogruluk, (fk, se, kat, mu), e, matris(gercek, tahmin)))

    sonuclar.sort(key=lambda s: -s[0])
    satirlar = [f"RDD2022 doğrulama: {len(bolgeler)} bölge, {len(sonuclar)} ayar denendi",
                "bölütleme = (Gauss, SE, kat, min_uzunluk); matris satırı gerçek, sütunu tahmin (b, e, t)", ""]
    for d, bol, e, m in sonuclar[:30]:
        esik = " ".join(f"{k}={v}" for k, v in e.items())
        satirlar.append(f"{d:.3f}  {bol}  {esik}  {m}")
    metin = "\n".join(satirlar)
    (CIKTI / "tarama.txt").write_text(metin + "\n", encoding="utf-8")
    print(metin)

    # Kodda seçili ayar (hat.RDD_PARAMETRELER + siniflandirma.ESIKLER) ile doğrulama sonucu
    tahmin = [bolge_turu(img)[0] for img in goruntuler]
    dogruluk = sum(g == t for g, t in zip(gercek, tahmin)) / len(gercek)
    print(f"\nseçili ayar: {dogruluk:.3f} doğruluk, matris {matris(gercek, tahmin)}")
    sec = (RDD_PARAMETRELER["filtre_k"], RDD_PARAMETRELER["se"], RDD_PARAMETRELER["kat"], RDD_PARAMETRELER["min_uzunluk"])
    print(f"bölütleme {sec}, eşikler {ESIKLER}")

    # Örnekler: her sınıftan ilk 6 bölge, başlıkta gerçek ve tahmin
    fig, ax = plt.subplots(3, 6, figsize=(15, 8))
    for satir, sinif in zip(ax, TURLER):
        sira = [i for i, g in enumerate(gercek) if g == sinif][:6]
        for eksen, i in zip(satir, sira):
            tur, gerekce, _ = bolge_turu(goruntuler[i])
            eksen.imshow(goruntuler[i][:, :, ::-1])
            renk = "green" if tur == sinif else "red"
            eksen.set_title(f"gerçek {sinif} / tahmin {tur}\n{gerekce}", fontsize=7, color=renk)
        for eksen in satir:
            eksen.axis("off")
    fig.tight_layout()
    fig.savefig(CIKTI / "ornekler.png", dpi=90)
    plt.close(fig)
    print(f"görsel: {CIKTI / 'ornekler.png'}")


if __name__ == "__main__":
    main()
