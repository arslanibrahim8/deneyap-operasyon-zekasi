---
paths:
  - "api/app/models/**"
  - "api/alembic/**"
  - "api/app/schemas/**"
---

# Veri modeli — Kapı 1'de kilitlendi

**Alan adları Türkçe kalır.** Tablo ve kolon adları aşağıdaki listeden sapmaz. Değişiklik
gerekiyorsa önce Kapı 1 kararı tartışılır, sonra kod yazılır.

Tüm tablolarda `id` birincil anahtar. Zaman alanları `timestamptz`, UTC saklanır.

## Çekirdek (V0 — altı zorunlu maddenin gövdesi)

```
kullanici(id, ad, rol, birim_id)
birim(id, il, tur[il|merkez])            ← kapsam kilidinin dayanağı
baglam(id, tur[program|yarisma], ad, donem)
gorev_sablonu(id, ad, varsayilan_kriterler, varsayilan_sure)

gorev(id, baslik, aciklama, sorumlu_id, birim_id, baglam_id,
      oncelik, termin, durum, kaynak[manuel|genelge|import])

gorev_kriteri(id, gorev_id, metin, zorunlu, karsilandi, gerekce)
gorev_olayi(id, gorev_id, tip, eski_durum, yeni_durum,
            aciklama, aktor_id, zaman)   ← denetim izi buradan doğar
risk_skoru(gorev_id, skor, gerekce_metni, hesap_zamani)

bildirim(id, kullanici_id, gorev_id, tip, metin, okundu, zaman)
```

> **`bildirim` MVP dokümanındaki 14 tabloluk listede yoktu.** Kabul kriteri 6.3
> ("ilgili kullanıcıya uygulama içi bildirim düşüyor ve tıklanınca göreve gidiyor")
> onsuz karşılanamıyor, o yüzden eklendi. Kapsamı **birim değil kullanıcı** bazlıdır:
> merkez birimine bağlı olmak başkasının bildirimini okuma hakkı vermez.
> Toplam 15 tablo.

## Bilgi katmanı (V1)

```
belge(id, ad, baglam_id, surum, gecerli_baslangic, gecerli_bitis, aktif)
parca(id, belge_id, metin, baslik, madde_no, sayfa, embedding)
soru(id, gorev_id, kullanici_id, metin, zaman)
yanit(id, soru_id, metin, guven, durum[yanitlandi|devredildi])
atif(yanit_id, parca_id)
devir(id, soru_id, atanan_id, cevap, sss_adayi_mi)
```

