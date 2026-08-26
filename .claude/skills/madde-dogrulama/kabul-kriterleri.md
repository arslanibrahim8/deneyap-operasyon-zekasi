# Altı zorunlu madde — 20 kabul kriteri

Kanonik liste. Tek kaynak: `madde-dogrulama` skill'i ve `madde-denetcisi` ajanı buraya bakar,
başka yerde kopyası tutulmaz. Kriter metni MVP dokümanı §8'den birebir alınmıştır.

Her satır demo sırasında test edilebilir olmalıdır. **Geçti demek için kanıt gerekir** — kodda
ilgili fonksiyonu görmek yetmez, çalıştırıp çıktısını görmek gerekir.

---

## Madde 1 — Rol bazlı giriş ve sorumluluk alanı

**1.1 · Beş rol tanımlı, her rol farklı ana sayfaya düşüyor**
Nasıl: Beş rolün her biriyle `POST /oturum/giris` → `GET /oturum/ben`. Dönen `rol` değeri ve
arayüzün yönlendirdiği ana sayfa kaydedilir.
Geçti: Beş farklı rol, beş farklı açılış görünümü. `merkez_operasyon` panoya, `il_sorumlusu`
"bugün ne yapmalıyım"a, `koordinator` risk listesine, `bilgi_yoneticisi` kaynak kütüphanesine,
`yetkili_yonetici` rapor sekmesine düşer.

**1.2 · İl sorumlusu hesabıyla merkez ekranlarına URL ile gidilemiyor — backend'de reddedilmeli**
Nasıl: İl sorumlusu jetonuyla merkez-only endpoint'lere doğrudan istek:
`POST /gorevler`, `POST /taslaklar/genelgeden`, `GET /devirler`, `GET /raporlar/denetim-izi`.
Geçti: Hepsi **403 `yetki_yok`**. Menüde gizlenmiş olması kanıt sayılmaz; jüri URL'yi elle yazacak.

## Madde 2 — Kullanıcı rolü ve sorumlu olduğu il/birim tanımı

**2.1 · Her kullanıcı bir birime bağlı**
Nasıl: `SELECT count(*) FROM kullanici WHERE birim_id IS NULL;`
Geçti: `0`. Ayrıca `kullanici.birim_id` kolonu NOT NULL kısıtı taşır.

**2.2 · İl sorumlusu yalnızca kendi ilinin görevlerini listeliyor; API'ye başka il kimliği
gönderilince 403 dönüyor**
Nasıl: Ankara il sorumlusu jetonuyla üç istek —
(a) `GET /gorevler` → dönen kayıtların `birim_id` kümesi,
(b) `GET /gorevler?birim_id=<İzmir>` → kapsam genişletme denemesi,
(c) `GET /gorevler/{izmir_gorev_id}` → başka ilin kaydına doğrudan erişim.
Geçti: (a) yalnızca Ankara birimi, (b) **403 `kapsam_disi`**, (c) **403 `kapsam_disi`**.
404 dönerse kriter **düşer** — sözleşme 403 diyor.

**2.3 · Koordinatör çoklu il görebiliyor**
Nasıl: Koordinatör jetonuyla `GET /gorevler`, dönen `birim_id` kümesinin boyutu.
Geçti: Birden fazla il. Tek il dönüyorsa kapsam hesabı yanlıştır.

## Madde 3 — Merkezi görev oluşturma ve atama

**3.1 · Tek formda: başlık, açıklama, sorumlu, il, öncelik, termin**
Nasıl: `POST /gorevler` altı alanın tamamıyla; ardından alan eksik bırakılarak tekrar.
Geçti: Tam gövde 201; eksik gövde 422 `dogrulama_hatasi`. Arayüzde altı alan tek formda görünür.

**3.2 · Bir görev birden çok ile aynı anda atanabiliyor (81 il senaryosu)**
Nasıl: `POST /gorevler` gövdesinde `iller: [...]` ile 81 il.
Geçti: 81 `gorev` satırı, her biri kendi `birim_id` ve `sorumlu_id` ile. Tek satır + çoklu-il
alanı **kabul edilmez** — durum makinesi il bazında bağımsız işlemelidir.

**3.3 · Şablondan görev oluşturma çalışıyor**
Nasıl: `GET /sablonlar` → `POST /gorevler/sablondan`.
Geçti: En az üç şablon mevcut; üretilen görev şablonun varsayılan kriterlerini ve süresini taşır.

**3.4 · Genelge metninden taslak üretimi çalışıyor; çıktı düzenlenebilir tablo olarak geliyor,
doğrudan kaydedilmiyor**
Nasıl: `POST /taslaklar/genelgeden` bir genelge metniyle; hemen ardından
`SELECT count(*) FROM gorev;` değeri karşılaştırılır.
Geçti: Taslak listesi döner **ve görev sayısı değişmez.** Kaydetme yalnızca `POST /gorevler/toplu`
ile olur. Bu ayrım insan onay kapısıdır; birleştirilirse kriter düşer.

## Madde 4 — Durum ve ilerleme takibi

**4.1 · Her görevin zaman çizelgesi var: kim, ne zaman, ne yaptı**
Nasıl: Bir görevde iki durum geçişi yap → `GET /gorevler/{id}/olaylar`.
Geçti: Her olay `aktor_id`, `zaman`, `eski_durum`, `yeni_durum`, `aciklama` taşır; sıralama kronolojik.

