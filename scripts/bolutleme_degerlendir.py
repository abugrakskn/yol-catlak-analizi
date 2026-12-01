"""H1 nihai ölçümü: seçilmiş hattı (yol_catlak.hat) CFD test kümesinde değerlendirir.

Parametreler yalnızca doğrulama kümesinde seçildi (scripts/bolutleme_tara.py); test kümesi
burada ilk ve tek kez kullanılır. H1 ölçütü: F1 >= 0,60.

Çıktılar (outputs/bolutleme_degerlendirme/):
    test_sonuc.txt      doğrulama ve test için P, R, F1 (0 ve 2 px), süre, görüntü başına F1
    en_iyi_en_kotu.png  test kümesinde F1'i en yüksek ve en düşük 3 görüntü
"""

import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from yol_catlak.hat import PARAMETRELER, catlak_maskesi
from yol_catlak.metrikler import degerlendir, say
from yol_catlak.veri import cfd_adlari, cfd_oku

CIKTI = KOK / "outputs" / "bolutleme_degerlendirme"


def kume_degerlendir(kume: str):
    adlar = cfd_adlari(kume)
    tahminler, etiketler, sureler = [], [], []
    for ad in adlar:
        img, m = cfd_oku(ad)
        t0 = time.perf_counter()
        tahminler.append(catlak_maskesi(img))
        sureler.append(time.perf_counter() - t0)
        etiketler.append(m)
    toplam = degerlendir(zip(tahminler, etiketler))
    tekil = [say(t, m, 2).f1 for t, m in zip(tahminler, etiketler)]
    return adlar, tahminler, toplam, tekil, sureler


def karsilastirma_ciz(adlar, tahminler, tekil) -> None:
    sira = np.argsort(tekil)
    secilen = list(sira[::-1][:3]) + list(sira[:3])
    fig, ax = plt.subplots(len(secilen), 3, figsize=(12, 2.7 * len(secilen)))
    for satir, i in zip(ax, secilen):
        img, m = cfd_oku(adlar[i])
        t = tahminler[i]
        renk = np.zeros(m.shape + (3,))
        renk[t & m] = (0, 0.8, 0)
        renk[t & ~m] = (1, 0, 0)
        renk[~t & m] = (0.2, 0.4, 1)
        grup = "en iyi" if i in sira[::-1][:3] else "en kötü"
        for eksen, resim, baslik in zip(
            satir,
            (img[:, :, ::-1], m, renk),
            (f"{adlar[i]}.jpg ({grup})", "etiket", f"tahmin  F1_2={tekil[i]:.2f}"),
        ):
            eksen.imshow(resim, cmap="gray" if resim.ndim == 2 else None)
            eksen.set_title(baslik, fontsize=9)
            eksen.axis("off")
    fig.suptitle("yeşil: doğru, kırmızı: yanlış tahmin, mavi: kaçırılan (toleranssız renklendirme)")
    fig.tight_layout()
    fig.savefig(CIKTI / "en_iyi_en_kotu.png", dpi=90)
    plt.close(fig)


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    satirlar = [f"parametreler: {PARAMETRELER}", ""]
    for kume in ("val", "test"):
        adlar, tahminler, toplam, tekil, sureler = kume_degerlendir(kume)
        satirlar.append(f"[{kume}] {len(adlar)} görüntü")
        for tol, s in toplam.items():
            satirlar.append(f"  tolerans {tol} px: P={s.precision:.3f} R={s.recall:.3f} F1={s.f1:.3f}")
        satirlar.append(
            f"  görüntü başına F1_2: medyan {np.median(tekil):.2f}, min {min(tekil):.2f}, maks {max(tekil):.2f}"
        )
        satirlar.append(f"  süre: ortalama {np.mean(sureler) * 1000:.1f} ms/görüntü (480x320)")
        satirlar.append("")
    tablo = "\n".join(satirlar)
    (CIKTI / "test_sonuc.txt").write_text(tablo, encoding="utf-8")
    print(tablo)
    karsilastirma_ciz(adlar, tahminler, tekil)  # son döngü: test kümesi
    print(f"görsel: {CIKTI / 'en_iyi_en_kotu.png'}")


if __name__ == "__main__":
    main()
