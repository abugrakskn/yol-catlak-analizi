# İstanbul test kümesi: çekim ve etiketleme rehberi

H3 hedefi: en az 40 fotoğrafta, hasar şiddeti skorunun 3 düzeyli elle etiketle uyumu ≥ %70
olmalı ve görüntü başına süre < 1 sn kalmalı.

Fotoğraflar ve etiket dosyası repoya **girmez** (`data/` klasörü `.gitignore`'da).

## 1. Çekim kuralları

İşlem hattı, asfaltın yukarıdan ve yakından çekildiği fotoğraflar için tasarlandı (CrackForest
gibi). Kurallara uymayan fotoğraflarda sonuç anlamsız olur.

1. **Telefonu yere paralel tut** ve doğrudan aşağıya çek. Eğik açı perspektif yaratır ve
   çatlakların uzunluğunu bozar.
2. **Yükseklik yaklaşık 1–1,5 m** olsun (göğüs hizası). Bütün fotoğraflarda aynı yüksekliği
   korumaya çalış; şiddet ölçüleri görüntüdeki çatlak oranına bakıyor.
3. **Kadrajda yalnızca asfalt olsun.** Şerit çizgisi, rögar kapağı, bordür, araç, ayak ve
   gölgen kadraja girmesin. Bunlar çatlak sanılır.
4. **Işık:** bulutlu hava ya da gölgesiz gün ışığı en iyisi. Yarısı güneşli yarısı gölgeli
   kareden kaçın. Islak zeminde çekme; su koyu leke olarak çatlak sanılır.
5. **Netlik:** odak asfaltta olsun, bulanık kareyi sil ve yeniden çek.
6. **Çeşitlilik:** üç düzeyden de örnek topla. Hedef her düzeyden 13–15 fotoğraf. Yalnızca
   çatlaklı yerleri değil, birkaç hafif hasarlı yeri de çek.
7. **Güvenlik:** yalnızca kaldırım kenarı, otopark, site içi yol gibi trafiğe kapalı ya da
   güvenli yerlerde çek. Trafiğe çıkma.
8. **Gizlilik:** konum bilgisi gerekmiyor. İstersen telefonun kamera ayarından konum
   kaydını kapat. Fotoğraflarda insan yüzü ve plaka olmasın.

## 2. Etiketleme rehberi

Her fotoğrafa **algoritmanın sonucuna bakmadan önce** bir düzey ver. Sonucu görüp etiketi
değiştirmek ölçümü geçersiz kılar. Etiketleme tamamen göze dayanır:

| Düzey | Görünüm |
|-------|---------|
| **düşük** | Bir ya da birkaç ince (kılcal) çatlak. Dallanma yok ya da çok az. Çatlak kenarları sağlam, parça kopması yok. |
| **orta** | Belirgin, açılmış çatlaklar ya da birden çok uzun çatlak. Bazı dallanmalar ya da yer yer başlamış ağ yapısı. Kenarlarda hafif dağılma olabilir. |
| **yüksek** | Timsah sırtı ağı (çatlakların kapalı hücreler oluşturduğu yüzey), geniş açılmış çatlaklar, parça kopmaları ya da çökme başlangıcı. |

Kararsız kaldığında: "bu yolun bakım önceliği ne olurdu?" diye düşün.
Düşük = izlenebilir, orta = yakında onarılmalı, yüksek = acil onarım.

İstersen `tur` sütununa baskın çatlak türünü de yaz (`boyuna`, `enine`, `timsah`). Bu sütun
zorunlu değil; yalnızca hata analizinde kullanılır. Yolun doğrultusu fotoğrafta belli
değilse boş bırak.

## 3. Klasör yapısı ve etiket dosyası

```
data/istanbul/
    fotograflar/     telefon fotoğrafları (.jpg, .jpeg, .png)
    etiketler.csv    dosya, duzey, tur, not
```

Adımlar:

1. Fotoğrafları `data/istanbul/fotograflar/` klasörüne kopyala.
2. Şablonu oluştur:
   ```powershell
   .\.venv\Scripts\python.exe scripts\istanbul_hazirla.py
   ```
   Betik her fotoğraf için `etiketler.csv` dosyasına boş bir satır ekler. Var olan etiketlere
   dokunmaz.
3. `etiketler.csv` dosyasını Excel ya da bir metin düzenleyiciyle aç. Her satırın `duzey`
   sütununa `dusuk`, `orta` ya da `yuksek` yaz. Türkçe karakterli yazım (`düşük`, `yüksek`)
   da kabul edilir.
4. Betiği tekrar çalıştır. Eksik ya da hatalı etiketleri ve düzey dağılımını raporlar.
   "Hazır" yazınca küme saha testine (`eval/saha-testi`) hazırdır.

Excel CSV'yi kaydederken noktalı virgül (`;`) kullanabilir; betik iki ayırıcıyı da okur.