**4.2 · Her durum değişikliği olay günlüğüne yazılıyor ve silinemiyor**
Nasıl: Geçiş öncesi/sonrası `gorev_olayi` sayısı; ardından silme ve güncelleme denemesi:
`DELETE FROM gorev_olayi WHERE id=...;` ve `UPDATE gorev_olayi SET aciklama='x' WHERE id=...;`
Geçti: Sayı bir artar; **her iki DDL denemesi de veritabanı seviyesinde reddedilir.** Yalnızca
kodda metot bulunmaması yetmez — tetikleyici olmalı.

**4.3 · Merkez panosunda "hangi görev kimde, hangi durumda, kaç gün geçti" tek ekranda görünüyor**
Nasıl: Merkez operasyon jetonuyla `GET /gorevler` yanıtındaki alanlar.
Geçti: Her kayıtta sorumlu adı, durum ve termine kalan/geçen gün sayısı bulunur; arayüzde tek
ekranda, ikinci bir istek gerektirmeden görünür.

## Madde 5 — Durumlar ve açıklama

**5.1 · Bekliyor / Devam Ediyor / Tamamlandı / Gecikti — tam bu dört durum**
Nasıl: `app/domain/enums.py` içindeki durum listesi + `SELECT DISTINCT durum FROM gorev;`
Geçti: Tam dört değer, fazlası ve eksiği yok. `iptal`, `beklemede`, `onayda` gibi ek durum varsa
kriter düşer.

**5.2 · Geçerli geçişler tanımlı (Tamamlandı'dan Bekliyor'a dönülemiyor)**
Nasıl: `POST /gorevler/{id}/durum` ile geçersiz geçişler: `tamamlandi → bekliyor`,
`bekliyor → tamamlandi`, kullanıcı eliyle `→ gecikti`.
Geçti: Üçü de **409 `gecersiz_gecis`**. `gecikti` yalnızca zamanlanmış iş tarafından yazılır.

**5.3 · Devam Ediyor ve Tamamlandı geçişlerinde açıklama zorunlu**
Nasıl: `{yeni_durum: "devam_ediyor"}` açıklamasız, sonra `{yeni_durum: "tamamlandi"}` açıklamasız.
Geçti: İkisi de 422 `dogrulama_hatasi`. Boş string veya sadece boşluk da reddedilir.

**5.4 · Kapanış kalite kapısı: zorunlu kabul kriterleri işaretlenmeden Tamamlandı'ya geçilemiyor**
Nasıl: Zorunlu kriteri olan bir görevde kriterleri işaretlemeden `tamamlandi` denenir; sonra
kriterler işaretlenip tekrar denenir.
Geçti: İlk deneme **409 `kriter_karsilanmadi`**, ikinci deneme 200.

## Madde 6 — Termin uyarıları ve bildirimler

**6.1 · Termini geçen görev otomatik Gecikti'ye düşüyor (kullanıcı işaretlemesiyle değil,
zamanlanmış iş ile)**
Nasıl: Termini dünde olan `bekliyor` görev oluştur → termin taramasını elle tetikle →
görevin durumunu oku.
Geçti: Durum `gecikti` **ve** `gorev_olayi`'nda aktörü sistem olan bir satır var. Kullanıcı
isteğiyle `gecikti` yazılamıyor olmalı (bkz. 5.2).

**6.2 · Yaklaşan termin (T-3, T-1) işaretleniyor**
Nasıl: Termini 3 ve 1 gün sonrasında olan görevler oluştur → tarama → `GET /gorevler` yanıtı.
Geçti: Her iki görev de yaklaşan-termin işareti taşır; T-3 ve T-1 ayırt edilebilir.

**6.3 · İlgili kullanıcıya uygulama içi bildirim düşüyor ve tıklanınca göreve gidiyor**
Nasıl: Tarama sonrası ilgili sorumlunun jetonuyla `GET /bildirimler`.
Geçti: Bildirim var, `gorev_id` taşıyor, arayüzde tıklanınca o görevin detayına gidiyor.
Bildirim başka kullanıcının kuyruğunda görünmüyor.

**6.4 · Risk skoru: henüz gecikmemiş ama riskli görevler ayrı işaretli ve gerekçesi okunabilir
cümle olarak yazılı**
Nasıl: `GET /gorevler?riskli=true` → dönen kayıtların durumu; sonra
`GET /gorevler/{id}/risk` → `gerekce_metni`.
Geçti: Kayıtların durumu `gecikti` **değil** (henüz gecikmemiş) ve `gerekce_metni` insan tarafından
okunabilir tam bir cümle. Boş, kod parçası veya sayı listesi ise kriter **düşer** — kara kutu skor
kabul edilmez.

---

## Raporlama biçimi

`madde-denetcisi` ajanı bu listeyi koştuktan sonra şu biçimde rapor verir:

```
MADDE DENETİMİ — X/6

Madde 1  ✅  2/2
Madde 2  ✅  3/3
Madde 3  ⚠️  3/4   3.4 düştü: /taslaklar/genelgeden çağrısı gorev tablosuna 12 satır yazdı
Madde 4  ✅  3/3
Madde 5  ✅  4/4
Madde 6  ❌  2/4   6.1 düştü: tarama tetiklendi, durum bekliyor kaldı
                  6.4 düştü: gerekce_metni null
```

Bir madde, kriterlerinin **tamamı** geçmedikçe ✅ almaz. "Bir madde eksikse ekip sonraki
değerlendirme aşamasına geçemez" kuralı gereği kısmi geçiş diye bir şey yoktur.
