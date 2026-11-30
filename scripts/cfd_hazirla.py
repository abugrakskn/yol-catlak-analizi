"""CrackForest (CFD) veri kümesini projede kullanılacak biçime getirir.

Girdi : data/raw/CrackForest-dataset-master/  (README'deki adımlarla indirilir)
Çıktı : data/cfd/images/NNN.jpg   özgün görüntüler (480x320, renkli)
        data/cfd/masks/NNN.png    ikili çatlak maskesi (0 = zemin, 255 = çatlak)
        data/cfd/val.txt          parametre ayarı için doğrulama kümesi
        data/cfd/test.txt         yalnızca nihai ölçüm için test kümesi
        outputs/cfd_hazirlama/ornekler.png   birkaç örnek görüntü + maske

Etiket biçimi: her .mat dosyasında groundTruth.Segmentation alanı var;
1 = zemin, 2 = çatlak. Etiketi olmayan görüntüler (201-208, 301-329) atlanır.

Kullanım:
    .\\.venv\\Scripts\\python.exe scripts\\cfd_hazirla.py
"""

import random
import shutil
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")  # pencere açmadan dosyaya çiz
import matplotlib.pyplot as plt
import numpy as np
import scipy.io as sio

KOK = Path(__file__).resolve().parents[1]
HAM = KOK / "data" / "raw" / "CrackForest-dataset-master"
HEDEF = KOK / "data" / "cfd"
CIKTI = KOK / "outputs" / "cfd_hazirlama"

DOGRULAMA_ORANI = 1 / 3  # ~40 görüntü ayar için, ~78 görüntü test için
TOHUM = 42  # ayrım her çalıştırmada aynı olsun diye sabit


def mat_to_mask(mat_yolu: Path) -> np.ndarray:
    """CFD .mat etiketini 0/255 değerli uint8 maskeye çevirir."""
    gt = sio.loadmat(mat_yolu)["groundTruth"]
    seg = gt["Segmentation"][0, 0]
    return np.where(seg == 2, 255, 0).astype(np.uint8)


def ornekleri_ciz(adlar: list[str], dosya: Path) -> None:
    """Her örnek için görüntü, maske ve maskenin görüntü üstüne bindirilmiş halini çizer."""
    fig, eksenler = plt.subplots(len(adlar), 3, figsize=(12, 2.7 * len(adlar)))
    for satir, ad in zip(eksenler, adlar):
        img = cv2.imread(str(HEDEF / "images" / f"{ad}.jpg"))[:, :, ::-1]  # BGR -> RGB
        mask = cv2.imread(str(HEDEF / "masks" / f"{ad}.png"), cv2.IMREAD_GRAYSCALE)
        bindirme = img.copy()
        bindirme[mask > 0] = (255, 0, 0)
        for eksen, resim, baslik in zip(
            satir, (img, mask, bindirme), (f"{ad}.jpg", "etiket maskesi", "bindirme")
        ):
            eksen.imshow(resim, cmap="gray" if resim.ndim == 2 else None)
            eksen.set_title(baslik)
            eksen.axis("off")
    fig.tight_layout()
    fig.savefig(dosya, dpi=100)
    plt.close(fig)


def main() -> None:
    if not HAM.exists():
        raise SystemExit(f"Ham veri bulunamadı: {HAM}\nREADME'deki indirme adımlarına bakın.")

    (HEDEF / "images").mkdir(parents=True, exist_ok=True)
    (HEDEF / "masks").mkdir(parents=True, exist_ok=True)
    CIKTI.mkdir(parents=True, exist_ok=True)

    adlar = sorted(p.stem for p in (HAM / "groundTruth").glob("*.mat"))
    catlak_oranlari = []
    for ad in adlar:
        mask = mat_to_mask(HAM / "groundTruth" / f"{ad}.mat")
        cv2.imwrite(str(HEDEF / "masks" / f"{ad}.png"), mask)
        shutil.copy(HAM / "image" / f"{ad}.jpg", HEDEF / "images" / f"{ad}.jpg")
        catlak_oranlari.append((mask > 0).mean())

    karisik = adlar.copy()
    random.Random(TOHUM).shuffle(karisik)
    n_val = round(len(karisik) * DOGRULAMA_ORANI)
    val, test = sorted(karisik[:n_val]), sorted(karisik[n_val:])
    (HEDEF / "val.txt").write_text("\n".join(val) + "\n", encoding="utf-8")
    (HEDEF / "test.txt").write_text("\n".join(test) + "\n", encoding="utf-8")

    ornekleri_ciz(val[:4], CIKTI / "ornekler.png")

    oran = np.array(catlak_oranlari) * 100
    print(f"{len(adlar)} görüntü hazırlandı -> {HEDEF}")
    print(f"doğrulama: {len(val)}, test: {len(test)}")
    print(f"çatlak piksel oranı: ort %{oran.mean():.2f}, min %{oran.min():.2f}, maks %{oran.max():.2f}")
    print(f"örnek görsel: {CIKTI / 'ornekler.png'}")


if __name__ == "__main__":
    main()
