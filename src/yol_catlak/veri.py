"""Hazırlanmış veri kümelerini okuma yardımcıları."""

from pathlib import Path

import cv2
import numpy as np

KOK = Path(__file__).resolve().parents[2]
CFD = KOK / "data" / "cfd"


def cfd_adlari(kume: str) -> list[str]:
    """CFD'nin 'val' ya da 'test' kümesindeki görüntü adlarını döndürür (ör. '002')."""
    dosya = CFD / f"{kume}.txt"
    if not dosya.exists():
        raise FileNotFoundError(f"{dosya} yok. Önce scripts/cfd_hazirla.py çalıştırın.")
    return dosya.read_text(encoding="utf-8").split()


RDD = KOK / "data" / "rdd2022"


def rdd_bolgeleri(kume: str | None = None, siniflar=("boyuna", "enine", "timsah")) -> list[dict]:
    """RDD2022 kırpılmış bölgelerinin listesi (bolgeler.csv). kume: 'val', 'test' ya da None."""
    import csv

    dosya = RDD / "bolgeler.csv"
    if not dosya.exists():
        raise FileNotFoundError(f"{dosya} yok. Önce scripts/rdd2022_hazirla.py çalıştırın.")
    with open(dosya, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    return [s for s in satirlar if s["sinif"] in siniflar and (kume is None or s["kume"] == kume)]


def rdd_oku(bolge: dict) -> np.ndarray:
    """Bir RDD2022 bölgesinin kırpılmış BGR görüntüsünü okur."""
    return cv2.imread(str(RDD / "bolgeler" / bolge["sinif"] / f"{bolge['ad']}.jpg"))


ISTANBUL = KOK / "data" / "istanbul"
FOTO_UZANTILARI = {".jpg", ".jpeg", ".png"}
# Etiket dosyasında kabul edilen yazımlar -> tek biçim
DUZEY_YAZIMLARI = {"dusuk": "düşük", "düşük": "düşük", "orta": "orta", "yuksek": "yüksek", "yüksek": "yüksek"}


def istanbul_fotograflari() -> list[Path]:
    """data/istanbul/fotograflar/ içindeki görüntü dosyaları, ada göre sıralı."""
    klasor = ISTANBUL / "fotograflar"
    return sorted(p for p in klasor.glob("*") if p.suffix.lower() in FOTO_UZANTILARI)


def istanbul_etiketleri(ham: bool = False) -> list[dict]:
    """data/istanbul/etiketler.csv dosyasını okur.

    ham=True: tüm satırlar olduğu gibi döner (boş ya da hatalı düzey dahil).
    ham=False: yalnızca geçerli düzeyi olan satırlar döner, düzey tek biçime çevrilir
    ('dusuk' -> 'düşük').
    Excel'in noktalı virgüllü CSV'si de okunur.
    """
    import csv

    dosya = ISTANBUL / "etiketler.csv"
    if not dosya.exists():
        raise FileNotFoundError(f"{dosya} yok. Önce scripts/istanbul_hazirla.py çalıştırın.")
    metin = dosya.read_text(encoding="utf-8-sig")
    ayirici = ";" if metin.split("\n", 1)[0].count(";") > metin.split("\n", 1)[0].count(",") else ","
    satirlar = [{k: (v or "").strip() for k, v in s.items()}
                for s in csv.DictReader(metin.splitlines(), delimiter=ayirici)]
    if ham:
        return satirlar
    sonuc = []
    for s in satirlar:
        duzey = DUZEY_YAZIMLARI.get(s.get("duzey", "").lower())
        if duzey:
            sonuc.append({**s, "duzey": duzey})
    return sonuc


def cfd_oku(ad: str) -> tuple[np.ndarray, np.ndarray]:
    """Bir CFD örneğini (BGR görüntü, bool maske) olarak okur. Maskede True = çatlak."""
    img = cv2.imread(str(CFD / "images" / f"{ad}.jpg"))
    mask = cv2.imread(str(CFD / "masks" / f"{ad}.png"), cv2.IMREAD_GRAYSCALE) > 0
    return img, mask
