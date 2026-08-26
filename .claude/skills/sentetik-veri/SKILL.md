---
description: Gerçekçi Türkçe sentetik veri üretimi - 81 il, beş rol, altı aylık görev geçmişi ve kasten enjekte edilmiş bozukluklar. Seed yazarken, tazelerken, demo verisi gerçekçi görünmediğinde veya risk skorunun geriye dönük testi için veri gerektiğinde kullanılır.
allowed-tools: Bash, Read, Write, Edit, Grep, Glob
---

# Sentetik veri

Demo verisi ürünün yarısıdır. Jüri sahte veriyi bir bakışta tanır ve tanıdığı anda geri kalan
her şeye şüpheyle bakar.

## İki kural

**1 · İl adları gerçek, kişi adları takma.**
81 ilin tamamı gerçek adıyla. Kişi adları uydurma ama **Türkçe ve doğal**: "Selin Aktaş",
"Burak Özdemir". `test1`, `user_42`, `Ahmet Ahmet` gibi adlar demoyu bitirir.

Gerçek personel verisi kullanılmaz. Bu bir KVKK konumlandırmasıdır, kolaylık değil: modele isim
zaten gitmiyor, veri de zaten sentetik.

**2 · Kasten bozukluk enjekte edilir.**
Kusursuz veriyle yapılan demo inandırıcı olmuyor. Dört bozukluk profili, oranları ve doğrulama
sorgularıyla birlikte: `.claude/skills/sentetik-veri/bozukluk-profilleri.md`

Bu dosyayı **oku**, oranları ezberden uydurma.

## İçerik hedefleri

| Ne | Miktar | Not |
|---|---|---|
| `birim` | 81 il + 1 merkez | `tur` alanı: `il` / `merkez` |
| `kullanici` | 81 il sorumlusu + 2 merkez operasyon + 2 koordinatör + 1 bilgi yöneticisi + 1 yetkili yönetici | Her rolün en az bir demo hesabı |
| `baglam` | 2 | Bir `program` (DENEYAP), bir `yarisma` (TEKNOFEST) |
| `gorev_sablonu` | 3 | Yönetim ekranı yok, seed'den gelir |
| `gorev` | ~6 aylık geçmiş | Bozukluk profillerine göre dağıtılır |
| `gorev_olayi` | Her durum geçişi için bir satır | Zaman çizelgesi buradan doğar |
| `gorev_kriteri` | Görev başına 2–4 | En az biri `zorunlu=true` |

Görev başlıkları gerçek operasyona benzemeli: "2025 Güz dönemi atölye envanter bildirimi",
"Yeni dönem başvuru duyurusunun il sosyal medya hesaplarından paylaşımı". "Test görevi 1" yazma.

## Zaman tutarlılığı

Bu, seed'de en sık kırılan şeydir ve zaman çizelgesini anlamsızlaştırır:

- `gorev_olayi.zaman` kronolojik artar; `bekliyor → devam_ediyor → tamamlandi` sırası bozulmaz
- Hiçbir olay görevin oluşturulma anından önce olamaz
- `tamamlandi` olayı `termin`'den önce **veya** sonra olabilir — bozukluk profili bunu belirler
- Altı aylık pencere **bugüne göre** hesaplanır, sabit tarih gömülmez. Demo bir hafta sonra
  yapılırsa veri eskimiş görünmemeli

## Idempotent olmalı

`make seed` tekrar tekrar çalışabilmeli. Demo öncesi tazeleme buna dayanıyor. Ya önce temizler
ya da `ON CONFLICT DO NOTHING` kullanır — ikinci kez çalıştırıldığında veri ikiye katlanmaz.

## Açık görev bırak

Seed yalnızca geçmiş üretmez. Demo anında **açık** görevler gerekir:

- Termini geçmiş ama henüz taranmamış birkaç görev → 6.1 canlı gösterilebilsin
- Termini T-3 ve T-1'de olan görevler → 6.2 ve bildirim akışı
- Henüz gecikmemiş ama riskli görevler → 6.4'ün ana gösterisi
- Zorunlu kriteri işaretlenmemiş, kapatılmaya hazır bir görev → 5.4 kalite kapısı

Bunlar olmadan `/madde-kontrol` madde 6'yı doğrulayamaz.

## Yasak

- Gerçek kişi verisi, gerçek e-posta, gerçek telefon
- Sabit tarih gömmek (`2026-01-01` gibi)
- Bozukluk profillerini atlayıp "temiz" veri üretmek
- Durum makinesini gevşetmek. Profil 3 (açıklamasız kapatılan) seed'de doğrudan veritabanına
  yazılır; bu seed'e özgü bir kaçamaktır, `api/app/domain/` kodunu gevşetme gerekçesi değildir
