---
paths:
  - "api/app/api/**"
  - "api/app/core/**"
  - "api/app/domain/**"
  - "api/tests/birim/**"
---

# Güvenlik ve KVKK

Bu dosya `guvenlik-denetcisi` ajanının bağlayıcı referansıdır. Yeni veya değişen her endpoint
buradaki matrise göre denetlenir. Matriste satırı olmayan endpoint **eklenmiş sayılmaz.**

## Temel kural

> Yetki kontrolü yalnızca arayüzde yapılmaz. Menüde gizlemek yetmez; **backend'de reddedilir.**

Madde 1'in kabul kriteri: "İl sorumlusu hesabıyla merkez ekranlarına URL ile gidilemiyor."
Madde 2'nin kabul kriteri: "API'ye başka il kimliği gönderilince 403 dönüyor." Jüri bunu deneyecek.

## Kapsam nasıl hesaplanır

Kapsam `kullanici.birim_id` → `birim.tur` üzerinden **jetondan** türetilir, istekten değil.

| `birim.tur` | Görebildiği görevler |
|---|---|
| `il` | Yalnızca `gorev.birim_id == kullanici.birim_id` |
| `merkez` | Tüm birimler (81 il) |

`koordinator` çoklu il görür çünkü merkez birimine bağlıdır — ayrı bir kapsam tablosu yoktur.
İstekteki `birim_id` parametresi bir **daraltmadır**; kapsamı genişletemez. Kapsam dışına
çıkan parametre 403 `kapsam_disi` döndürür, sessizce yok sayılmaz.

## RBAC matrisi — rol × endpoint

✅ erişir · 🔒 erişir ama kapsamla sınırlı · ❌ 403 `yetki_yok`

| Endpoint | MO | İS | KO | BY | YY | Satır seviyesi kısıt |
|---|:--:|:--:|:--:|:--:|:--:|---|
| `POST /oturum/giris` | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| `GET /oturum/ben` | ✅ | ✅ | ✅ | ✅ | ✅ | Yalnızca çağıranın kaydı |
| `GET /gorevler` | ✅ | 🔒 | ✅ | ❌ | ✅ | İS: `birim_id = jeton.birim_id` zorunlu WHERE |
| `POST /gorevler` | ✅ | ❌ | ❌ | ❌ | ❌ | — |
| `GET /gorevler/{id}` | ✅ | 🔒 | ✅ | ❌ | ✅ | İS: görev kendi biriminde değilse 403 |
| `PATCH /gorevler/{id}` | ✅ | ❌ | ✅ | ❌ | ❌ | `durum` alanı bu endpoint'te reddedilir |
| `POST /gorevler/{id}/durum` | ✅ | 🔒 | ✅ | ❌ | ❌ | İS: yalnızca kendi birimindeki görev |
| `GET /gorevler/{id}/olaylar` | ✅ | 🔒 | ✅ | ❌ | ✅ | İS: kendi birimi |
| `GET /gorevler/{id}/kriterler` | ✅ | 🔒 | ✅ | ❌ | ✅ | İS: kendi birimi |
| `PATCH /gorevler/{id}/kriterler/{kid}` | ❌ | 🔒 | ✅ | ❌ | ❌ | İS: kendi birimi |
| `POST /gorevler/sablondan` | ✅ | ❌ | ❌ | ❌ | ❌ | — |
| `GET /gorevler/{id}/risk` | ✅ | ❌ | ✅ | ❌ | ✅ | Risk skoru il sorumlusuna gösterilmez |
| `POST /gorevler/{id}/risk/karar` | ✅ | ❌ | ✅ | ❌ | ❌ | YY skoru **okur**, karar **vermez**: denetleyen ile karar veren ayrı |
| `GET /sablonlar` | ✅ | ❌ | ✅ | ❌ | ❌ | — |
| `GET /baglamlar` | ✅ | ❌ | ✅ | ✅ | ✅ | Form `baglam_id` kaynağı. İS görev oluşturmaz |
| `POST /taslaklar/genelgeden` | ✅ | ❌ | ❌ | ❌ | ❌ | Kaydetmez; yalnızca taslak döner |
| `POST /gorevler/toplu` | ✅ | ❌ | ❌ | ❌ | ❌ | — |
| `GET /bildirimler` | 🔒 | 🔒 | 🔒 | 🔒 | 🔒 | Her rol yalnızca kendi bildirimleri |
| `POST /bildirimler/{id}/okundu` | 🔒 | 🔒 | 🔒 | 🔒 | 🔒 | Yalnızca bildirim sahibi |
| `GET /belgeler` | ✅ | ❌ | ✅ | ✅ | ❌ | — |
| `POST /belgeler` | ❌ | ❌ | ❌ | ✅ | ❌ | — |
| `PATCH /belgeler/{id}` | ❌ | ❌ | ❌ | ✅ | ❌ | Pasife alma yalnızca bilgi yöneticisinde |
| `POST /gorevler/{id}/sorular` | ✅ | 🔒 | ✅ | ❌ | ❌ | İS: kendi birimindeki görev |
| `GET /gorevler/{id}/sorular` | ✅ | 🔒 | ✅ | ❌ | ✅ | İS: kendi birimi. Soru-yanıt geçmişi |
| `GET /devirler` | ❌ | ❌ | ✅ | ❌ | ❌ | — |
| `POST /devirler/{id}/cevap` | ❌ | ❌ | ✅ | ❌ | ❌ | — |
| `GET /belgeler/celiskiler` | ✅ | ❌ | ✅ | ✅ | ✅ | Sürüm çelişkisi taraması |
| `GET /raporlar/ozet` | ✅ | ❌ | ✅ | ❌ | ✅ | — |
| `GET /raporlar/denetim-izi` | ❌ | ❌ | ❌ | ❌ | ✅ | — |
| `GET /raporlar/icerik-boslugu` | ❌ | ❌ | ❌ | ✅ | ✅ | — |
| `GET /saglik` | ✅ | ✅ | ✅ | ✅ | ✅ | Kimlik doğrulama istemez |

