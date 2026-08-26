---
description: Yeni API endpoint'i eklerken izlenecek beş adımlı sıra - şema, route, yetki dependency, test, OpenAPI. Endpoint eklenirken, mevcut bir endpoint'in imzası veya yetkisi değişirken kullanılır.
argument-hint: "[METOT /yol]"
allowed-tools: Read, Grep, Glob, Edit, Write, Bash
---

# Endpoint ekleme

Sıra **bağlayıcıdır**. Adım atlanmaz, sırası değişmez. Yetki adımı olmadan yazılan endpoint
`guvenlik-denetcisi` denetiminden geçmez.

Önce oku: `.claude/rules/20-api-sozlesmesi.md` ve `.claude/rules/30-guvenlik-kvkk.md`.

## 0 · Kapsam kontrolü — koddan önce

Bu endpoint altı zorunlu maddeden hangisine hizmet ediyor? Cevap veremiyorsan **yazma.**
V1/V2 işiyse `docs/iyi-olurdu.md`'ye `ÖNERİ:` başlığıyla yaz. Emin değilsen `kapsam-bekcisi`
ajanını çalıştır.

Sözleşme Kapı 1'de dondu. Yeni endpoint eklemek sözleşmeyi genişletmektir; mevcut bir
endpoint'in **alan adını değiştirmek** ise sözleşmeyi bozmaktır ve arayüzü kırar. İkincisini
yapmadan önce dur ve sor.

## 1 · Şema — `api/app/schemas/`

İstek ve yanıt Pydantic şemaları. Alan adları Türkçe, `10-veri-modeli.md`'deki adlardan sapmaz.
Liste dönüyorsa sayfalama zarfı kullanılır: `{veriler, sayfa, boyut, toplam}`. Çıplak dizi dönme.

## 2 · Route — `api/app/api/routers/`

Route yalnızca üç şey yapar: şema doğrular, servis çağırır, yanıt döndürür. **İş kuralı route'a
yazılmaz** — domain veya service katmanına gider.

## 3 · Yetki dependency — atlanamaz

İki bağımsız dependency eklenir; biri diğerinin yerine geçmez:

```python
rol_gerekli("merkez_operasyon", "koordinator")   # 403 yetki_yok    — matristeki ❌
kapsam_dogrula(...)                              # 403 kapsam_disi  — matristeki 🔒
```

Kapsam kontrolü **sorgunun WHERE'ine** girer. Tüm kayıtları çekip Python'da elemek yasaktır:
sayfalama toplamını bozar ve kaçak açar.

Ardından `30-guvenlik-kvkk.md`'deki RBAC matrisine **satır ekle.** Matriste satırı olmayan
endpoint eklenmiş sayılmaz.

## 4 · Test — `api/tests/`

Yetki testi zorunludur (TDD alanı b), iş mantığı testi endpoint'in doğasına bağlıdır.

`api/tests/birim/test_yetki.py` içine matristeki her hücre için:
- Her ❌ rol → 403 `yetki_yok`
- Her 🔒 rol: kendi kapsamı → 200, başka kapsam → 403 `kapsam_disi`
- Kapsam genişletme denemesi (parametreyle başka birim) → 403

Basit CRUD ise smoke test yeterli (`api/tests/duman/`); tam TDD döngüsü gerekmez.
Durum makinesi, yetki veya risk skoruna dokunuyorsa **önce test yaz** (`api/tests/birim/`).

## 5 · OpenAPI

FastAPI şemayı üretir; `summary`, `description` ve `responses` elle doldurulur — hata kodları
(403 `yetki_yok` / 403 `kapsam_disi` / 409 …) yanıt örnekleriyle görünür olmalı. Arayüz ve mock
sunucu bu çıktıdan besleniyor.

`20-api-sozlesmesi.md`'deki endpoint tablosuna satır ekle. Sözleşme dosyası ile kod arasında
fark kalmasın.

## Bitirmeden önce

```
make test-hizli      # yetki testleri geçiyor mu
make lint
```

Sonra `guvenlik-denetcisi` ajanını çalıştır. Bulgu varsa endpoint bitmemiştir.
