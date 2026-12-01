"""Morfolojik temizleme: bölütleme maskesindeki gürültüyü atar, kopuk çatlakları birleştirir.

Ders karşılıkları (ders11):
- kapama (genleşme -> aşındırma): çatlak boyunca küçük boşlukları doldurur
- açma (aşındırma -> genleşme)  : yapısal elemandan küçük noktaları siler
- bağlı bileşenler              : maskedeki her parçayı ayrı ayrı etiketleyip ölçer
"""

import cv2
import numpy as np


def kapama(mask: np.ndarray, k: int = 3) -> np.ndarray:
    """Elips SE ile kapama. k = 0 ise işlem yapılmaz."""
    if k <= 0:
        return mask
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, se) > 0


def acma(mask: np.ndarray, k: int = 3) -> np.ndarray:
    """Elips SE ile açma. k = 0 ise işlem yapılmaz.

    Dikkat: SE'den ince olan çatlak parçaları da silinir. Bu yüzden ince çatlaklarda
    zararlı olabilir; bileşen filtresi çoğu durumda daha güvenli bir seçenektir.
    """
    if k <= 0:
        return mask
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, se) > 0


def bilesen_filtrele(
    mask: np.ndarray, min_alan: int = 30, min_uzunluk: int = 30, grup_k: int = 11
) -> np.ndarray:
    """Küçük ya da uzun olmayan bağlı bileşenleri atar (8-komşuluk).

    Çatlak parçaları uzun ve incedir; asfalt dokusundan gelen gürültü ise küçük ve
    toplu (yuvarlağa yakın) lekelerdir. Bir bileşen şu iki koşulu da sağlarsa kalır:
    - alanı en az min_alan piksel
    - sınırlayıcı kutusunun uzun kenarı en az min_uzunluk piksel

    Gruplama: Bölütleme çatlağı çoğu zaman aralıklı, kopuk parçalar halinde verir. Her parça
    tek başına küçük olduğu için filtre onları gürültü sanıp silebilir. Bunu önlemek için
    bileşenler grup_k çaplı elipsle genleştirilmiş maskede bulunur: birbirine yakın parçalar
    tek bileşen sayılır ve karar onlar için birlikte verilir. Çıktıya yalnızca asıl maskenin
    pikselleri yazılır, genleşme maskeyi kalınlaştırmaz. grup_k = 0 ise gruplama yapılmaz.
    """
    mask = mask > 0
    grup = mask.astype(np.uint8)
    if grup_k > 0:
        grup = cv2.dilate(grup, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grup_k, grup_k)))
    n, etiket, ist, _ = cv2.connectedComponentsWithStats(grup, connectivity=8)
    alan = np.bincount(etiket[mask], minlength=n)  # alan asıl maskenin pikselleriyle sayılır
    uzunluk = np.maximum(ist[:, cv2.CC_STAT_WIDTH], ist[:, cv2.CC_STAT_HEIGHT])
    kalan = (alan >= min_alan) & (uzunluk >= min_uzunluk)
    kalan[0] = False  # 0 numaralı etiket arka plandır
    return mask & kalan[etiket]


def temizle(
    mask: np.ndarray,
    kapama_k: int = 3,
    acma_k: int = 0,
    min_alan: int = 30,
    min_uzunluk: int = 30,
    grup_k: int = 11,
) -> np.ndarray:
    """Temizleme hattı: kapama -> açma -> bileşen filtresi.

    Varsayılanlar CFD doğrulama kümesinde seçildi (scripts/temizleme_karsilastir.py).
    Açma varsayılanda kapalı: ince çatlak parçalarını da sildiği için F1'i düşürdü.
    """
    mask = kapama(mask, kapama_k)
    mask = acma(mask, acma_k)
    return bilesen_filtrele(mask, min_alan, min_uzunluk, grup_k)