### Matristen okunan üç şey

1. **İl sorumlusunun ✅'i yoktur** — kapsamsız erişimi olan tek endpoint'i `/oturum/ben`,
   `/bildirimler` ve `/saglik`'tır. Geri kalan her şey 🔒 veya ❌.
2. **Risk skoru il sorumlusuna kapalıdır.** Skor bir yönetim aracıdır; sorumlunun kendi
   "risk notunu" görmesi davranış bozar ve gerekçe cümlesini savunmaya çevirir.
3. **Belge yazma yalnızca `bilgi_yoneticisi`nde.** Merkez operasyon bile kılavuz yükleyemez;
   sürüm/geçerlilik disiplini tek elde kalır.

## Yetki nasıl uygulanır

Her route iki bağımsız dependency alır — biri diğerinin yerine geçmez:

```
rol_gerekli("merkez_operasyon", "koordinator")   → 403 yetki_yok    (matristeki ❌ sütunu)
kapsam_dogrula(gorev)                            → 403 kapsam_disi  (matristeki 🔒 kısıtı)
```

Kapsam kontrolü **sorgunun WHERE'ine** girer, sonuç filtrelemesine değil. Önce tüm görevleri
çekip Python'da elemek yasaktır: sayfalama toplamını bozar ve kaçak açar.

Yeni endpoint yazarken `.claude/skills/endpoint-ekleme/` sırası izlenir; yetki dependency'si
olmayan route testten geçmez.

## Testle kanıtlanır — TDD zorunlu alan (b)

`api/tests/birim/test_yetki.py` içinde her 🔒 satırı için en az iki test:

- İl sorumlusu **kendi** ilinin görevine erişir → 200
- İl sorumlusu **başka** ilin görev id'sini dener → 403 `kapsam_disi`
- Her ❌ hücresi için: o rolle çağır → 403 `yetki_yok`
- `GET /gorevler` çağrısında `birim_id` parametresiyle kapsam genişletme denemesi → 403

Bu testler yazılmadan endpoint yazılmaz.

## KVKK ve maskeleme

Personel verisi tamamen sentetik ve takma adlıdır. Bunun üzerine dört kural:

| Ne | Kural |
|---|---|
| **Modele giden metin** | Gerçek kişi adı **hiç gönderilmez**. Prompt'ta kişi yerine rol + il geçer: "Ankara il sorumlusu". `kullanici.ad` model çağrısına asla girmez |
| **Serbest metin (`soru.metin`, `gorev_olayi.aciklama`)** | Yazma anında maskelenir: TC kimlik no (11 hane), telefon, e-posta, IBAN. Maskelenmiş hâli saklanır; ham metin hiç yazılmaz |
| **Günlükler** | Parola, jeton, `Authorization` başlığı loglanmaz. Hata günlüğünde istek gövdesi maskeli hâliyle görünür |
| **Model konumu** | On-prem çalışabilirlik korunur; veri kurum dışına çıkmaz. Bu hem KVKK hem maliyet argümanıdır |

Maskeleme `api/app/core/` içinde tek bir fonksiyondur ve yazma yolunda çağrılır — okuma anında
maskeleme yapılmaz, çünkü ham veri zaten diskte olmamalıdır.

## Kimlik doğrulama

JWT, `.env`'deki gizli anahtarla imzalanır. Jeton yükü: `kullanici_id`, `rol`, `birim_id`,
`birim_tur`. Kapsam bu yükten okunur — her istekte veritabanına kullanıcı sorgusu atılmaz, ama
rol veya birim değişikliğinde jeton geçersiz kılınır.

Parola `argon2` ile saklanır. `.env.example` içindeki demo parolaları yalnızca sentetik veri
içindir; üretimde kullanılmaz.
