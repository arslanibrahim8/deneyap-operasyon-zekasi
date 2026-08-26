"""Domain ve veritabani orkestrasyonu; transaction siniri buradadir.

Onemli: her durum gecisi ve onun gorev_olayi kaydi AYNI transaction'da yazilir.
Biri yazilip digeri yazilmazsa denetim izi yalan soyler.

Buraya ne girer: gorev servisi, bildirim servisi, seed, belge alim hatti.
"""
