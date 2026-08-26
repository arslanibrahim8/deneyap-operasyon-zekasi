---
description: Kapı 1 denetimi — DB şeması ve API sözleşmesi kilitlendi mi, kod sözleşmeyle uyumlu mu.
allowed-tools: Bash, Read, Grep, Glob
---

# Kapı 1 — Şema ve API sözleşmesi kilidi

Kapı 1, Gün 1 · 12:30. Bu saatten sonra şema ve sözleşme değişmez. Üç kişilik ekipte en büyük
risk kod değil, birbirini bekleme; bu kapı beklemeyi bitirir.

Referanslar: `.claude/rules/10-veri-modeli.md` · `.claude/rules/20-api-sozlesmesi.md`

## Denetle

**1 · Şema tam mı**
`10-veri-modeli.md`'deki 15 tablonun tamamı `api/app/models/` içinde tanımlı mı?
Kolon adları Türkçe ve listedeki adlarla birebir mi? Eksik veya fazla tablo/kolon listele.

**2 · Migration üretilmiş mi**
`api/alembic/versions/` boş değil mi? `make migrate` temiz geçiyor mu?
İlk migration `CREATE EXTENSION IF NOT EXISTS vector;` içeriyor mu?

**3 · İndeksler ve kısıtlar**
`10-veri-modeli.md`'deki altı indeks migration'da var mı?
`gorev_olayi` append-only tetikleyicisi kurulu mu? (Autogenerate bunu kaçırır.)
`kullanici.birim_id` NOT NULL mu? (Kriter 2.1)

**4 · Endpoint sözleşmesi**
`20-api-sozlesmesi.md`'deki endpoint listesi ile `api/app/api/routers/` altındaki route'ları
karşılaştır. **İki yönlü** kontrol et: sözleşmede olup kodda olmayan, kodda olup sözleşmede olmayan.

**5 · Dondurulmuş şemalar**
Asistan yanıtı `{metin, guven, atiflar[], durum}` ve görev taslağı
`{baslik, aciklama, iller[], oncelik, onerilen_termin, kriterler[]}` — `api/app/schemas/`
içinde tanımlı mı, alan adları birebir mi?

**6 · Mock sunucu hizada mı**
`web/src/api/mock/` içindeki sahte yanıtlar aynı alan adlarını kullanıyor mu?
Hizada değilse K3 boşa çalışıyor demektir — bu, kapının en sık kaçırılan maddesi.

**7 · Enum'lar**
`app/domain/enums.py` içindeki rol, durum, oncelik, kaynak, baglam.tur, yanit.durum değerleri
`CLAUDE.md`'deki tablo ile birebir mi?

## Raporun

```
KAPI 1 — KİLİTLİ | KİLİTLENEMEDİ

1 Şema            ✅ 15/15 tablo
2 Migration       ✅ 3 dosya, temiz uygulanıyor
3 İndeks/kısıt    ⚠️ gorev_olayi tetikleyicisi yok -> kriter 4.2 düşer
4 Endpoint        ✅ 27/27
5 Şemalar         ✅
6 Mock hizada     ❌ web mock'ta "deadline", sözleşmede "termin"
7 Enum            ✅
```

Bir madde bile ❌ ise kapı kilitlenmemiştir. Ne yapılması gerektiğini tek cümleyle yaz.

**Şema değişikliği önerme.** Sözleşme kilitli; sapma varsa kod sözleşmeye uydurulur, sözleşme
koda değil.
