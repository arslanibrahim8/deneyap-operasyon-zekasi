---
paths:
  - "api/app/api/**"
  - "api/app/schemas/**"
  - "web/src/api/**"
---

# API sözleşmesi — Kapı 1'de kilitlendi

Taban yol `/api/v1`. Sözleşme Kapı 1'de dondu: arayüz ve mock sunucu buna göre yazıldı, bu
saatten sonra endpoint adı veya alan adı değişmez. Yeni endpoint eklenirken
`.claude/skills/endpoint-ekleme/` sırası izlenir.

## Endpoint listesi

Rol sütunu **kısaltmadır**; bağlayıcı yetki matrisi `30-guvenlik-kvkk.md` içindedir.
MO = merkez_operasyon · İS = il_sorumlusu · KO = koordinator · BY = bilgi_yoneticisi · YY = yetkili_yonetici

### Oturum ve kimlik — madde 1

| Metot | Yol | Erişim | Not |
|---|---|---|---|
| POST | `/oturum/giris` | herkes | `{eposta, parola}` → `{erisim_jetonu, rol, birim_id}` |
| GET | `/oturum/ben` | tüm roller | Rol yönlendirmesinin kaynağı. Giriş ayrı ekran değil |

### Görevler — madde 3, 4, 5

| Metot | Yol | Erişim | Not |
|---|---|---|---|
| GET | `/gorevler` | tüm roller | Kapsam filtresi **sunucuda** uygulanır (aşağı bak) |
| POST | `/gorevler` | MO | `iller[]` verilirse il başına bir `gorev` satırı yaratır |
| GET | `/gorevler/{id}` | kapsam içi | Kapsam dışıysa 403 |
| PATCH | `/gorevler/{id}` | MO, KO | Yalnızca `baslik, aciklama, oncelik, termin`. `durum` **buradan değişmez** |
| POST | `/gorevler/{id}/durum` | kapsam içi | `{yeni_durum, aciklama}` → tek durum geçiş yolu |
| GET | `/gorevler/{id}/olaylar` | kapsam içi | Zaman çizelgesi: kim, ne zaman, ne yaptı |
| GET | `/gorevler/{id}/kriterler` | kapsam içi | Kabul kriteri listesi |
| PATCH | `/gorevler/{id}/kriterler/{kriter_id}` | İS, KO | `{karsilandi, gerekce}` |
| POST | `/gorevler/sablondan` | MO | `{sablon_id, iller[], termin}` |
| GET | `/gorevler/{id}/risk` | MO, KO, YY | `{skor, gerekce_metni, hesap_zamani}` |
| POST | `/gorevler/{id}/risk/karar` | MO, KO | `{karar, gerekce}` → denetim izine `risk_karari` olayı |

`GET /gorevler` sorgu parametreleri: `birim_id` `il` `durum` `oncelik` `baglam_id` `sorumlu_id`
`termin_baslangic` `termin_bitis` `riskli` `sirala` (varsayılan `risk_desc`) + sayfalama.

### Görev şablonları ve bağlam — madde 3

| Metot | Yol | Erişim |
|---|---|---|
| GET | `/sablonlar` | MO, KO |
| GET | `/baglamlar` | MO, KO, BY, YY |

Yönetim ekranı yok; veritabanında üç hazır şablon ve iki bağlam bulunur.

`/baglamlar` **Kapı 1'den sonra eklendi.** Gerekçe: `gorev.baglam_id` NOT NULL ve madde 3'ün
görev oluşturma formu bu alanı doldurmak zorunda; arayüzün geçerli id'leri öğreneceği başka uç
yoktu. Sabit kodlanan id her `make seed` sonrası kırılıyordu. Endpoint **eklendi**, mevcut hiçbir
uç veya alan adı **değişmedi** — Kapı 1'in kilitlediği şey budur.

### Genelgeden taslak üretimi — V1, AI

| Metot | Yol | Erişim | Not |
|---|---|---|---|
| POST | `/taslaklar/genelgeden` | MO | Metin → taslak listesi. **Hiçbir şey kaydetmez** |
| POST | `/gorevler/toplu` | MO | Düzeltilmiş taslakları kalıcı hâle getirir |

İki adım kasten ayrıdır: insan onay kapısı buradadır. `/taslaklar/genelgeden` yanıtı doğrudan
`/gorevler/toplu`'ya geçirilmez; arayüz düzenlenebilir tablo gösterir.

### Bildirimler — madde 6

| Metot | Yol | Erişim | Not |
|---|---|---|---|
| GET | `/bildirimler` | tüm roller | Yalnızca çağıranın bildirimleri |
| POST | `/bildirimler/{id}/okundu` | sahibi | |

Bildirim gövdesi `gorev_id` taşır; arayüz tıklamada göreve gider.

### Kaynak kütüphanesi — V1

| Metot | Yol | Erişim | Not |
|---|---|---|---|
| GET | `/belgeler` | BY, KO, MO | `baglam_id`, `aktif` filtresi |
| POST | `/belgeler` | BY | Yükleme + bölümleme + indeksleme tetikler |
| PATCH | `/belgeler/{id}` | BY | Pasife alma: `{aktif, gecerli_bitis}` |
| GET | `/belgeler/celiskiler` | MO, KO, BY, YY | Sürüm çelişkisi taraması. Pasif sürümler dahil |