> **`parca.baslik` Kapı 1'den sonra eklendi.** Bölümleme `BÖLÜM 3: KANIT VE BELGELEME`
> gibi başlıkları zaten çıkarıyordu ama saklayacak kolon yoktu; `kaynak_havuzu` boş string
> geçiyordu. Dizin başlığı metinle birlikte indekslemek üzere yazılmıştı, dolayısıyla
> **ölçüm koşumu (dosyadan okur) ile canlı sistem (DB'den okur) farklı metni indeksliyordu.**
> Başlıkta geçen konular ("BAŞVURU", "DEĞERLENDİRME") hiç aranamıyordu.
> Migration: `d755e4e8d839`.

> **`gorev_olayi.tip` değerlerine `risk_karari` eklendi.** CLAUDE.md risk skorunu
> "öneri" sayıyor ve "nihai karar koordinatörde, kararı loglanır" diyor; kararın
> yazılacağı yer denetim izidir. Migration: `1af80ef8e782`.

## İlişkiler

| Yabancı anahtar | Hedef | Silme davranışı |
|---|---|---|
| `kullanici.birim_id` | `birim.id` | RESTRICT |
| `gorev.sorumlu_id` | `kullanici.id` | RESTRICT |
| `gorev.birim_id` | `birim.id` | RESTRICT |
| `gorev.baglam_id` | `baglam.id` | RESTRICT |
| `gorev_kriteri.gorev_id` | `gorev.id` | CASCADE |
| `gorev_olayi.gorev_id` | `gorev.id` | RESTRICT — denetim izi görevle birlikte silinmez |
| `gorev_olayi.aktor_id` | `kullanici.id` | RESTRICT |
| `risk_skoru.gorev_id` | `gorev.id` | CASCADE |
| `bildirim.kullanici_id` / `bildirim.gorev_id` | `kullanici.id` / `gorev.id` | CASCADE |
| `parca.belge_id` | `belge.id` | CASCADE |
| `atif.yanit_id` / `atif.parca_id` | `yanit.id` / `parca.id` | CASCADE / RESTRICT |
| `devir.soru_id` | `soru.id` | CASCADE |

`atif` birleşik birincil anahtar: `(yanit_id, parca_id)`.
`risk_skoru` görev başına en güncel satırı tutar; geçmiş isteniyorsa `hesap_zamani` ile çoklu satır.

## Çoklu il ataması

Bir genelge 81 il için görev üretir. Bu, **`gorev` tablosunda il başına bir satır** olarak
saklanır — çoklu-il alanı yoktur. Toplu üretim tek bir istekle N satır yaratır; her satırın kendi
`sorumlu_id`, `birim_id` ve durumu vardır. Böylece durum makinesi, termin ve risk skoru il bazında
bağımsız işler.

## İndeksler

```sql
CREATE INDEX ix_gorev_kapsam    ON gorev (birim_id, durum, termin);   -- kapsam + pano filtresi
CREATE INDEX ix_gorev_sorumlu   ON gorev (sorumlu_id, durum);         -- "bugün ne yapmalıyım"
CREATE INDEX ix_gorev_termin    ON gorev (termin) WHERE durum IN ('bekliyor','devam_ediyor');
CREATE INDEX ix_gorev_olayi_gorev ON gorev_olayi (gorev_id, zaman DESC);
CREATE INDEX ix_belge_gecerli   ON belge (baglam_id, aktif, gecerli_baslangic, gecerli_bitis);
CREATE INDEX ix_parca_embedding ON parca USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX ix_bildirim_kullanici ON bildirim (kullanici_id, okundu);
```

`ix_gorev_termin` kısmi indekstir: zamanlanmış termin taraması yalnızca açık görevlere bakar,
tamamlanmışları taramaz.

**Autogenerate bu indekslerin hiçbirini üretmez.** Kısmi indeks, ivfflat ve `gorev_olayi`
tetikleyicisi migration'a elle eklenir; üretilen dosyanın başındaki kontrol listesi bunu hatırlatır.

Enum'lar native PostgreSQL tipi olarak **değil**, `String` + `CheckConstraint` olarak saklanır.
Sebep: `ALTER TYPE ... ADD VALUE` geri alınamaz, yani `downgrade()` yazılamaz.

## Değişmez kurallar

- **`gorev_olayi` append-only.** UPDATE ve DELETE yasak. Veritabanı seviyesinde tetikleyici ile
  engellenir; ORM'de `gorev_olayi` için update/delete metodu yazılmaz. Bu, madde 4'ün kabul
  kriteri ("her durum değişikliği olay günlüğüne yazılıyor ve silinemiyor").
- **Her durum geçişi bir `gorev_olayi` satırı yazar.** Geçiş ve olay kaydı aynı transaction'da.
- **`gorev.durum` doğrudan UPDATE edilmez.** Yalnızca `app/domain/` içindeki durum makinesi
  üzerinden değişir; oradan geçmeyen yazma yolu açılmaz.
- **`belge` sürümlenir, silinmez.** Eski sürüm `aktif=false` ve `gecerli_bitis` ile pasife alınır.
  Asistan yalnızca `aktif=true` ve tarihi geçerli belgelerin parçalarından yanıt üretir.
- **`parca.embedding` `vector` tipindedir** (pgvector). Boyut `.env`'deki embedding modeline
  bağlıdır; migration'da sabit yazılır, model değişirse yeni migration üretilir.

## Migration

Şema değişikliği yalnızca Alembic ile. `make revision m="..."` → üretilen dosya okunur, downgrade
yolu kontrol edilir. Elle migration yazmak yasak; `.claude/skills/migration-yazma/` bakınız.
