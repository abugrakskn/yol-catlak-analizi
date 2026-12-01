"""Bölütleme hattının tamamı: görüntü -> çatlak maskesi.

Parametreler CFD doğrulama kümesinde birlikte tarandı (scripts/bolutleme_tara.py,
288 ayar). En iyi 10 ayarın F1'i 0,76-0,78 arasında. Sonuç parametrelere çok duyarlı
değil, bu yüzden aşağıdaki seçim kararlı bir seçim.
"""

import numpy as np

from .bolutleme import black_hat, istatistik_esik
from .on_isleme import on_isle
from .temizleme import temizle

PARAMETRELER = {
    "filtre": "gauss",  # ön işleme filtresi (ders8)
    "filtre_k": 7,  # Gauss maske boyutu
    "se": 15,  # black-hat elips SE çapı (ders11)
    "kat": 2.5,  # eşik = ortalama + kat * std (ders10)
    "kapama_k": 3,  # temizleme: kapama SE çapı (ders11)
    "min_alan": 30,  # temizleme: en küçük bileşen alanı (piksel)
    "min_uzunluk": 30,  # temizleme: bileşenin en kısa uzun kenarı (piksel)
    "grup_k": 7,  # temizleme: parçaları gruplamak için genleşme çapı
}


# RDD2022 kırpıntıları için ölçek ayarı. Bu fotoğraflar araçtan, uzaktan çekildiği için
# çatlaklar CFD'dekinden çok daha ince (1-3 px) ve görüntüler bulanık. CFD ayarlarıyla
# 150 doğrulama bölgesinin 41'inde maske boş çıkıyordu. Değişiklikler:
# - Gauss 3x3: 7x7 filtre ince çatlakları siliyordu
# - black-hat SE 9: daha ince yapıları vurgular, geniş gölge ve lekeleri daha az alır
# - eşik ort + 2,0*std: küçük kırpıntıda tek bir koyu kenar std'yi büyütüp silik
#   çatlakları eşiğin altında bırakıyordu
# - bileşen filtresi daha küçük (15 px): kırpıntılar CFD görüntülerinden küçük
# Seçim RDD doğrulama kümesinde tür doğruluğuna göre yapıldı (scripts/siniflandirma_tara.py).
RDD_PARAMETRELER = {
    **PARAMETRELER,
    "filtre_k": 3,
    "se": 9,
    "kat": 2.0,
    "min_alan": 15,
    "min_uzunluk": 15,
    "grup_k": 5,
}


def catlak_maskesi(img: np.ndarray, p: dict = PARAMETRELER) -> np.ndarray:
    """BGR (ya da gri) görüntüden bool çatlak maskesi üretir (True = çatlak)."""
    gri = on_isle(img, esitle=False, filtre=p["filtre"], k=p["filtre_k"])
    ham = istatistik_esik(black_hat(gri, p["se"]), p["kat"])
    return temizle(ham, p["kapama_k"], 0, p["min_alan"], p["min_uzunluk"], p["grup_k"])
