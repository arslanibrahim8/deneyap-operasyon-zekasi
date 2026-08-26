---
description: Altı zorunlu MVP maddesinin 20 kabul kriterini tek tek doğrular ve X/6 raporu üretir. Demo öncesi, kapı denetimlerinde, madde kapsamına dokunan bir değişiklikten sonra veya "kaç madde bitti" sorusunda kullanılır.
argument-hint: "[madde numarası veya boş = hepsi]"
allowed-tools: Bash, Read, Grep, Glob
---

# Madde doğrulama

Altı zorunlu maddenin kabul kriterlerini **çalıştırarak** doğrular. Kodda ilgili fonksiyonu
görmek kanıt değildir; istek atılır, çıktı okunur.

Kriterlerin kanonik listesi: `.claude/skills/madde-dogrulama/kabul-kriterleri.md`
Bu dosyayı **oku**, ezberden kriter üretme. Liste değişirse orası değişir.

$ARGUMENTS verilmişse yalnızca o maddeyi doğrula (örn. `/madde-kontrol 5`), boşsa altısını da.

## Ön koşullar

```
make up          # db + api + scheduler ayakta olmalı
make seed        # sentetik veri yüklü olmalı
```

Servis ayakta değilse **doğrulama yapma** — "test edilemedi" de, "geçti" deme.
Seed verisi yoksa 2.3, 3.2, 6.x kriterleri anlamsızdır.

## Yöntem

1. `kabul-kriterleri.md` dosyasını oku.
2. Her kriter için oradaki **Nasıl** adımını uygula. Beş rolün jetonunu seed'den al.
3. Çıktıyı oradaki **Geçti** koşuluyla karşılaştır.
4. Düşen kriterde **ne bekleniyordu / ne döndü** ikilisini yaz. Tahmin etme, gördüğünü yaz.
5. Raporu `kabul-kriterleri.md` sonundaki biçimde ver.

## Kesin kurallar

- Bir madde, kriterlerinin **tamamı** geçmedikçe ✅ almaz. Kısmi geçiş yoktur.
- Doğrulanamayan kriter "geçti" sayılmaz; ⚠️ ile "test edilemedi: sebep" yazılır.
- **Hiçbir kriteri geçirmek için kod değiştirme.** Bu skill denetler, onarmaz. Düşen kriteri
  raporla; düzeltmeyi ayrı iş olarak ele al.
- Yetki kriterleri (1.2, 2.2) arayüzden değil, **doğrudan API'den** denenir. Menüde gizli olması
  kanıt değildir.
- 403 beklenen yerde 404 dönüyorsa kriter **düşer**. Sözleşme 403 diyor, jüri bunu deneyecek.

## Sık yapılan hata

En çok düşen kriter 3.4'tür: taslak üretimi çalışır ama üretilen taslak doğrudan veritabanına
yazılır. Kriter, taslak üretiminin **hiçbir şey kaydetmemesini** şart koşuyor. Çağrının öncesinde
ve sonrasında `SELECT count(*) FROM gorev;` almadan bu kriteri geçirme.
