# Bozukluk profilleri

Kusursuz veriyle yapılan demo inandırıcı olmuyor. Hatayı bilinçli enjekte etmek, sistemin
gerçekten çalıştığını gösteren tek yol. Risk skorunun geriye dönük testi de bu profillere dayanır.

Seed **altı aylık** geçmiş üretir. Aşağıdaki dört bozukluk bu geçmişe kasten yerleştirilir.
Profillerin il ve sorumlu eşleşmeleri sabittir — demo anlatısı bunlara isim veriyor.

---

## 1 · Kronik geciken il

**Kim:** Tek bir il birimi, altı ay boyunca tutarlı biçimde geç.
**Nasıl:** Bu ilin görevlerinin **yaklaşık %60'ı** termini geçtikten sonra tamamlanır; ortalama
gecikme 4–9 gün. Kalan %40 termine yakın (T-1, T+0) kapanır. Hiçbiri erken kapanmaz.
**Neden var:** Risk skorunun "geçmiş gecikme oranı" kuralının tetiklenebilmesi için. Bu il, henüz
gecikmemiş yeni bir görevde bile yüksek skor almalı — erken uyarı iddiasının kanıtı budur.
**Demoda:** Koordinatör panosunda en üstte, gerekçesi "bu ilin son altı aydaki görevlerinin
%60'ı geç tamamlandı" cümlesiyle.

## 2 · Aşırı yüklenmiş sorumlu

**Kim:** Tek bir `il_sorumlusu`, aynı anda açık görev sayısı akranlarının 3–4 katı.
**Nasıl:** Bu kullanıcıda eşzamanlı `bekliyor` + `devam_ediyor` görev sayısı **12–15**; diğer
sorumlularda 3–4. Yükün yarısı aynı iki haftaya sıkışmış terminler taşır.
**Neden var:** Risk skorunun "sorumlu iş yükü" kuralı için. Gecikme geçmişi temiz olan bir
sorumlunun bile yük yüzünden riskli çıkabilmesi, skorun tek boyutlu olmadığını gösterir.
**Demoda:** Gerekçe cümlesi iş yükünü sayıyla söyler: "sorumlunun 14 açık görevi var".

## 3 · Açıklamasız kapatılmış görev

**Kim:** Dağınık — birden fazla il, birden fazla sorumlu, toplam **15–20 görev**.
**Nasıl:** `tamamlandi` durumunda ama `gorev_olayi.aciklama` alanı tek kelimelik ("ok", "yapıldı",
"tamam") veya zorunlu `gorev_kriteri` satırları `karsilandi=false` bırakılmış.
**Neden var:** Kapanış kalite kapısının (kriter 5.4) **ne engellediğini** göstermek için. Bunlar
kalite kapısı devreye girmeden önce kapanmış eski kayıtlardır; içerik boşluğu raporunun ham maddesi.
**Dikkat:** Bu kayıtlar seed tarafından **doğrudan veritabanına** yazılır. Durum makinesinden
geçirilerek üretilemezler — makine zaten reddeder. Seed'de bu bilinçli bir kaçamaktır ve
`api/app/domain/` kodunu gevşetmek için gerekçe değildir.

## 4 · Son anda tamamlanan

**Kim:** Görevlerin genelinde yayılmış bir desen, toplamın **yaklaşık %25'i**.
**Nasıl:** `devam_ediyor` durumuna termin gününde veya bir gün önce geçilmiş, aynı gün
`tamamlandi` olmuş. Yani görev termine kadar `bekliyor`da beklemiş.
**Neden var:** Risk skorunun "durum hareketsizliği" kuralı için — termine üç gün kala hâlâ
`bekliyor` olan görev, geçmişi temiz olsa bile risklidir.
**Demoda:** "Gecikmeyi olduktan sonra değil, olmadan önce görüyor" cümlesinin dayanağı.

---

## Sağlıklı taban

Yukarıdaki dördü **azınlıktır.** Verinin geri kalanı normal görünmeli: terminden birkaç gün önce
kapanan, açıklaması dolu, kriterleri işaretli görevler. Her şey bozuksa risk skoru ayırt edici
olmaz ve pano baştan sona kırmızı görünür — bu da inandırıcılığı bozar.

Hedef dağılım: sağlıklı **%55–65**, son anda tamamlanan %25, açıklamasız kapanan %5, kronik
geciken ilin katkısı geri kalan.

## Doğrulama

Seed sonrası bu dört profil ölçülebilir olmalı:

```sql
-- 1: kronik geciken il
SELECT b.il, count(*) FILTER (WHERE g.durum='tamamlandi' AND o.zaman > g.termin)::float
       / nullif(count(*),0) AS gec_orani
FROM gorev g JOIN birim b ON b.id=g.birim_id
JOIN gorev_olayi o ON o.gorev_id=g.id AND o.yeni_durum='tamamlandi'
GROUP BY b.il ORDER BY gec_orani DESC LIMIT 3;

-- 2: asiri yuklu sorumlu
SELECT sorumlu_id, count(*) FROM gorev
WHERE durum IN ('bekliyor','devam_ediyor') GROUP BY 1 ORDER BY 2 DESC LIMIT 5;

-- 3: aciklamasiz kapatilan
SELECT count(*) FROM gorev g JOIN gorev_kriteri k ON k.gorev_id=g.id
WHERE g.durum='tamamlandi' AND k.zorunlu AND NOT k.karsilandi;
```

Birinci sorgu tek bir ili açık ara önde göstermiyorsa profil 1 tutmamıştır; seed parametresi
düzeltilir. Bu sorgular `/demo-provasi` kontrol listesinde de koşar.
