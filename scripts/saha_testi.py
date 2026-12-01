"""H3 saha testi: hasar şiddeti skorunu İstanbul fotoğraflarının elle etiketleriyle karşılaştırır.

Hedef (öneri formu, H3): >= 40 fotoğrafta 3 düzeyli elle etiketle uyum >= %70 ve görüntü
başına süre < 1 sn.

Skorun sınırları fotoğraflardan önce belirlendi (src/yol_catlak/siddet.py) ve burada
değiştirilmez. Bu yüzden kümenin tamamı test kümesidir.

Ölçülenler:
- uyum: tahmin edilen düzeyin elle verilen düzeyle aynı olma oranı (+ %95 güven aralığı)
- komşu uyum: en fazla bir düzey fark (düşük <-> yüksek karışmadıkça doğru sayılır)
- düzey bazında recall ve karışıklık matrisi
- süre: dosyayı okuma + analiz (görüntü başına)
- etiket dosyasında tür sütunu doluysa tür doğruluğu da yazılır

İkincil analiz (asıl ölçüt değildir): skor bir de tür puanı olmadan hesaplanır. Tam görüntüde
tür kuralı timsah sırtını gereğinden sık veriyor (kurallar RDD kırpıntılarında ayarlandı).
Tür puanı aynı zamanda dallanma puanının ölçtüğü ağ yapısını ikinci kez sayıyor. Tür puanı
çıkınca toplam 0-6 olur; düzey sınırları fotoğraflardan önce, CFD doğrulamadaki dağılıma
bakılarak seçildi: 0-2 düşük, 3-4 orta, 5-6 yüksek.

Kullanım:
    .\\.venv\\Scripts\\python.exe scripts\\saha_testi.py
    .\\.venv\\Scripts\\python.exe scripts\\saha_testi.py --kok baska\\klasor   # fotograflar/ + etiketler.csv

Çıktılar (outputs/saha_testi/):
    sonuclar.txt   tüm ölçümler
    tahminler.csv  her fotoğraf: etiket, tahmin, puanlar, tür, süre
    karisiklik.png karışıklık matrisi
    hatalar.png    düzeyi tutmayan fotoğraflar (görüntü + maske, puanlar)
"""

import argparse
import csv
import math
import sys
import time
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import yol_catlak.veri as veri
from yol_catlak.analiz import analiz_et

DUZEY = ("düşük", "orta", "yüksek")
EN_AZ = 40
SURE_SINIRI_MS = 1000
TURSUZ_DUZEYLER = ((2, "düşük"), (4, "orta"), (6, "yüksek"))  # tür puanı olmadan, toplam 0-6


def tursuz_duzey(k: dict) -> str:
    """Tür puanı çıkarılmış toplamdan düzey (ikincil analiz)."""
    toplam = k["toplam"] - k["puan_tur"]
    return next(ad for ust, ad in TURSUZ_DUZEYLER if toplam <= ust)


