# DENEYAP Operasyon Zekâsı

**Tez: Görevi takip etmez, görevin yapılmasını sağlar.** Kurumsal hafızayı operasyonun içine gömer.

T3 Vakfı Bursiyer Yapay Zekâ Creathonu · Problem 1. 81 ildeki DENEYAP il sorumlularına verilen
görevler merkezden izlenir, termin riski gecikmeden ÖNCE görünür olur. Üzerine, doğrulanmış
kurumsal belgelerden kaynak göstererek yanıt veren asistan katmanı biner.

Eklenen her özellik bu teze hizmet ediyorsa doğru yoldayız; etmiyorsa `docs/iyi-olurdu.md`'ye gider.

## Altı zorunlu madde

Değerlendirme eleme mantığında: **bir madde eksikse ekip sonraki aşamaya geçemez.**
Altısını orta seviyede yapmak, beşini mükemmel yapıp birini atlamaktan iyidir.

1. Rol bazlı giriş ve sorumluluk alanı
2. Kullanıcı rolü ve sorumlu olduğu il/birim tanımı; yalnızca ilgili görevleri görür
3. Merkezi görev oluşturma ve atama (başlık, açıklama, sorumlu, il, öncelik, termin)
4. Durum ve ilerleme takibi
5. Bekliyor/Devam Ediyor/Tamamlandı/Gecikti durumları + açıklama
6. Termin uyarıları ve bildirimler (yaklaşan ve geçen terminler otomatik işaretlenir)

20 kabul kriteri: `.claude/skills/madde-dogrulama/kabul-kriterleri.md` · Denetim: `/madde-kontrol`

## Enum'lar — bu değerler değişmez

| Alan | Değerler |
|---|---|
| `kullanici.rol` | `merkez_operasyon` `il_sorumlusu` `koordinator` `bilgi_yoneticisi` `yetkili_yonetici` |
| `gorev.durum` | `bekliyor` `devam_ediyor` `tamamlandi` `gecikti` |
| `gorev.oncelik` | `dusuk` `orta` `yuksek` `kritik` |
| `gorev.kaynak` | `manuel` `genelge` `import` |
| `baglam.tur` | `program` `yarisma` |
| `yanit.durum` | `yanitlandi` `devredildi` |

## Durum makinesi — TDD zorunlu

```
bekliyor      → devam_ediyor   (açıklama zorunlu)
devam_ediyor  → tamamlandi     (açıklama zorunlu + zorunlu kriterlerin tamamı karşılandı)
gecikti       → devam_ediyor   (açıklama zorunlu)
gecikti       → tamamlandi     (açıklama zorunlu + zorunlu kriterlerin tamamı karşılandı)
{bekliyor, devam_ediyor} → gecikti   (YALNIZCA zamanlanmış iş; kullanıcı bu geçişi yapamaz)
tamamlandi    → ∅              (terminal; geri dönüş yok)
```

Listelenmeyen her geçiş reddedilir. `bekliyor → tamamlandi` yoktur.

## Yapay zekâ tam olarak üç yerde — her birinin freni var

Dokuz katmanın altısı kasten kural motoru. Model yalnızca şurada:

| Nerede | Ne yapar | Freni |
|---|---|---|
| Görev üretimi | Genelge metninden görev taslakları | **Taslak.** Merkez tabloda düzeltip onaylamadan kaydedilmez |
| Prosedür asistanı | Kaynaklı yanıt | Her iddiaya atıf; güven eşiği altı → yanıt yok, koordinatöre devir |
| Risk skoru | Gecikme öngörüsü | **Öneri.** Gerekçe cümlesi zorunlu; nihai karar koordinatörde, kararı loglanır |

AI kullanmayan katmanlar: alım/birleştirme, görev çekirdeği, kaynak havuzu (sürüm+geçerlilik),
denetim izi. Bunlara model sokma.