### Asistan ve devir — V1

| Metot | Yol | Erişim | Not |
|---|---|---|---|
| POST | `/gorevler/{id}/sorular` | kapsam içi | Soru → yanıt. Eşik altı → `durum: "devredildi"` |
| GET | `/gorevler/{id}/sorular` | kapsam içi | Soru-yanıt geçmişi. Sayfa zarfı döner |
| GET | `/devirler` | KO | Yanıtlanamayan soru kuyruğu. `?yalnizca_acik=true` |
| POST | `/devirler/{id}/cevap` | KO | `{cevap, sss_adayi_mi}` |

### Raporlar — madde 4, yönetici sekmesi

| Metot | Yol | Erişim |
|---|---|---|
| GET | `/raporlar/ozet` | YY, MO, KO |
| GET | `/raporlar/denetim-izi` | YY |
| GET | `/raporlar/icerik-boslugu` | YY, BY |

### Sağlık

`GET /saglik` — kimlik doğrulama istemez, `{durum, surum}` döner.

## Kapı 1'den sonra eklenen uçlar

Kapı 1 endpoint **adı ve alan adı değiştirmeyi** kilitler; eklemeyi değil. Eklenen üç uç:

| Uç | Gerekçe |
|---|---|
| `GET /baglamlar` | `gorev.baglam_id` NOT NULL; formun geçerli id'yi öğreneceği uç yoktu |
| `GET /belgeler/celiskiler` | Sürüm çelişkisi taraması arayüze açılmalıydı |
| `POST /gorevler/{id}/risk/karar` | CLAUDE.md: skor öneridir, "nihai karar koordinatörde, **kararı loglanır**" |

Üçü de matrise satır olarak eklendi ve `tests/duman/test_sozlesme.py` kayıtlı route ile
matrisin örtüştüğünü her koşuda doğrular.

## Sayfalama standardı

İstek: `?sayfa=1&boyut=25`. `sayfa` 1'den başlar, `boyut` varsayılan 25, **azami 100**.
Aşan değer 422 döner, sessizce kırpılmaz.

```json
{
  "veriler": [],
  "sayfa": 1,
  "boyut": 25,
  "toplam": 173
}
```

Liste döndüren her endpoint bu zarfı kullanır. Çıplak dizi dönen endpoint yoktur.

## Hata biçimi

```json
{
  "hata": {
    "kod": "kapsam_disi",
    "mesaj": "Bu görev sizin sorumluluk alanınızda değil.",
    "ayrinti": { "gorev_id": 412 }
  }
}
```

| HTTP | `kod` | Ne zaman |
|---|---|---|
| 400 | `gecersiz_istek` | Gövde okunamadı |
| 401 | `kimlik_yok` | Jeton yok veya süresi dolmuş |
| 403 | `yetki_yok` | Rol bu endpoint'e erişemez |
| 403 | `kapsam_disi` | Rol erişebilir ama **kayıt** sorumluluk alanı dışında |
| 404 | `bulunamadi` | Kayıt gerçekten yok |
| 409 | `gecersiz_gecis` | Durum makinesinin izin vermediği geçiş |
| 409 | `kriter_karsilanmadi` | Zorunlu kabul kriteri işaretlenmeden `tamamlandi` denendi |
| 422 | `dogrulama_hatasi` | Alan doğrulaması düştü; `ayrinti` alan alan hata verir |

**403/404 ayrımı bilinçlidir.** Kapsam dışı kayıt için 404 dönüp varlığı gizlemiyoruz: madde 2'nin
kabul kriteri "API'ye başka il kimliği gönderilince **403** dönüyor" diyor. Jüri bunu deneyecek.

## Kapsam filtresi sunucuda uygulanır

`GET /gorevler` çağrısında `birim_id` parametresi bir **daraltmadır, genişletme değildir.**
Kullanıcının kapsamı jetondan okunur; parametre kapsam dışına çıkarsa 403 döner. Arayüzden gelen
filtreye güvenilmez.

## Dondurulmuş şemalar

Bu iki şema hazırlık döneminde kilitlendi; mock sunucu ve arayüz bunlara göre yazıldı.

**Asistan yanıtı**
```json
{
  "metin": "…",
  "guven": 0.82,
  "atiflar": [{ "belge": "DENEYAP Kılavuzu 2025", "madde": "4.2", "sayfa": 17 }],
  "durum": "yanitlandi"
}
```
`durum: "devredildi"` geldiğinde `metin` boş, `atiflar` boştur — **kaynaksız metin üretilmez.**

**Görev taslağı**
```json
{
  "baslik": "…",
  "aciklama": "…",
  "iller": ["Ankara", "İzmir"],
  "oncelik": "yuksek",
  "onerilen_termin": "2026-09-15",
  "kriterler": [{ "metin": "…", "zorunlu": true }]
}
```

## Yeni endpoint eklerken

Sıra: şema → route → **yetki dependency** → test → OpenAPI. Yetki adımı atlanamaz.
Endpoint eklendikten sonra `30-guvenlik-kvkk.md`'deki matrise satır eklenir ve
`guvenlik-denetcisi` ajanı çalıştırılır.
