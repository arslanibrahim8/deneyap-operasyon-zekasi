---
description: Demo öncesi kontrol listesi - seed tazeleme, zamanlanmış işi manuel tetikleme, boş ve hata durumları, rol görünürlük testi, offline yedek. Prova öncesi, demo günü ve kod dondurmadan önce kullanılır.
allowed-tools: Bash, Read, Grep, Glob
---

# Demo hazırlık

Demo 5 dakika. Prova iki kez yapılır, offline yedek alınır, Gün 2 akşamı kod dondurulur.
Bu liste sırayla uygulanır; atlanan adım provada değil demoda patlar.

## 1 · Veriyi tazele

```
make down && make up
make seed
```

Sonra `.claude/skills/sentetik-veri/bozukluk-profilleri.md` sonundaki üç doğrulama sorgusunu koştur.

- Birinci sorgu tek bir ili açık ara önde göstermeli → kronik geciken il duruyor
- İkinci sorgu bir sorumluyu 12–15 açık görevle göstermeli → aşırı yük duruyor
- Üçüncü sorgu sıfırdan büyük olmalı → açıklamasız kapatılmış görevler duruyor

Profil tutmuyorsa demo anlatısının gerekçe cümleleri boş çıkar. Seed parametresini düzelt,
demoya bozuk veriyle girme.

## 2 · Zamanlanmış işi elle tetikle

Termin taraması normalde zamanlanmış çalışır. Demoda beklemek yok:

```
make tarama       # termin taramasi + otomatik gecikti + bildirim + risk skoru
```

Tetikledikten sonra doğrula:
- Termini geçmiş görevler `gecikti` oldu mu (kriter 6.1)
- T-3 / T-1 görevleri işaretlendi mi (6.2)
- İlgili sorumlunun `GET /bildirimler` kuyruğunda bildirim var mı (6.3)
- `GET /gorevler?riskli=true` **gecikmemiş** ama riskli görev döndürüyor mu ve `gerekce_metni`
  okunabilir bir cümle mi (6.4)

Demo anında canlı tetiklemek istiyorsan bunu **provada** dene — ilk kez sahnede tetikleme.

## 3 · Rol görünürlük testi

Jüri bunu deneyecek. Beş rolün her biriyle giriş yap, sonra **doğrudan API'den**:

```
il_sorumlusu jetonu → POST /gorevler                 → 403 yetki_yok
il_sorumlusu jetonu → GET  /gorevler?birim_id=<baska> → 403 kapsam_disi
il_sorumlusu jetonu → GET  /gorevler/{baska_il_id}    → 403 kapsam_disi
il_sorumlusu jetonu → GET  /raporlar/denetim-izi      → 403 yetki_yok
```

Arayüzde de URL'yi elle yazarak dene. Menüde gizli olması yetmez.
Tam liste: `.claude/rules/30-guvenlik-kvkk.md` RBAC matrisi.

## 4 · Boş, hata ve yükleniyor durumları

Cila tasarımdan değil buradan gelir. Beş ekranın her birinde üç durumu **gözle gör**:

| Durum | Nasıl tetiklenir |
|---|---|
| Boş | Hiç görevi olmayan bir il sorumlusu hesabıyla gir |
| Hata | API'yi durdur (`docker compose stop api`), ekranı yenile |
| Yükleniyor | Ağı yavaşlat (tarayıcı devtools → Slow 3G) |

Boş ekranda "veri yok" değil, ne yapılacağını söyleyen bir cümle olmalı. Hata ekranında ham
istisna metni görünmemeli. Sonra `docker compose start api`.

## 5 · Asistanın tuzak sorusu

Demonun en güçlü saniyesi: asistan bilmediğinde uydurmuyor, devrediyor.

- Kaynakta **olmayan** bir soru sor → yanıt gelmemeli, `durum: "devredildi"` dönmeli
- Devir kuyruğunda (`GET /devirler`) görünmeli
- Cevaplanabilir bir soru sor → yanıt gelmeli, atıf tıklanınca belge açılmalı, madde numarası doğru olmalı

Kaynaksız tek bir cümle üretiliyorsa demo öncesi eşiği yükselt.

## 6 · Canlı güncellik kanıtı

Bilgi yöneticisi eski kılavuzu pasife alır (`PATCH /belgeler/{id}`), **aynı soru** tekrar sorulur,
cevap değişir. Bunu provada baştan sona bir kez çalıştır — belge sürümleri seed'de hazır olmalı.

## 7 · Offline yedek

```
# Tam ekran video kaydı al: 5 dakikalık akışın tamamı, kesintisiz
```

İnternet, Docker veya model çökerse demo bu kayıttan devam eder. Kayıt **provadan sonra**,
veri tazeyken alınır. Altyazı ekle.

## 8 · Son kontrol

- [ ] `/madde-kontrol` → 6/6
- [ ] `make test` yeşil
- [ ] Beş ekran da açılıyor, konsol hatası yok
- [ ] Dört metrik kartı gerçek sayı gösteriyor, placeholder değil
- [ ] Video yedeği alındı ve **oynatılarak** kontrol edildi
- [ ] Kod donduruldu — bu saatten sonra yeni özellik yok

Son madde ihlal edilirse önceki yedi maddenin hepsi geçersizdir.
