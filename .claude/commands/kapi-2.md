---
description: Kapı 2 denetimi — uçtan uca tek görev akıyor mu, canlı doğrular. Akmıyorsa özellik eklenmez, kapsam kesilir.
allowed-tools: Bash, Read, Grep, Glob
---

# Kapı 2 — Uçtan uca tek görev akıyor mu

Kapı 2, Gün 1 · 19:30. Kuralı sert: **akmıyorsa özellik eklenmez, kapsam kesilir.**

Bu kapı kod okuyarak geçilmez. Akış **canlı** koşturulur. Ön prototipte bitirilecek tek akış
budur; altı akış yarım bırakılmaz, değerlendirme kurulunun sert baktığı yer burasıdır.

## Ön koşul

`make up` ayakta, `make seed` yüklü. Değilse dur ve söyle.

## Akışı canlı koştur

Her adımda **gerçek istek at, dönen gövdeyi göster.** Adım düşerse orada dur; sonraki adımları
"muhtemelen çalışır" diye işaretleme.

**1 · Merkez görev oluşturur**
`merkez_operasyon` jetonuyla `POST /gorevler` — başlık, açıklama, sorumlu, il, öncelik, termin.
Beklenen: 201 ve dönen `id`.

**2 · İl sorumlusu görevi görür**
O ilin `il_sorumlusu` jetonuyla `GET /gorevler` → görev listede mi?
Sonra **başka** bir ilin sorumlusuyla aynı istek → görev listede **olmamalı**.
Bu iki kontrol birlikte yapılır; ilki tek başına kapsamın çalıştığını kanıtlamaz.

**3 · Durum ilerler**
`POST /gorevler/{id}/durum` → `devam_ediyor`, açıklama ile. Beklenen: 200.
Açıklamasız aynı istek → 422. İkisini de dene.

**4 · Sorumlu göreve soru sorar**
`POST /gorevler/{id}/sorular` — kaynakta cevabı olan bir soru.
Beklenen: `{metin, guven, atiflar[], durum: "yanitlandi"}`, `atiflar` **boş değil.**
Atıftaki belge ve madde numarası gerçekten o belgede mi — bir atfı doğrula.

**5 · Tuzak soru devrediliyor**
Kaynakta cevabı **olmayan** bir soru sor.
Beklenen: `durum: "devredildi"`, `metin` boş, `atiflar` boş. Ardından `GET /devirler` kuyruğunda görünüyor mu?
Kaynaksız tek cümle üretiliyorsa bu adım **düşer** — ürünün en güçlü iddiası burada.

**6 · Görev kapanır**
Zorunlu kriterleri işaretlemeden `tamamlandi` dene → 409 `kriter_karsilanmadi`.
Sonra `PATCH /gorevler/{id}/kriterler/{kid}` ile işaretle, tekrar dene → 200.

**7 · İz kaldı mı**
`GET /gorevler/{id}/olaylar` → her geçiş için satır var mı, aktör ve zaman dolu mu?

## Raporun

```
KAPI 2 — AKIYOR | AKMIYOR

1 Görev oluşturma    ✅ 201, id=418
2 Kapsam görünürlüğü ✅ kendi ili görüyor, başka il görmüyor
3 Durum geçişi       ✅ 200 / açıklamasız 422
4 Kaynaklı yanıt     ✅ guven=0.84, 2 atıf, madde 4.2 doğrulandı
5 Devir              ❌ tuzak soruya metin üretti, guven=0.31, atıf yok
6 Kapanış kapısı     ✅ 409 -> işaretle -> 200
7 Olay günlüğü       ✅ 4 olay
```

## Kapı düşerse

Kuralı uygula ve bunu açıkça yaz:

> **KAPI 2 GEÇİLEMEDİ. Yeni özellik eklenmez.** Kesme hattı sırayla uygulanır:
> 1. İçerik boşluğu raporu → 2. "SSS'ye ekle" → 3. Sürüm çelişkisi → 4. Toplu üretim → tek görev
> → 5. Kriterlerde AI ön kontrolü → manuel işaretleme
>
> Altı zorunlu madde bu listede yok ve asla girmez.

Düşen adımı onarmak için kod yazma — durumu raporla, kesme kararını kullanıcı verir.
