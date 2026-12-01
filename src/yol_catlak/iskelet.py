"""İskelet analizi: çatlak maskesinden geometrik ölçüler çıkarır.

Tür sınıflandırması (boyuna / enine / timsah sırtı) ve hasar şiddeti bu ölçülere dayanır.

Ders karşılıkları:
- delik doldurma, inceltme (iskelet), bağlı bileşenler : ders11
- komşu sayma (3x3 çekirdekle konvolüsyon)              : ders7
- Sobel gradyanı ve gradyan yönü                        : ders9

Açı kuralı: 0° = yatay, 90° = dikey. Açı saat yönünün tersine artar (görüntüde y aşağı
doğru büyüdüğü için gradyanın y bileşeninin işareti çevrilir).
"""

import cv2
import numpy as np
from skimage.measure import euler_number
from skimage.morphology import remove_small_holes, skeletonize

# 3x3 komşuluk çekirdeği: merkez hariç 8 komşunun toplamı
KOMSU_CEKIRDEK = np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], dtype=np.float32)


def iskelet(mask: np.ndarray, delik_min: int = 20) -> np.ndarray:
    """Maskeyi 1 piksel kalınlığında iskelete indirir.

    İnceltmeden önce delik_min pikselden küçük delikler doldurulur. Bölütleme bazen çatlağın
    ortasında 1-2 piksellik boşluk bırakıyor; doldurulmazsa iskelet bunun etrafında halka
    çizer ve sahte bir "kapalı hücre" oluşur. Gerçek timsah sırtı hücreleri bundan çok büyük.
    """
    mask = mask > 0
    if delik_min > 0:
        mask = remove_small_holes(mask, max_size=delik_min)
    return skeletonize(mask)


def komsu_sayisi(isk: np.ndarray) -> np.ndarray:
    """Her iskelet pikselinin 8 komşusundan kaçının iskelete ait olduğunu verir."""
    sayim = cv2.filter2D(isk.astype(np.float32), -1, KOMSU_CEKIRDEK, borderType=cv2.BORDER_CONSTANT)
    return np.where(isk, sayim, 0).astype(np.uint8)


