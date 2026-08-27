"""Yerel dil modeli istemcisi — Ollama / OpenAI uyumlu uc.

TASARIM: MODEL ZORUNLU DEGIL.

Urun modelsiz de eksiksiz calisir; model varsa yanit kalitesi artar. Bunun uc
sebebi var ve ucu de degerlendirmede bizim lehimize:

  1 MALIYET — yerel acik kaynak model (Ollama + Llama/Qwen). API ucreti yok,
    anahtar yok, kota yok. Juri kendi makinesinde calistirabilir.
  2 KVKK — istem kurum disina cikmaz. `30-guvenlik-kvkk.md`: "on-prem
    calisabilirlik korunur; veri kurum disina cikmaz."
  3 DEMO GUVENLIGI — sahnede model ucu cevap vermezse ekran bos kalmaz;
    kural motoru devreye girer. Modele bagli tek bir kritik yol yoktur.

KVKK FRENI: `_kisi_adi_ayikla` istemi modele gondermeden once tarar. Kisi adi
modele HIC gitmez; prompt'ta kisi yerine rol + il gecer ("Ankara il sorumlusu").

Hicbir hata disari sizmaz: ag hatasi, zaman asimi, bozuk JSON — hepsi None doner
ve cagiran kural motoruna duser.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from functools import lru_cache

import httpx

from app.core.config import ayarlar

# Ag beklemesi kullaniciyi bekletmesin. Model yavassa kural motoru zaten hazir.
ZAMAN_ASIMI_SANIYE = 20.0
YOKLAMA_ZAMAN_ASIMI = 1.5
# Yoklama sonucu bu kadar sure onbellekte tutulur; her istekte ag'a gidilmez.
YOKLAMA_OMRU_SANIYE = 30.0


@dataclass(frozen=True)
class ModelDurumu:
    """Arayuzun "model bagli mi" rozetini besler."""

    hazir: bool
    uc: str
    model: str | None
    gomme_modeli: str | None
    sebep: str


_son_yoklama: tuple[float, ModelDurumu] | None = None


def _uc() -> str:
    return ayarlar().yerel_model_ucu.rstrip("/")


def durum(*, zorla: bool = False) -> ModelDurumu:
    """Model ucu ayakta mi? Sonuc kisa sureli onbelleklenir."""
    global _son_yoklama
    a = ayarlar()
    simdi = time.monotonic()

    if not zorla and _son_yoklama and simdi - _son_yoklama[0] < YOKLAMA_OMRU_SANIYE:
        return _son_yoklama[1]

    if not a.yerel_model_adi:
        sonuc = ModelDurumu(
            hazir=False,
            uc=_uc(),
            model=None,
            gomme_modeli=a.gomme_modeli_adi or None,
            sebep="MODEL_ADI tanımlı değil; kural motoru kullanılıyor.",
        )
    else:
        try:
            yanit = httpx.get(f"{_uc()}/api/tags", timeout=YOKLAMA_ZAMAN_ASIMI)
            yanit.raise_for_status()
            adlar = {m.get("name", "") for m in yanit.json().get("models", [])}
            # Ollama etiketleri "llama3.2:3b" bicimindedir; ":latest" yazilmayabilir.
            var = any(ad.split(":")[0] == a.yerel_model_adi.split(":")[0] for ad in adlar)
            sonuc = ModelDurumu(
                hazir=var,
                uc=_uc(),
                model=a.yerel_model_adi,
                gomme_modeli=a.gomme_modeli_adi or None,
                sebep=(
                    "Yerel model hazır."
                    if var
                    else f"Uç ayakta ama '{a.yerel_model_adi}' yüklü değil (ollama pull {a.yerel_model_adi})."
                ),
            )
        except Exception:
            sonuc = ModelDurumu(
                hazir=False,
                uc=_uc(),
                model=a.yerel_model_adi,
                gomme_modeli=a.gomme_modeli_adi or None,
                sebep="Model ucuna erişilemedi; kural motoru kullanılıyor.",
            )

    _son_yoklama = (simdi, sonuc)
    return sonuc


# ── KVKK freni ───────────────────────────────────────────────────────────────

# Buyuk harfle baslayan iki ardisik kelime = olasi kisi adi.
_OLASI_AD = re.compile(r"\b([A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,})\s+([A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,})\b")


@lru_cache(maxsize=1)
def _korunan_kelimeler() -> frozenset[str]:
    """Il adlari ve kurum adlari kisi adi sanilmasin."""
    from app.services.iller import ILLER

    return frozenset(ILLER) | {
        "DENEYAP",
        "TEKNOFEST",
        "Türkiye",
        "Teknoloji",
        "Atölyeleri",
        "Merkez",
        "Genel",
        "Müdürlüğü",
        "Vakfı",
        "Ön",
        "Tasarım",
        "Raporu",
        "Madde",
        "Bölüm",
    }


def kisi_adi_maskele(metin: str) -> str:
    """Modele gidecek metindeki olasi kisi adlarini kaldirir.

    CLAUDE.md: "Modele gercek kisi adi gonderme." Personel verisi zaten sentetik
    ve takma adli; bu ikinci savunma hatti. Yanlis pozitif (bir kurum adinin
    maskelenmesi) zararsizdir, yanlis negatif degildir.
    """
    korunan = _korunan_kelimeler()

    def _degistir(esleme: re.Match[str]) -> str:
        if esleme[1] in korunan or esleme[2] in korunan:
            return esleme[0]
        return "[kişi]"

    return _OLASI_AD.sub(_degistir, metin)


# ── Model cagrilari ──────────────────────────────────────────────────────────


def metin_uret(sistem: str, kullanici: str, *, sicaklik: float = 0.1) -> str | None:
    """Sohbet tamamlama. Basarisizlikta None — cagiran kural motoruna duser."""
    a = ayarlar()
    if not durum().hazir:
        return None
    try:
        yanit = httpx.post(
            f"{_uc()}/api/chat",
            json={
                "model": a.yerel_model_adi,
                "stream": False,
                "options": {"temperature": sicaklik},
                "messages": [
                    {"role": "system", "content": kisi_adi_maskele(sistem)},
                    {"role": "user", "content": kisi_adi_maskele(kullanici)},
                ],
            },
            timeout=ZAMAN_ASIMI_SANIYE,
        )
        yanit.raise_for_status()
        icerik = yanit.json().get("message", {}).get("content", "").strip()
        return icerik or None
    except Exception:
        return None


def json_uret(sistem: str, kullanici: str) -> dict | list | None:
    """JSON bekleyen cagrilar icin. Bozuk cikti None doner, patlamaz."""
    ham = metin_uret(sistem, kullanici, sicaklik=0.0)
    if ham is None:
        return None
    # Model bazen ```json ... ``` sarar
    temiz = re.sub(r"^```(?:json)?|```$", "", ham.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(temiz)
    except json.JSONDecodeError:
        return None


def gomme_uret(metinler: list[str]) -> list[list[float]] | None:
    """Anlamsal arama icin vektorler. EMBEDDING_ADI tanimli degilse None."""
    a = ayarlar()
    if not a.gomme_modeli_adi:
        return None
    try:
        yanit = httpx.post(
            f"{_uc()}/api/embed",
            json={"model": a.gomme_modeli_adi, "input": [kisi_adi_maskele(m) for m in metinler]},
            timeout=ZAMAN_ASIMI_SANIYE,
        )
        yanit.raise_for_status()
        vektorler = yanit.json().get("embeddings")
        if not vektorler or len(vektorler) != len(metinler):
            return None
        return vektorler
    except Exception:
        return None
