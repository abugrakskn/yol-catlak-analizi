"""RDD2022'nin yalnızca bir ülkesinin eğitim verisini indirir (varsayılan: Czech).

RDD2022 figshare'de tek bir 12,6 GB'lık zip olarak duruyor (ülke bazlı eski S3 bağlantıları
artık 403 veriyor). Zip biçiminde dosya listesi arşivin sonundadır ve her dosyanın yeri
bu listede yazılıdır. Sunucu HTTP Range isteklerini desteklediği için arşivin tamamını
indirmeden yalnızca istenen dosyaların baytları okunabilir.

Kaynak : https://figshare.com/articles/dataset/21431547  (CC BY 4.0)
Çıktı  : data/raw/rdd2022/<Ulke>.zip  (ülke arşivi)
         data/raw/rdd2022/<Ulke>/train/images/*.jpg ve annotations/xmls/*.xml

Kullanım:
    .\\.venv\\Scripts\\python.exe scripts\\rdd2022_indir.py            # Czech'i indir
    .\\.venv\\Scripts\\python.exe scripts\\rdd2022_indir.py --listele  # yalnızca boyutu göster
"""

import argparse
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://ndownloader.figshare.com/files/38030910"
KOK = Path(__file__).resolve().parents[1]
HEDEF = KOK / "data" / "raw" / "rdd2022"


class UzakDosya(io.RawIOBase):
    """HTTP Range istekleriyle okunan, zipfile'ın kullanabileceği salt okunur dosya."""

    def __init__(self, url: str):
        self.kaynak = url
        self._adres_yenile()
        self.konum = 0

    def _adres_yenile(self):
        """figshare kısa süreli imzalı bir adrese yönlendiriyor; süresi dolunca yenisi alınır."""
        istek = urllib.request.Request(self.kaynak, headers={"Range": "bytes=0-0"})
        with urllib.request.urlopen(istek) as yanit:
            self.url = yanit.geturl()  # yönlendirme sonrası asıl adres
            self.boyut = int(yanit.headers["Content-Range"].split("/")[1])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.konum

    def seek(self, ofset, nereden=io.SEEK_SET):
        taban = {io.SEEK_SET: 0, io.SEEK_CUR: self.konum, io.SEEK_END: self.boyut}[nereden]
        self.konum = taban + ofset
        return self.konum

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.boyut - self.konum
        if n == 0 or self.konum >= self.boyut:
            return b""
        son = min(self.konum + n, self.boyut) - 1
        for deneme in range(3):
            istek = urllib.request.Request(self.url, headers={"Range": f"bytes={self.konum}-{son}"})
            try:
                with urllib.request.urlopen(istek) as yanit:
                    veri = yanit.read()
                break
            except urllib.error.HTTPError as hata:
                if hata.code != 403 or deneme == 2:
                    raise
                self._adres_yenile()  # imzalı adresin süresi dolmuş
        self.konum += len(veri)
        return veri

    def readinto(self, b):
        veri = self.read(len(b))
        b[: len(veri)] = veri
        return len(veri)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ulke", default="Czech")
    ap.add_argument("--listele", action="store_true", help="indirmeden dosya sayısı ve boyutu yaz")
    arg = ap.parse_args()

    uzak = io.BufferedReader(UzakDosya(URL), buffer_size=1 << 20)
    arsiv = zipfile.ZipFile(uzak)
    # Büyük arşivin içinde her ülke ayrı bir zip: RDD2022/<Ulke>.zip
    ic = arsiv.getinfo(f"RDD2022/{arg.ulke}.zip")
    print(f"{ic.filename}: {ic.compress_size / 2**20:.1f} MB indirilecek")
    if arg.listele:
        return

    HEDEF.mkdir(parents=True, exist_ok=True)
    ulke_zip = HEDEF / f"{arg.ulke}.zip"
    if not (ulke_zip.exists() and ulke_zip.stat().st_size == ic.file_size):
        with arsiv.open(ic) as kaynak, open(ulke_zip, "wb") as hedef:
            while parca := kaynak.read(8 << 20):
                hedef.write(parca)
                print(f"  {hedef.tell() / 2**20:.0f} MB", end="\r")
        print()

    # Yalnızca etiketli eğitim verisi çıkarılır (test klasöründe etiket yok).
    with zipfile.ZipFile(ulke_zip) as uz:
        secilen = [z for z in uz.infolist() if "/train/" in z.filename and not z.is_dir()]
        uz.extractall(HEDEF, members=secilen)
    print(f"{len(secilen)} dosya çıkarıldı -> {HEDEF}")

if __name__ == "__main__":
    main()