def uc_ve_kesisim(isk: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Uç noktaları (1 komşu) ve kesişim noktalarını (>= 3 komşu) bool maske olarak döndürür.

    Bir kesişimde birbirine değen birkaç piksel 3+ komşulu olabilir; bunlar kesisim_sayisi()
    içinde tek kesişim sayılır.
    """
    k = komsu_sayisi(isk)
    return isk & (k == 1), isk & (k >= 3)


def kesisim_sayisi(kesisim: np.ndarray) -> int:
    """Birbirine değen kesişim piksellerini tek kesişim sayar (8-komşuluk bileşenleri)."""
    n, _ = cv2.connectedComponents(kesisim.astype(np.uint8), connectivity=8)
    return n - 1


def iskelet_uzunlugu(isk: np.ndarray) -> float:
    """İskeletin piksel cinsinden uzunluğu.

    Piksel saymak çapraz çizgiyi √2 kat kısa ölçer. Bunun yerine komşu piksel çiftleri
    toplanır: yatay/dikey adım 1, çapraz adım √2. Çapraz bir çift, aradaki köşe
    piksellerinden biri zaten iskeletteyse sayılmaz (yol yatay+dikey adımla ölçülmüş olur).
    """
    a = isk.astype(bool)
    yatay = a[:, :-1] & a[:, 1:]
    dikey = a[:-1, :] & a[1:, :]
    # sağ-aşağı (\) ve sol-aşağı (/) çaprazlar, köşe pikselleri boşsa
    capraz1 = a[:-1, :-1] & a[1:, 1:] & ~a[:-1, 1:] & ~a[1:, :-1]
    capraz2 = a[:-1, 1:] & a[1:, :-1] & ~a[:-1, :-1] & ~a[1:, 1:]
    return float(yatay.sum() + dikey.sum() + np.sqrt(2) * (capraz1.sum() + capraz2.sum()))


def yon_analizi(mask: np.ndarray, kutu_bins: int = 12) -> dict:
    """Çatlağın baskın yönünü ve yönlerin ne kadar tek tip olduğunu ölçer (ders9).

    Maske hafifçe bulanıklaştırılır ve Sobel ile gradyan alınır. Gradyan çatlağın kenarına
    diktir, yani çatlak doğrultusu = gradyan açısı + 90°.

    Açılar 180° periyotludur (10° ile 190° aynı doğrultu). Bu yüzden ortalama alınırken açılar
    iki katına çıkarılır, birim vektörlerin gradyan büyüklüğüyle ağırlıklı ortalaması alınır
    ve sonuç ikiye bölünür. Ortalama vektörün boyu "tutarlılık"tır:
    - 1'e yakın: tüm kenarlar aynı doğrultuda (tek bir düz çatlak)
    - 0'a yakın: her yönde kenar var (ağ şeklinde çatlak ya da leke)

    Döndürülen sözlük:
        aci        baskın doğrultu, derece [0, 180)
        tutarlilik 0-1
        histogram  kutu_bins kutulu, ağırlıklı ve toplamı 1 olan doğrultu histogramı
    """
    yumusak = cv2.GaussianBlur(mask.astype(np.float32), (5, 5), 0)
    gx = cv2.Sobel(yumusak, cv2.CV_32F, 1, 0, ksize=3)
    gy = -cv2.Sobel(yumusak, cv2.CV_32F, 0, 1, ksize=3)  # y yukarı pozitif olsun
    buyukluk = np.hypot(gx, gy)
    toplam = buyukluk.sum()
    if toplam == 0:
        return {"aci": float("nan"), "tutarlilik": 0.0, "histogram": np.zeros(kutu_bins)}

    dogrultu = (np.arctan2(gy, gx) + np.pi / 2) % np.pi  # çatlak doğrultusu, [0, π)
    c = (buyukluk * np.cos(2 * dogrultu)).sum() / toplam
    s = (buyukluk * np.sin(2 * dogrultu)).sum() / toplam
    aci = np.degrees(np.arctan2(s, c) / 2) % 180
    hist, _ = np.histogram(dogrultu, bins=kutu_bins, range=(0, np.pi), weights=buyukluk)
    return {"aci": float(aci), "tutarlilik": float(np.hypot(c, s)), "histogram": hist / toplam}


def iskelet_ozellikleri(mask: np.ndarray, delik_min: int = 20) -> dict:
    """Bir çatlak maskesinin tüm geometrik ölçüleri.

        alan          maskedeki çatlak pikseli sayısı
        yogunluk      alan / görüntü alanı
        uzunluk       iskelet uzunluğu (piksel)
        ort_genislik  alan / uzunluk, çatlağın ortalama kalınlığı (piksel)
        bilesen       bağlı bileşen sayısı (8-komşuluk)
        uc            uç noktası sayısı
        kesisim       kesişim (dallanma) noktası sayısı
        euler         Euler sayısı = bileşen sayısı - delik sayısı
        hucre         kapalı hücre (delik) sayısı = bileşen - euler
        aci           baskın doğrultu (derece, 0 = yatay, 90 = dikey)
        tutarlilik    yön tutarlılığı (0-1)
    """
    mask = mask > 0
    isk = iskelet(mask, delik_min)
    uc, kesisim = uc_ve_kesisim(isk)
    n_bilesen = cv2.connectedComponents(isk.astype(np.uint8), connectivity=8)[0] - 1
    # connectivity=2: ön plan 8-komşulu, arka plan 4-komşulu (iskeletteki halkalar delik sayılır)
    euler = int(euler_number(isk, connectivity=2)) if isk.any() else 0
    alan = int(mask.sum())
    uzunluk = iskelet_uzunlugu(isk)
    yon = yon_analizi(mask)
    return {
        "alan": alan,
        "yogunluk": alan / mask.size,
        "uzunluk": uzunluk,
        "ort_genislik": alan / uzunluk if uzunluk > 0 else 0.0,
        "bilesen": n_bilesen,
        "uc": int(uc.sum()),
        "kesisim": kesisim_sayisi(kesisim),
        "euler": euler,
        "hucre": n_bilesen - euler,
        "aci": yon["aci"],
        "tutarlilik": yon["tutarlilik"],
    }
