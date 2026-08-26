---
description: Altı zorunlu maddenin 20 kabul kriterini çalıştırarak denetler ve X/6 raporu üretir.
argument-hint: "[madde no, boş = hepsi]"
allowed-tools: Bash, Read, Grep, Glob, Agent(madde-denetcisi)
---

# Madde kontrolü

Mevcut durum: `!`git log -1 --format='%h %s' 2>/dev/null || echo "commit yok"``

## Yap

1. Servislerin ayakta olduğunu doğrula. Değilse **denetimi başlatma**, `make up` gerektiğini söyle.

2. `madde-denetcisi` ajanını çalıştır. Görevi:
   > `.claude/skills/madde-dogrulama/kabul-kriterleri.md` dosyasındaki 20 kriteri
   > çalıştırarak doğrula ve oradaki biçimde X/6 raporu üret.
   > $ARGUMENTS verilmişse yalnızca o maddeyi denetle.

3. Ajanın raporunu kullanıcıya olduğu gibi göster.

4. Özet satırını duruma yaz — oturum açılış hook'u bunu okuyor:
   ```
   echo "MADDE: X/6" > .claude/durum/son-madde-raporu.txt
   date >> .claude/durum/son-madde-raporu.txt
   ```
   Ardından düşen kriterleri de aynı dosyaya ekle.

## Kurallar

- Denetim **onarım değildir.** Düşen kriteri düzeltmek için kod değiştirme; raporla ve dur.
  Kullanıcı düzeltmek isterse ayrı iş olarak ele alınır.
- Bir madde, kriterlerinin tamamı geçmedikçe ✅ almaz.
- Servis ayakta değilken kod okuyarak "geçti" deme. "Test edilemedi" de.
