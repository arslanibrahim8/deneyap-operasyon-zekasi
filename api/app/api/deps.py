"""Kimlik, rol ve kapsam dependency'leri.

Her route IKI bagimsiz dependency alir; biri digerinin yerine gecmez:

    rol_gerekli("merkez_operasyon", "koordinator")  -> 403 yetki_yok    (matristeki ❌)
    kapsam_dogrula(...)                             -> 403 kapsam_disi  (matristeki 🔒)

Kapsam jetondan turetilir, istekten degil. Istekteki birim_id bir DARALTMADIR;
kapsami genisletemez. Kapsam kontrolu sorgunun WHERE'ine girer — tum kayitlari
cekip Python'da elemek yasaktir.

Baglayici referans: .claude/rules/30-guvenlik-kvkk.md (RBAC matrisi)
"""
