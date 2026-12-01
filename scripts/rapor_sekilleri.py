"""Rapor ve sunum için işlem hattının adımlarını tek bir CFD örneğinde gösteren şekli üretir.

Raporun diğer şekilleri ilgili deney betiklerince üretilir (liste: docs/rapor.md, "Şekiller").

Çıktı: outputs/rapor/hat_adimlari.png
    görüntü -> gri + Gauss -> black-hat -> eşik -> temizleme -> iskelet (uç / kesişim)
    başlıkta tür ve hasar şiddeti
"""

import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from yol_catlak.analiz import analiz_et
from yol_catlak.bolutleme import black_hat, istatistik_esik
from yol_catlak.hat import PARAMETRELER as P
from yol_catlak.iskelet import iskelet, uc_ve_kesisim
from yol_catlak.on_isleme import on_isle
from yol_catlak.temizleme import temizle
from yol_catlak.veri import cfd_oku

CIKTI = KOK / "outputs" / "rapor"
ORNEKLER = ("035", "017")  # CFD doğrulama: ağ şeklinde çatlak, tek çatlak


def main() -> None:
    CIKTI.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(len(ORNEKLER), 6, figsize=(18, 2.9 * len(ORNEKLER)))
    for satir, ad in zip(ax, ORNEKLER):
        img, _ = cfd_oku(ad)
        gri = on_isle(img, esitle=False, filtre=P["filtre"], k=P["filtre_k"])
        bh = black_hat(gri, P["se"])
        ham = istatistik_esik(bh, P["kat"])
        temiz = temizle(ham, P["kapama_k"], 0, P["min_alan"], P["min_uzunluk"], P["grup_k"])
        isk = iskelet(temiz)
        uc, kes = uc_ve_kesisim(isk)
        isk_rgb = np.zeros((*isk.shape, 3), np.uint8)
        isk_rgb[isk] = 255
        se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        isk_rgb[cv2.dilate(uc.astype(np.uint8), se) > 0] = (0, 200, 0)
        isk_rgb[cv2.dilate(kes.astype(np.uint8), se) > 0] = (230, 0, 0)

        sonuc = analiz_et(img)  # aynı hat; tür ve şiddet için
        s = sonuc["siddet"]
        resimler = [(img[:, :, ::-1], "1. görüntü", None), (gri, "2. gri ton + Gauss 7x7 (ders4, 8)", "gray"),
                    (bh, "3. black-hat, elips 15 (ders11)", "gray"), (ham, "4. eşik: ort + 2,5·std (ders10)", "gray"),
                    (temiz, "5. kapama + bileşen filtresi (ders11)", "gray"),
                    (isk_rgb, f"6. iskelet: tür {sonuc['tur']}, şiddet {s['duzey']} ({s['toplam']}/8)", None)]
        for e, (resim, baslik, cmap) in zip(satir, resimler):
            e.imshow(resim, cmap=cmap)
            e.set_title(baslik, fontsize=9)
            e.axis("off")
        satir[0].set_title(f"1. görüntü (CFD {ad})", fontsize=9)
    fig.tight_layout()
    fig.savefig(CIKTI / "hat_adimlari.png", dpi=100)
    plt.close(fig)
    print(f"şekil: {CIKTI / 'hat_adimlari.png'}")


if __name__ == "__main__":
    main()
