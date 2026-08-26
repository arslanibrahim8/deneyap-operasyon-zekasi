---
paths:
  - "api/**/*.py"
  - "web/**/*.ts"
  - "web/**/*.tsx"
---

# Kod standardı

## Adlandırma — tek kural

**Teknik modül ve dizin adları İngilizce, alan (domain) terimleri Türkçe.**

```
api/app/models/gorev.py          ✅   api/app/modeller/gorev.py        ❌
api/app/api/routers/gorevler.py  ✅   api/app/api/routers/tasks.py     ❌
web/src/screens/GorevDetayi.tsx  ✅   web/src/ekranlar/TaskDetail.tsx  ❌
```

Veritabanı alan adları **her zaman Türkçe** ve `10-veri-modeli.md`'deki listeden sapmaz.
ORM alanı ile kolon adı aynıdır; `Column("termin")` gibi eşleme yazılmaz.

| Öğe | Biçim | Örnek |
|---|---|---|
| Python modül/fonksiyon/değişken | `snake_case` | `risk_skoru_hesapla` |
| Python sınıf | `PascalCase` | `Gorev`, `DurumGecisi` |
| Sabit / enum değeri | `snake_case` string | `"devam_ediyor"` |
| React bileşen ve dosyası | `PascalCase` | `KaynakKarti.tsx` |
| TS değişken/fonksiyon | `camelCase` | `gorevleriGetir` |
| API yolu | çoğul, Türkçe, kebab yok | `/gorevler/{id}/olaylar` |
| Test dosyası | `test_<konu>.py` | `test_durum_makinesi.py` |

Enum değerleri koda string olarak gömülmez; `app/domain/enums.py` içinden okunur.

## Tip zorunluluğu

- **Her fonksiyon imzası tiplidir.** Parametre ve dönüş tipi eksik bırakılmaz.
- `Any` yasak sayılır; kaçınılmazsa üstüne neden yazılır.
- Pydantic şemaları `from __future__ import annotations` kullanır.
- `ruff` yapılandırması bunu zorlar; `# noqa` gerekçesiz yazılmaz.
- TypeScript `strict: true`. `any` yerine `unknown` + daraltma.

## Katman sınırları

```
app/api/routers/   → HTTP. İş kuralı yok. Şema doğrular, servis çağırır, yanıt döndürür
app/api/deps.py    → kimlik + rol + kapsam dependency'leri
app/domain/        → saf iş kuralları. DB ve HTTP bilmez. TDD zorunlu alan
app/services/      → domain + repository orkestrasyonu, transaction sınırı
app/models/        → SQLAlchemy modelleri
app/schemas/       → Pydantic istek/yanıt şemaları
app/scheduler/     → zamanlanmış işler (termin taraması, risk skoru yeniden hesabı)
```

`app/domain/` içinden `sqlalchemy` veya `fastapi` import edilmez. Bu kural durum makinesi ve risk
skorunun testini veritabanı olmadan çalıştırılabilir kılar — üç TDD alanının hızlı koşmasının sebebi budur.

## Test yapısı

```
api/tests/birim/    → TDD zorunlu. DB yok, HTTP yok, mock yok. Milisaniyeler içinde koşar
  test_durum_makinesi.py   (a) geçiş kuralları
  test_yetki.py            (b) rol ve il/birim kapsamı
  test_risk_skoru.py       (c) skor hesabı ve gerekçe üretimi
api/tests/duman/    → smoke. Uygulama ayağa kalkıyor mu, uç uca bir istek geçiyor mu
```

**TDD yalnızca `tests/birim/` altındaki üç alanda zorunludur.** Önce başarısız test, sonra kod.
Basit CRUD, şema tanımı ve yapıştırma kodunda tam TDD döngüsü uygulanmaz; smoke test yeterlidir.
48 saatimiz var — disiplin doğruluk iddiasının dayandığı yere harcanır, her yere değil.

`make test-hizli` yalnızca `tests/birim/` koşar ve commit öncesi hook budur. Yavaşlarsa ekip
hook'u kapatır; bu yüzden bu dizine DB'ye bağlanan test girmez.

### Risk skoru testinin özel kuralı

Her risk kuralı testi iki şeyi birden doğrular: **skora katkı** ve **gerekçe cümlesi parçası.**
Gerekçe üretmeyen kural testten geçmez — `.claude/skills/risk-skoru-kurali/` bakınız.

## Commit formatı

```
<tip>(<kapsam>): <özet>

<gövde — neden, ne değil>
```

`tip`: `madde` `altyapi` `duzeltme` `test` `belge` `bicim` `refactor`
`kapsam`: `gorev` `yetki` `durum` `risk` `asistan` `belge` `bildirim` `seed` `arayuz`

Özet Türkçe, 72 karakteri geçmez, emir kipi: "ekle", "düzelt", "kaldır".
Depo genelini ilgilendiren işte (`altyapi`, `belge`) kapsam parantezi yazılmayabilir.

Altı zorunlu maddeye dokunan commit'ler `madde(...)` tipiyle işaretlenir; `/madde-kontrol`
raporunun izini bu sayede sürebiliyoruz.

```
madde(durum): tamamlandi gecisinde zorunlu kriter kontrolu ekle

Kabul kriteri 5.4 gerektiriyor. Kriter karsilanmadan gecis denenirse
409 kriter_karsilanmadi doner. Testi tests/birim/test_durum_makinesi.py.
```

Kapsam dışına çıkan commit atılmaz; fikir `docs/iyi-olurdu.md`'ye yazılır.

## Biçimlendirme

`ruff format` + `ruff check --fix` (Python), `prettier` + `eslint` (TS/TSX). Düzenlenen dosyada
otomatik çalışır (PostToolUse hook). Elle biçim tartışması yapılmaz.

Özel CSS yazılmaz — shadcn/ui bileşenleri kullanılır. Cila zamanı tasarımdan değil, boş/hata/
yükleniyor durumlarından gelir.
