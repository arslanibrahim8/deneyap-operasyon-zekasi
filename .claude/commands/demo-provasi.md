---
description: Demo öncesi kontrol listesini uygular — seed tazeleme, zamanlanmış işi tetikleme, rol görünürlük testi, boş/hata durumları, offline yedek.
allowed-tools: Bash, Read, Grep, Glob
---

# Demo provası

`.claude/skills/demo-hazirlik/SKILL.md` içindeki sekiz adımlı kontrol listesini uygula.
Skill'i **oku**, adımları ezberden üretme.

Sıra bağlayıcıdır. Her adımın çıktısını göster; "yapıldı" demek yetmez.

Kullanıcının elle yapması gereken adımlarda (tarayıcıda boş/hata ekranını gözle görmek, video
kaydı almak) dur ve ne yapması gerektiğini tek satırda söyle, onay bekle.

## Bitirirken

Skill'in 8. adımındaki son kontrol listesini işaretlenmiş hâlde göster:

```
[ ] /madde-kontrol -> 6/6
[ ] make test yeşil
[ ] Beş ekran açılıyor, konsol hatası yok
[ ] Dört metrik kartı gerçek sayı gösteriyor
[ ] Video yedeği alındı ve oynatılarak kontrol edildi
[ ] Kod donduruldu
```

Son madde ihlal edilirse önceki beşinin hepsi geçersizdir — bunu söylemekten çekinme.
