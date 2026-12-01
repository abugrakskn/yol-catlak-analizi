"""Kural tabanlı çatlak türü sınıflandırma: boyuna / enine / timsah sırtı.

Eğitim yok. Her kural iskelet analizinden gelen tek bir geometrik ölçüye dayanır ve
kurallar sırayla uygulanır:

1. Timsah sırtı: çatlak ağ şeklindedir. Ağda çok sayıda dallanma (kesişim) ve kopuk uç
   bulunur ve kenarlar her yöne bakar.
       (kesişim >= timsah_kesisim  VEYA  uç >= timsah_uc)  VE  tutarlılık <= timsah_tutarlilik
   Tutarlılık koşulu, uzun ve dallı ama tek doğrultuda uzanan enine/boyuna çatlakları
   timsah sırtından ayırır.
2. Enine: çatlak yola diktir. Araçtan çekilen fotoğrafta yatay görünür.
       baskın doğrultunun yataydan sapması <= enine_aci
3. Boyuna: geri kalanlar. Çatlak yol doğrultusundadır; perspektif yüzünden görüntüde dikey
   ya da çapraz görünür.

Kapalı hücre sayısı (Euler sayısı) kurala alınmadı. RDD kırpıntıları bulanık ve düşük
çözünürlüklü olduğu için bölütleme timsah sırtının hücrelerini kapatamıyor; doğrulama
kümesinde hücre sayısı üç sınıfta da medyan 0 çıktı (scripts/iskelet_analizi.py).

Eşikler RDD2022 doğrulama kümesinde tarandı (scripts/siniflandirma_tara.py).
"""

import numpy as np

from .hat import RDD_PARAMETRELER, catlak_maskesi
from .iskelet import iskelet_ozellikleri

ESIKLER = {
    "kenar": 6,  # bölge maskesinden atılan kenar şeridi (piksel)
    "timsah_kesisim": 5,  # en az bu kadar kesişim -> ağ adayı
    "timsah_uc": 40,  # ya da en az bu kadar uç noktası -> ağ adayı
    "timsah_tutarlilik": 0.5,  # ağ adayı ve tutarlılık bundan küçükse timsah sırtı
    "enine_aci": 20,  # yataydan sapma bundan küçükse (derece) enine
}

TURLER = ("boyuna", "enine", "timsah")


def kenari_temizle(mask: np.ndarray, k: int) -> np.ndarray:
    """Maskenin k piksellik kenar şeridini siler.

    Kırpıntının kenarında çoğu zaman çatlakla ilgisiz yapılar kesiliyor: araç kaputu,
    şerit çizgisi, bordür. Bunlar kenar boyunca uzanan yatay ya da dikey şeritler olarak
    maskeye giriyor ve baskın doğrultuyu bozuyor. Çatlak kutuya %10 payla kırpıldığı için
    kenar şeridini atmak çatlağın kendisinden çok az şey götürür.
    """
    if k <= 0:
        return mask
    mask = mask.copy()
    mask[:k] = mask[-k:] = False
    mask[:, :k] = mask[:, -k:] = False
    return mask


def yataydan_sapma(aci: float) -> float:
    """Doğrultunun (0-180°) yatay eksene olan açısal uzaklığı, 0-90°."""
    return min(aci, 180 - aci)


def tur_belirle(o: dict, e: dict = ESIKLER) -> tuple[str, str]:
    """İskelet ölçülerinden (iskelet_ozellikleri) tür ve kısa gerekçe döndürür.

    Maske boşsa tür 'belirsiz' olur.
    """
    if o["alan"] == 0:
        return "belirsiz", "çatlak pikseli bulunamadı"
    ag = o["kesisim"] >= e["timsah_kesisim"] or o["uc"] >= e["timsah_uc"]
    if ag and o["tutarlilik"] <= e["timsah_tutarlilik"]:
        return "timsah", f"{o['kesisim']} kesişim, {o['uc']} uç, tutarlılık {o['tutarlilik']:.2f}"
    sapma = yataydan_sapma(o["aci"])
    if sapma <= e["enine_aci"]:
        return "enine", f"doğrultu yataydan {sapma:.0f}° sapıyor"
    return "boyuna", f"doğrultu yataydan {sapma:.0f}° sapıyor"


def bolge_turu(img: np.ndarray, p: dict = RDD_PARAMETRELER, e: dict = ESIKLER) -> tuple[str, str, dict]:
    """Bir çatlak bölgesi görüntüsünü sınıflandırır: (tür, gerekçe, ölçüler)."""
    mask = kenari_temizle(catlak_maskesi(img, p), e["kenar"])
    o = iskelet_ozellikleri(mask)
    tur, gerekce = tur_belirle(o, e)
    return tur, gerekce, o
