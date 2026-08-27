"""Ortam degiskenlerinden okunan ayarlar.

Esikler (RISK_ESIGI, ASISTAN_GUVEN_ESIGI, YAKLASAN_TERMIN_GUNLERI) koda GOMULMEZ,
buradan okunur. .env.example icindeki her deger burada bir alan olarak tanimlidir.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    # Veritabani
    database_url: str = Field(alias="DATABASE_URL")

    # Kimlik
    jwt_gizli_anahtar: str = Field(alias="JWT_GIZLI_ANAHTAR")
    jwt_sure_dakika: int = Field(default=480, alias="JWT_SURE_DAKIKA")
    api_ortam: str = Field(default="gelistirme", alias="API_ORTAM")

    # Termin taramasi ve bildirim (madde 6)
    tarama_sikligi_dakika: int = Field(default=15, alias="TARAMA_SIKLIGI_DAKIKA")
    # Ham string olarak okunur: pydantic-settings list[int] alanini env'den once
    # JSON olarak cozmeye calisir ve "3,1" gibi bir deger patlar.
    yaklasan_termin_gunleri_ham: str = Field(default="3,1", alias="YAKLASAN_TERMIN_GUNLERI")

    # Risk skoru
    risk_esigi: int = Field(default=40, alias="RISK_ESIGI")
    risk_gecmis_pencere_gun: int = Field(default=180, alias="RISK_GECMIS_PENCERE_GUN")
    risk_yuk_esigi: int = Field(default=8, alias="RISK_YUK_ESIGI")

    # Yerel dil modeli — ZORUNLU DEGIL. Bos birakilirsa urun kural motoruyla
    # eksiksiz calisir. Alan adlarinda "model_" oneki KULLANILMAZ: pydantic o
    # ad alanini kendine ayirmis (model_config, model_dump...) ve cakisir.
    yerel_model_ucu: str = Field(
        default="http://host.docker.internal:11434", alias="MODEL_UCU"
    )
    yerel_model_adi: str = Field(default="", alias="MODEL_ADI")
    gomme_ucu: str = Field(default="http://host.docker.internal:11434", alias="EMBEDDING_UCU")
    gomme_modeli_adi: str = Field(default="", alias="EMBEDDING_ADI")

    # Asistan — esik tahminle degil OLCUMLE secildi (`make olcum`).
    # 0.55 diz noktasi: 0.60'a cikmak kaynak isabetinden 7 puan goturuyor ama
    # uydurma oranini hic dusurmuyor. 0.45 isabeti %87'ye cikarir, uydurmayi
    # %15'e yukseltir — bu urunde yanlis cevap, cevapsizliktan pahali.
    asistan_guven_esigi: float = Field(default=0.55, alias="ASISTAN_GUVEN_ESIGI")
    getirme_parca_sayisi: int = Field(default=6, alias="GETIRME_PARCA_SAYISI")
    embedding_boyutu: int = Field(default=1024, alias="EMBEDDING_BOYUTU")

    # Sentetik veri
    seed_gecmis_ay: int = Field(default=6, alias="SEED_GECMIS_AY")
    seed_tohum: int = Field(default=42, alias="SEED_TOHUM")
    seed_demo_parola: str = Field(default="demo1234", alias="SEED_DEMO_PAROLA")

    @property
    def yaklasan_termin_gunleri(self) -> list[int]:
        """'3,1' -> [3, 1]. T-3 ve T-1 isaretlemesi bunu kullanir (kriter 6.2)."""
        return [int(p.strip()) for p in self.yaklasan_termin_gunleri_ham.split(",") if p.strip()]


@lru_cache
def ayarlar() -> Ayarlar:
    return Ayarlar()  # type: ignore[call-arg]
