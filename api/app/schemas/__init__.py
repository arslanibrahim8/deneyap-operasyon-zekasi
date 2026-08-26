"""Pydantic istek/yanit semalari.

Liste donduren her sema sayfalama zarfini kullanir: {veriler, sayfa, boyut, toplam}.
Ciplak dizi donen endpoint yoktur.

Kapi 1'de DONDURULAN iki sema burada tanimlidir ve alan adlari degismez:
  Asistan yaniti : {metin, guven, atiflar[{belge, madde, sayfa}], durum}
  Gorev taslagi  : {baslik, aciklama, iller[], oncelik, onerilen_termin, kriterler[]}

Ayrinti: .claude/rules/20-api-sozlesmesi.md
"""