def main() -> None:
    ap = argparse.ArgumentParser(description="H3 saha testi")
    ap.add_argument("--kok", type=Path, default=veri.ISTANBUL, help="fotograflar/ ve etiketler.csv içeren klasör")
    ap.add_argument("--cikti", type=Path, default=KOK / "outputs" / "saha_testi")
    arg = ap.parse_args()
    veri.ISTANBUL = arg.kok  # okuma yardımcıları bu klasörü kullansın

    fotograflar = {f.name: f for f in veri.istanbul_fotograflari()}
    etiketler = [e for e in veri.istanbul_etiketleri() if e["dosya"] in fotograflar]
    if not etiketler:
        raise SystemExit("Etiketli fotoğraf yok. Önce scripts/istanbul_hazirla.py ile etiketleri hazırlayın.")
    arg.cikti.mkdir(parents=True, exist_ok=True)

    kayitlar = []
    for e in etiketler:
        t0 = time.perf_counter()
        img = cv2.imread(str(fotograflar[e["dosya"]]))
        sonuc = analiz_et(img)
        sure = 1000 * (time.perf_counter() - t0)
        s = sonuc["siddet"]
        kayitlar.append({
            "dosya": e["dosya"], "etiket": e["duzey"], "tahmin": s["duzey"], "toplam": s["toplam"],
            **{f"puan_{k}": v for k, v in s["puanlar"].items()},
            "etiket_tur": e.get("tur", "").lower(), "tahmin_tur": sonuc["tur"],
            "boyut": f"{img.shape[1]}x{img.shape[0]}", "sure_ms": round(sure, 1),
            "_goruntu": sonuc["goruntu"], "_maske": sonuc["maske"],
        })

    n = len(kayitlar)
    dogru = sum(k["etiket"] == k["tahmin"] for k in kayitlar)
    uyum = dogru / n
    yari = 1.96 * math.sqrt(uyum * (1 - uyum) / n)
    komsu = np.mean([abs(DUZEY.index(k["etiket"]) - DUZEY.index(k["tahmin"])) <= 1 for k in kayitlar])
    say = Counter((k["etiket"], k["tahmin"]) for k in kayitlar)
    sureler = [k["sure_ms"] for k in kayitlar]

    satirlar = ["H3: hasar şiddeti saha testi (İstanbul)", f"fotoğraf: {n}" + ("" if n >= EN_AZ else f"  (UYARI: hedef en az {EN_AZ})"), "",
                f"uyum: {uyum:.3f} ({dogru}/{n}), %95 güven aralığı {max(0, uyum - yari):.3f}-{min(1, uyum + yari):.3f}   hedef >= 0,70",
                f"komşu uyum (en fazla bir düzey fark): {komsu:.3f}", "",
                f"{'düzey':<8} {'etiket':>6} {'recall':>7}"]
    for d in DUZEY:
        adet = sum(v for (g, _), v in say.items() if g == d)
        satirlar.append(f"{d:<8} {adet:>6} {say[(d, d)] / adet if adet else float('nan'):>7.3f}")
    satirlar += ["", "karışıklık matrisi (satır = elle etiket, sütun = tahmin)", f"{'':<8}" + "".join(f"{d:>8}" for d in DUZEY)]
    for g in DUZEY:
        satirlar.append(f"{g:<8}" + "".join(f"{say[(g, t)]:>8}" for t in DUZEY))
    satirlar += ["", f"süre: ortalama {np.mean(sureler):.1f} ms, en çok {max(sureler):.1f} ms, "
                 f"{SURE_SINIRI_MS} ms altında kalan {sum(s < SURE_SINIRI_MS for s in sureler)}/{n}   hedef < 1 sn"]
    tursuz = [tursuz_duzey(k) for k in kayitlar]
    say2 = Counter(zip((k["etiket"] for k in kayitlar), tursuz))
    satirlar += ["", "ikincil analiz: tür puanı olmadan (0-2 düşük, 3-4 orta, 5-6 yüksek)",
                 f"uyum: {np.mean([k['etiket'] == t for k, t in zip(kayitlar, tursuz)]):.3f}, "
                 f"tür puanı alan fotoğraf: {sum(k['puan_tur'] for k in kayitlar)}/{n}",
                 f"{'':<8}" + "".join(f"{d:>8}" for d in DUZEY)]
    for g in DUZEY:
        satirlar.append(f"{g:<8}" + "".join(f"{say2[(g, t)]:>8}" for t in DUZEY))
    for k, t in zip(kayitlar, tursuz):
        k["tahmin_tursuz"] = t
    turlu = [k for k in kayitlar if k["etiket_tur"] in ("boyuna", "enine", "timsah")]
    if turlu:
        tur_d = np.mean([k["etiket_tur"] == k["tahmin_tur"] for k in turlu])
        satirlar.append(f"tür doğruluğu (tür etiketi olan {len(turlu)} fotoğraf): {tur_d:.3f}")
    metin = "\n".join(satirlar)
    (arg.cikti / "sonuclar.txt").write_text(metin + "\n", encoding="utf-8")
    print(metin)

    alanlar = [a for a in kayitlar[0] if not a.startswith("_")]
    with open(arg.cikti / "tahminler.csv", "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.DictWriter(f, fieldnames=alanlar, extrasaction="ignore")
        yazici.writeheader()
        yazici.writerows(kayitlar)

    # Karışıklık matrisi
    m = np.array([[say[(g, t)] for t in DUZEY] for g in DUZEY])
    fig, ax = plt.subplots(figsize=(4.5, 4))
    ax.imshow(m, cmap="Blues")
    for i in range(3):
        for j in range(3):
            ax.text(j, i, m[i, j], ha="center", va="center", color="white" if m[i, j] > m.max() / 2 else "black")
    ax.set_xticks(range(3), DUZEY)
    ax.set_yticks(range(3), DUZEY)
    ax.set_xlabel("tahmin")
    ax.set_ylabel("elle etiket")
    ax.set_title(f"İstanbul saha testi, uyum {uyum:.3f}")
    fig.tight_layout()
    fig.savefig(arg.cikti / "karisiklik.png", dpi=100)
    plt.close(fig)

    # Düzeyi tutmayan fotoğraflar (en fazla 12)
    hatalar = [k for k in kayitlar if k["etiket"] != k["tahmin"]][:12]
    if hatalar:
        fig, ax = plt.subplots(len(hatalar), 2, figsize=(8, 2.8 * len(hatalar)), squeeze=False)
        for satir, k in zip(ax, hatalar):
            satir[0].imshow(k["_goruntu"][:, :, ::-1])
            satir[0].set_title(f"{k['dosya']}: etiket {k['etiket']}, tahmin {k['tahmin']}", fontsize=8)
            satir[1].imshow(k["_maske"], cmap="gray")
            satir[1].set_title(f"uz {k['puan_uzunluk']} yoğ {k['puan_yogunluk']} dal {k['puan_dallanma']} "
                               f"tür {k['puan_tur']} ({k['tahmin_tur']}) = {k['toplam']}/8", fontsize=8)
            for e in satir:
                e.axis("off")
        fig.tight_layout()
        fig.savefig(arg.cikti / "hatalar.png", dpi=80)
        plt.close(fig)
    print(f"çıktılar: {arg.cikti}")


if __name__ == "__main__":
    main()
