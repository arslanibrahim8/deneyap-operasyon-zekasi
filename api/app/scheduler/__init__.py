"""Zamanlanmis isler — madde 6.

  - Termini gecen gorevleri otomatik Gecikti'ye dusurur (kriter 6.1).
    Bu gecisi YALNIZCA burasi yapabilir; kullanici istegiyle gecikti yazilamaz.
  - Yaklasan terminleri isaretler: T-3 ve T-1 (kriter 6.2)
  - Ilgili kullaniciya uygulama ici bildirim uretir (kriter 6.3)
  - Risk skorlarini yeniden hesaplar (kriter 6.4)

Demo icin elle tetikleme:  make tarama   (python -m app.scheduler --bir-kez)
Siklik .env icindeki TARAMA_SIKLIGI_DAKIKA degerinden okunur.
"""
