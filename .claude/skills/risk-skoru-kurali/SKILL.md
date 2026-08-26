---
description: Kural tabanlı risk skoru motoruna yeni kural ekleme veya mevcut kuralı değiştirme biçimi. Her kural bir gerekçe cümlesi parçası üretmek zorundadır. Risk skoru davranışı değiştirilirken, eşik ayarlanırken veya gerekçe metni eksik/anlamsız çıktığında kullanılır.
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
---

# Risk skoru kuralı ekleme

Risk skoru **kural tabanlıdır** ve çıktısı **öneridir**. Nihai karar koordinatördedir; koordinatör
skoru görmezden gelebilir ve bu kararı loglanır.

Skorun tek savunması gerekçesidir. "Neden bu görev riskli?" sorusuna okunabilir bir Türkçe cümleyle
cevap veremiyorsak skor kara kutudur ve kabul edilmez.

Kod yeri: `api/app/domain/risk/` — TDD zorunlu alan (c).

## Değişmez sözleşme

> **Her kural, puan üretiyorsa bir gerekçe cümlesi parçası üretmek ZORUNDADIR.**
> Gerekçe üretmeyen kural motora kaydedilmez ve testten geçmez.

```python
@dataclass(frozen=True)
class KuralSonucu:
    puan: int            # bu kuralın skora katkısı; 0 = kural tetiklenmedi
    gerekce: str | None  # cümle parçası. puan > 0 ise None OLAMAZ
```

Motor, tetiklenen kuralların parçalarını birleştirir:

```
"Bu görev riskli çünkü bu ilin son altı aydaki görevlerinin %60'ı geç tamamlandı,
 sorumlunun 14 açık görevi var ve termine 3 gün kala hâlâ başlanmadı."
```

## Gerekçe parçası nasıl yazılır

| Kural | Parça |
|---|---|
| ✅ İyi | `"bu ilin son altı aydaki görevlerinin %60'ı geç tamamlandı"` |
| ✅ İyi | `"sorumlunun 14 açık görevi var"` |
| ❌ Kötü | `"gecikme_orani=0.6"` — kod parçası, cümle değil |
| ❌ Kötü | `"yüksek risk"` — neden söylemiyor |
| ❌ Kötü | `"skor: 35"` — sayı gerekçe değildir |

Kurallar:
- Küçük harfle başlar, nokta ile bitmez — motor cümleye yerleştirir
- **Sayı içerir.** Ölçtüğün şeyi söyle: kaç gün, kaç görev, yüzde kaç
- Türkçe, tam ifade, kısaltma yok
- Suçlayıcı değil betimleyici: "sorumlu yavaş" değil, "sorumlunun 14 açık görevi var"

## Yeni kural ekleme sırası

**1 · Önce test.** TDD zorunlu alan.

`api/tests/birim/test_risk_skoru.py` içine, her kural için en az üç test:

```python
def test_<kural>_tetiklenir_ve_gerekce_uretir():
    sonuc = kural_x(girdi_riskli)
    assert sonuc.puan > 0
    assert sonuc.gerekce is not None        # sözleşme
    assert any(k.isdigit() for k in sonuc.gerekce)  # sayı içerir

def test_<kural>_tetiklenmez():
    assert kural_x(girdi_temiz).puan == 0

def test_<kural>_sinirda():
    ...  # eşiğin tam üstü ve tam altı
```

**2 · Kuralı yaz.** `api/app/domain/risk/kurallar.py`. Saf fonksiyon: DB, HTTP, `datetime.now()`
yok. Şimdiki zaman **parametre olarak** geçilir — yoksa test tekrarlanabilir olmaz.

**3 · Kaydet.** Kural listesine ekle. Motor kayıtlı kuralları sırayla çalıştırır; kayıt sırası
gerekçe cümlesindeki sırayı belirler, önemliden az önemliye.

**4 · Eşik.** Riskli sayılma eşiği `.env` üzerinden okunur, koda gömülmez.

**5 · Geriye dönük test.** Altı aylık sentetik geçmişte koştur:
```
make test-hizli
```
Hedef: gecikmeden ortalama **≥3 gün önce** uyarı, precision **≥0.7**. Yeni kural precision'ı
düşürüyorsa kural yanlıştır, eşik değil.

## Mevcut kural ailesi

| Kural | Neye bakar | Hangi bozukluk profilini yakalar |
|---|---|---|
| `gecmis_gecikme` | Birimin geçmiş gecikme oranı | 1 · kronik geciken il |
| `sorumlu_yuku` | Sorumlunun eşzamanlı açık görev sayısı | 2 · aşırı yüklenmiş sorumlu |
| `durum_hareketsizligi` | Termine kalan süre × hâlâ `bekliyor` olması | 4 · son anda tamamlanan |
| `oncelik` | `kritik`/`yuksek` öncelik ağırlığı | — |

Profil karşılıkları: `.claude/skills/sentetik-veri/bozukluk-profilleri.md`

## Yasak

- **Gerekçesiz puan.** `puan > 0, gerekce is None` → sözleşme ihlali, test kırılır
- **Modele skor hesaplatmak.** Bu katman kural motorudur. Model üç yerde kullanılır, burası
  onlardan biri değil — "kural işini kurala, yorum işini modele" ayrımının kanıtı bu dosyadır
- Kuralın içinde `datetime.now()` çağırmak
- Skoru gecikmiş görevlere de uygulamak. Skor **henüz gecikmemiş** görevler içindir; gecikmiş
  görev zaten `gecikti` durumundadır ve tahmine ihtiyacı yoktur (kriter 6.4)
- Eşiği kodda sabitlemek
