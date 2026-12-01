"""İstanbul test kümesinin etiket şablonunu oluşturur ve etiketleri denetler.

Rehber: docs/istanbul_test_kumesi.md

Girdi : data/istanbul/fotograflar/*.jpg|jpeg|png
Çıktı : data/istanbul/etiketler.csv  (dosya, duzey, tur, not)

Davranış:
- etiketler.csv yoksa her fotoğraf için boş bir satırla oluşturulur.
- Varsa yeni eklenen fotoğraflar için satır eklenir; var olan etiketlere dokunulmaz.
- Ardından denetim yapılır: eksik/geçersiz düzey, dosyası olmayan satır, düzey dağılımı.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from yol_catlak.veri import ISTANBUL, istanbul_etiketleri, istanbul_fotograflari, DUZEY_YAZIMLARI

ALANLAR = ["dosya", "duzey", "tur", "not"]
EN_AZ = 40  # H3 ölçütü


def main() -> None:
    klasor = ISTANBUL / "fotograflar"
    if not klasor.exists():
        klasor.mkdir(parents=True)
        raise SystemExit(f"{klasor} oluşturuldu. Fotoğrafları buraya koyup betiği tekrar çalıştırın.")
    fotograflar = istanbul_fotograflari()
    if not fotograflar:
        raise SystemExit(f"{klasor} boş. Fotoğrafları buraya koyup betiği tekrar çalıştırın.")

    dosya = ISTANBUL / "etiketler.csv"
    satirlar = istanbul_etiketleri(ham=True) if dosya.exists() else []
    mevcut = {s["dosya"] for s in satirlar}
    yeni = [f.name for f in fotograflar if f.name not in mevcut]
    if yeni:
        satirlar += [{"dosya": ad, "duzey": "", "tur": "", "not": ""} for ad in yeni]
        # utf-8-sig: Excel Türkçe karakterleri doğru göstersin diye BOM eklenir
        with open(dosya, "w", newline="", encoding="utf-8-sig") as f:
            yazici = csv.DictWriter(f, fieldnames=ALANLAR, extrasaction="ignore")
            yazici.writeheader()
            yazici.writerows(satirlar)
        print(f"{len(yeni)} yeni fotoğraf etiket dosyasına eklendi: {dosya}")

    # Denetim
    adlar = {f.name for f in fotograflar}
    eksik = [s["dosya"] for s in satirlar if not s["duzey"].strip()]
    gecersiz = [s["dosya"] for s in satirlar
                if s["duzey"].strip() and s["duzey"].strip().lower() not in DUZEY_YAZIMLARI]
    sahipsiz = [s["dosya"] for s in satirlar if s["dosya"] not in adlar]
    etiketli = [e for e in istanbul_etiketleri() if e["dosya"] in adlar]
    dagilim = Counter(e["duzey"] for e in etiketli)

    print(f"\nfotoğraf: {len(fotograflar)}, etiketli: {len(etiketli)}")
    print("düzey dağılımı: " + ", ".join(f"{d} {dagilim[d]}" for d in ("düşük", "orta", "yüksek")))
    for baslik, liste in (("etiketi boş", eksik), ("geçersiz düzey", gecersiz), ("fotoğrafı olmayan satır", sahipsiz)):
        if liste:
            print(f"{baslik} ({len(liste)}): {', '.join(liste[:10])}{' ...' if len(liste) > 10 else ''}")

    sorun = eksik or gecersiz or sahipsiz
    if len(etiketli) < EN_AZ:
        print(f"\nHenüz hazır değil: en az {EN_AZ} etiketli fotoğraf gerekiyor.")
    elif sorun:
        print("\nHenüz hazır değil: yukarıdaki sorunları düzeltin.")
    else:
        if min(dagilim.values(), default=0) < 8 or len(dagilim) < 3:
            print("\nUyarı: düzeylerden biri çok az örnekli; ölçüm o düzey için güvenilmez olur.")
        print("\nHazır: küme saha testine (eval/saha-testi) hazır.")


if __name__ == "__main__":
    main()
