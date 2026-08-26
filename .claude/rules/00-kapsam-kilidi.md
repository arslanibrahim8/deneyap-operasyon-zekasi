# Kapsam kilidi

Bu dosya `paths:` frontmatter'ı taşımaz — her oturumda yüklenir. Kısa tutulur.

## V0 · ÇEKİRDEK — pazarlık yok

Rol bazlı giriş · il/birim kapsamı · görev oluşturma ve çoklu il atama · durum makinesi ·
açıklama zorunluluğu · termin taraması ve otomatik gecikme · bildirim.

Altı zorunlu maddenin tamamı buradadır. **Kesme hattına asla girmez.**
V0'ın tamamı çalışmadan V1'e tek satır kod yazılmaz.

## V1 · FARKLILAŞTIRICI — Kapı 2'den sonra

Genelgeden toplu görev üretimi · göreve gömülü kaynaklı asistan · yanıt vermeme ve insana devir ·
sürüm/geçerlilik ve çelişki uyarısı · kural tabanlı risk skoru · kapanış kalite kapısı ve kabul
kriterleri.

## V2 · İYİ OLURDU — dokunulmaz

Isı haritası · il kartı · doğal dil sorgu · kapanış raporlarında benzerlik tespiti · PWA paketleme.
Hepsi `docs/iyi-olurdu.md`'ye sürgün. Tartışma orada biter.

## Kesme hattı — zaman daralırsa BU SIRAYLA kesilir

1. İçerik boşluğu raporu
2. "SSS'ye ekle" butonu
3. Sürüm çelişkisi tespiti
4. Genelgeden **toplu** üretim → tek görev üretimine düş
5. Kabul kriterlerinde AI ön kontrolü → sadece manuel işaretleme

**Altı zorunlu madde bu listede yok ve asla girmez.** Sıra atlanmaz: 3 kesilmeden 4'e bakılmaz.

## İki kapı

| Kapı | Zaman | Ne kilitlenir | Geçilemezse |
|---|---|---|---|
| **Kapı 1** | Gün 1 · 12:30 | DB şeması + API sözleşmesi. Bu saatten sonra değişmez. | Şema tartışması durur, mevcut hâli kilitlenir |
| **Kapı 2** | Gün 1 · 19:30 | Uçtan uca tek görev akıyor mu | **Özellik eklenmez, kapsam kesilir** |

Kapı 2'nin doğrulanacak akışı: görev oluştur → il sorumlusu açar → soru sorar → kaynaklı yanıt →
görev kapanır. Denetim: `/kapi-1` ve `/kapi-2`.

## Kapsam kararı verirken

Bir iş altı maddeden birine hizmet etmiyorsa V1 veya V2'dir. Emin değilsen `kapsam-bekcisi`
ajanını çalıştır. Kapsam dışı fikir koda değil, `docs/iyi-olurdu.md`'ye `ÖNERİ:` başlığıyla yazılır.

Beyan stratejisi: **resmen yalnızca Problem 1 beyan edilir.** P5'in maddeleri bu mimaride zaten
karşılanır ama taahhüt edilmez. "Yedi problemi birleştirdik" cümlesi asla kurulmaz.
