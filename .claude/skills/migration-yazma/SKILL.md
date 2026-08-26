---
description: Alembic ile veritabanı migration üretme, geri alma ve seed ile ilişkisini yönetme. Model değiştiğinde, tablo veya kolon eklendiğinde, indeks eklenirken, migration çakışması çözülürken kullanılır.
argument-hint: "[migration aciklamasi]"
allowed-tools: Bash, Read, Grep, Glob, Edit
---

# Migration yazma

**Migration elle yazılmaz.** Alembic üretir, sen okur ve düzeltirsin. Bu bir üslup tercihi değil:
elle yazılan migration ile modeller sessizce ayrışır ve hata üretimde çıkar.

Şema referansı: `.claude/rules/10-veri-modeli.md`. Şema Kapı 1'de kilitlendi — kolon adı
değiştiren migration yazmadan önce dur ve sor.

## Sıra

```
1. api/app/models/ içindeki modeli değiştir
2. make revision m="kisa aciklama"      # autogenerate
3. Üretilen dosyayı OKU                 # api/alembic/versions/
4. upgrade() doğru mu, downgrade() dolu mu
5. make migrate                         # uygula
6. make seed                            # veri hâlâ yükleniyor mu
7. make test-hizli
```

3. adım atlanmaz. Autogenerate mükemmel değildir; aşağıdaki dört şeyi düzenli olarak kaçırır.

## Autogenerate'in kaçırdıkları

| Kaçırdığı | Ne yapmalı |
|---|---|
| **Sunucu tarafı varsayılanlar** | `server_default` elle eklenir |
| **Kısmi ve özel indeksler** | `ix_gorev_termin` (WHERE'li) ve `ix_parca_embedding` (ivfflat) elle yazılır |
| **Tetikleyiciler** | `gorev_olayi` append-only tetikleyicisi `op.execute()` ile eklenir |
| **Enum değeri değişimi** | PostgreSQL'de `ALTER TYPE ... ADD VALUE` elle yazılır, downgrade'i yoktur |

## downgrade() boş bırakılmaz

Her migration geri alınabilir olmalı. Demoda şema bozulursa geri dönebilmek tek kurtuluştur.

```
make migrate                  # upgrade head
alembic downgrade -1          # bir adım geri — üretilen dosyayı doğrulamak için koş
make migrate
```

Geri alınamayan bir işlem varsa (veri kaybı, `ALTER TYPE ADD VALUE`) `downgrade()` içine
`raise NotImplementedError` ve **sebebini** yaz. Sessiz `pass` bırakma.

## pgvector

`parca.embedding` `vector(N)` tipindedir. `N` embedding modeline bağlıdır ve migration'a **sabit**
yazılır. Model değişirse boyut değişir; bu yeni bir migration'dır, mevcut olanın düzenlenmesi değil.

İlk migration `CREATE EXTENSION IF NOT EXISTS vector;` içermelidir — modelden autogenerate
edilmez, elle eklenir.

## Seed ile ilişkisi

Seed migration değildir ve migration seed içermez. `make seed` yalnızca `make migrate` sonrası
çalışır. Zorunlu-olmayan-ama-gerekli referans veriler (üç görev şablonu, 81 il birimi) **seed'e**
girer, migration'a değil — böylece şema ile veri ayrı ilerler.

Seed bozulduysa: `make seed` yeniden çalıştırılabilir olmalıdır (idempotent). Demo öncesi
tazeleme buna dayanıyor (`.claude/skills/demo-hazirlik/`).

## Çakışma

İki dal aynı anda migration ürettiyse iki `head` oluşur:

```
alembic heads          # iki head görürsen
alembic merge -m "birlestir" <head1> <head2>
```

`down_revision` zincirini **elle düzenleme.** Merge migration'ı Alembic üretir.

## Yasak

- `api/alembic/versions/` altındaki uygulanmış bir dosyayı düzenlemek. Yeni migration üret.
- `alembic stamp` ile şemayı "olmuş gibi" göstermek.
- Modeli değiştirip migration üretmeden devam etmek.