**Model zorunlu değil.** `MODEL_ADI` boşsa ürün kural motoruyla çalışır; bağlıysa yerel Ollama
(sıfır maliyet, veri kurum dışına çıkmaz). Model çıktısı kaynakla **mekanik** karşılaştırılır:
kaçak sayı veya düşük dayanak oranı çıktıyı reddettirir. Model iyileştirebilir, bozamaz.
Eşik tahminle değil ölçümle seçilir — `make olcum`. Madde 05: `docs/yapay-zeka-kullanimi.md`.

## YASAKLAR

- **Altı zorunlu madde dışına özellik ekleme.** Fikir varsa `docs/iyi-olurdu.md`'ye `ÖNERİ:`
  başlığıyla yaz, uygulama. Kapsam dışına çıkan iş projeyi riske atar.
- **Yetki kontrolünü yalnızca arayüzde yapma.** Menüde gizlemek yetmez; backend'de reddedilmeli.
  Jüri URL ile başka ilin ekranına gitmeyi deneyecek — 403 dönmeli.
- **Gerekçesiz risk skoru üretme.** Kara kutu skor kabul edilmez; her skor okunabilir bir
  gerekçe cümlesiyle birlikte döner.
- **Denetim kaydını (`gorev_olayi`) silme veya güncelleme.** Yalnızca append.
- **Modele gerçek kişi adı gönderme.** Personel verisi sentetik ve takma adlı; isim modele gitmez.
- **Migration'ı elle düzenleme.** Alembic üzerinden üret: `make revision m="..."`.

## Yığın ve komutlar

Python 3.11 · FastAPI · SQLAlchemy 2.0 · Alembic · PostgreSQL 16 + pgvector · React + Vite +
TypeScript + shadcn/ui · Docker Compose. Paket yöneticisi `uv`, formatter/linter `ruff`, test `pytest`.

```
make up          # db + api + scheduler + web ayağa kalkar
make seed        # sentetik veri (kasten bozukluk enjekte edilmiş)
make test-hizli  # üç TDD alanının birim testleri — commit öncesi hook bunu koşar
make test        # tüm test paketi
make revision m="aciklama"   # Alembic migration üret
make format lint # ruff / prettier
```

## TDD nerede zorunlu

Ürünün doğruluk iddiasının dayanağı olan üç alan testsiz yazılmaz — önce test:
**(a)** durum makinesi geçiş kuralları · **(b)** rol ve il/birim yetki kontrolü ·
**(c)** risk skoru hesabı ve gerekçe üretimi. Hepsi `api/app/domain/` içinde, testleri
`api/tests/birim/`. Basit CRUD, şema tanımı ve yapıştırma kodunda tam TDD döngüsü yok; smoke test
yeterli (`api/tests/duman/`). 48 saatimiz var.

## Adlandırma

Teknik modül ve dizin adları İngilizce (`models/`, `screens/`, `services/`), alan terimleri ve
**veritabanı alan adları Türkçe** (`gorev.py`, `GorevDetayi.tsx`, `sorumlu_id`, `termin`).

## Uzun referanslar

Ayrıntı buraya değil, `.claude/rules/` altına yazılır:

- `.claude/rules/00-kapsam-kilidi.md` — V0/V1/V2, kesme hattı sırası, Kapı 1 / Kapı 2
- `.claude/rules/10-veri-modeli.md` — 15 tablo, ilişkiler, indeksler
- `.claude/rules/20-api-sozlesmesi.md` — endpoint listesi, hata kodları, sayfalama
- `.claude/rules/30-guvenlik-kvkk.md` — RBAC matrisi, satır seviyesi kısıtlar, maskeleme
- `.claude/rules/40-kod-standardi.md` — isimlendirme, tipler, test yapısı, commit formatı

Jüriye gidecek belgeler: `docs/yapay-zeka-kullanimi.md` (madde 05) ·
`docs/is-modeli-kanvasi.md` · `docs/iyi-olurdu.md`

Skill'ler: `/madde-kontrol` `/kapi-1` `/kapi-2` `/demo-provasi`

<!-- Aşağıdaki blok GitNexus tarafından otomatik yazılır. İçine elle yazma; üzerine yazılır. -->
<!-- gitnexus:start -->
<!-- gitnexus:end -->
