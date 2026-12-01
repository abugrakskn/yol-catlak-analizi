"""Bölütleme hattının parametrelerini CFD doğrulama kümesinde birlikte tarar.

Önceki aşamalarda her adım ayrı ayrı ayarlandı. Burada ön işleme filtresi, black-hat SE
boyutu, eşik katsayısı ve bileşen filtresi birlikte taranır, çünkü birbirlerini etkilerler
(ör. düşük eşik daha çok gürültü üretir ama temizleme onu atabilir).

Seçim ölçütü: doğrulama kümesinde 2 px toleranslı F1. Test kümesine bu betikte hiç bakılmaz.
Kapama (3x3) ve min_alan (30) sabit; önceki aşamada etkileri çok küçüktü.

Çıktı: outputs/bolutleme_degerlendirme/tarama.txt (F1_2'ye göre sıralı)
"""

import itertools
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from yol_catlak.bolutleme import black_hat, istatistik_esik
from yol_catlak.metrikler import degerlendir
from yol_catlak.on_isleme import on_isle
from yol_catlak.temizleme import temizle
from yol_catlak.veri import cfd_adlari, cfd_oku

CIKTI = KOK / "outputs" / "bolutleme_degerlendirme"

FILTRE = [("gauss", 3), ("gauss", 5), ("gauss", 7), ("median", 5)]
SE = (15, 21, 27)
KAT = (1.5, 2.0, 2.5, 3.0)
GRUP = (7, 11, 15)
MIN_UZUNLUK = (30, 60)


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    ornekler = [cfd_oku(ad) for ad in cfd_adlari("val")]
    baslangic = time.time()
    sonuclar = []
    for filtre, k in FILTRE:
        griler = [on_isle(img, filtre=filtre, k=k) for img, _ in ornekler]
        for se in SE:
            bhler = [black_hat(g, se) for g in griler]
            for kat in KAT:
                hamlar = [istatistik_esik(b, kat) for b in bhler]
                for grup, mu in itertools.product(GRUP, MIN_UZUNLUK):
                    ciftler = (
                        (temizle(h, min_uzunluk=mu, grup_k=grup), m)
                        for h, (_, m) in zip(hamlar, ornekler)
                    )
                    s = degerlendir(ciftler, toleranslar=(2,))[2]
                    sonuclar.append(((filtre, k, se, kat, grup, mu), s))
        print(f"{filtre} {k} bitti ({time.time() - baslangic:.0f} sn)")

    sonuclar.sort(key=lambda x: x[1].f1, reverse=True)
    satirlar = [f"{'filtre':<7} {'k':>2} {'se':>3} {'kat':>4} {'grup':>4} {'min_uz':>6}   {'P2':>5} {'R2':>5} {'F1_2':>5}"]
    for (f, k, se, kat, g, mu), s in sonuclar:
        satirlar.append(f"{f:<7} {k:>2} {se:>3} {kat:>4} {g:>4} {mu:>6}   {s.precision:5.3f} {s.recall:5.3f} {s.f1:5.3f}")
    (CIKTI / "tarama.txt").write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    print(f"\n{len(sonuclar)} ayar denendi. En iyi 10:")
    print("\n".join(satirlar[:11]))


if __name__ == "__main__":
    main()
