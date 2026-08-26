# DENEYAP Operasyon Zekâsı

> **Görevi takip etmez, görevin yapılmasını sağlar.** Kurumsal hafızayı operasyonun içine gömer.

T3 Vakfı Bursiyer Yapay Zekâ Creathonu · Problem 1 — Görev Takip ve Operasyon Sistemi.
81 ildeki DENEYAP il sorumlularına verilen görevler merkezden izlenir, termin riski gecikmeden
**önce** görünür olur. Üzerine, doğrulanmış kurumsal belgelerden kaynak göstererek yanıt veren
bir asistan katmanı biner.

---

## 5 dakikada ayağa kaldırma

**Gerekenler:** Docker Desktop · Python 3.11 · Node 20 · [uv](https://docs.astral.sh/uv/) · `jq`
`brew install uv jq` (macOS)

```bash
git clone <depo-adresi> && cd Creathon-T3

make kurulum       # .env üretir, python + node bağımlılıklarını kurar
# .env içindeki JWT_GIZLI_ANAHTAR değerini değiştir:
#   python -c "import secrets; print(secrets.token_urlsafe(48))"

make up            # db + api + scheduler + web
make migrate       # şemayı uygula
make seed          # sentetik veri (kasten bozukluk enjekte edilmiş)
```

| Ne | Nerede |
|---|---|
| API | http://localhost:18000 |
| API dokümanı | http://localhost:18000/docs |
| Sağlık ucu | http://localhost:18000/saglik |
| Arayüz | http://localhost:15173 |
| Veritabanı | `localhost:15432` (`.env` içindeki kullanıcı/parola) |

Portlar `.env` içinden değiştirilebilir (`API_PORT`, `WEB_PORT`, `POSTGRES_PORT`).
Varsayılanlar 8000/5173/5432 gibi kalabalık portlardan kasten uzak seçildi; `make up`
başlamadan önce çakışmayı denetler ve portu kimin tuttuğunu söyler.

Sorun çıkarsa: `make loglar` · Sıfırdan başla: `make temiz && make up`

**Arayüz API'yi beklemez.** `.env` içinde `VITE_MOCK=1` iken mock sunucu (MSW) devreye girer ve
beş ekran sahte veriyle çalışır. Gerçek API'ye geçmek için `VITE_MOCK=0`.

## Günlük komutlar

```bash
make yardim                     # tüm komutlar
make test-hizli                 # üç TDD alanının birim testleri (commit öncesi hook bunu koşar)
make test                       # tüm test paketi
make revision m="gorev tablosu" # Alembic migration üret — elle YAZMA
make tarama                     # termin taramasını elle tetikle (demo için)
make format lint
```

## Altı zorunlu madde

Değerlendirme eleme mantığında: **bir madde eksikse ekip sonraki aşamaya geçemez.**
Altısını orta seviyede yapmak, beşini mükemmel yapıp birini atlamaktan iyidir.

1. Rol bazlı giriş ve sorumluluk alanı
2. Kullanıcı rolü ve sorumlu olduğu il/birim tanımı
3. Merkezi görev oluşturma ve atama
4. Durum ve ilerleme takibi
5. Bekliyor/Devam Ediyor/Tamamlandı/Gecikti + açıklama
6. Termin uyarıları ve bildirimler

Nerede olduğumuzu ölç: **`/madde-kontrol`** → X/6 raporu.
20 kabul kriteri: [`.claude/skills/madde-dogrulama/kabul-kriterleri.md`](.claude/skills/madde-dogrulama/kabul-kriterleri.md)

## Sahiplik — üç kişi

Roller kişi adına göre değil, **sahiplik alanına** göre kuruldu.

| | Sahibi olduğu şey | Kapsam |
|---|---|---|
| **K1** | Çekirdek & Veri | Şema, migration, seed · kimlik + 5 rol + backend kapsam kontrolü · görev CRUD, çoklu il atama, durum makinesi · termin taraması · risk skoru ve gerekçe cümlesi · kapanış kalite kapısı · denetim izi |
| **K2** | AI Hattı & Ölçüm | Belge alımı → bölümleme → indeksleme · hibrit getirme + eşik kalibrasyonu · yanıt + atıf + yanıt vermeme politikası · genelge → görev taslağı · 40 soruluk ölçüm seti |
| **K3** | Arayüz & Ürün | 5 ekran, responsive, hazır bileşen kütüphanesi · rol bazlı yönlendirme · görev detayı + asistan · boş/hata/yükleniyor durumları · üç teslim çıktısı · demo anlatıcısı |

**K1** Gün 1'de yapay zekâya hiç dokunmaz. **K2** ölçüm setini Gün 1 öğleden sonra yazmazsa hiç
yazılmaz. **K3** Gün 1 sabahı mock veriyle çalışır, API'yi beklemez.

## İki kapı

| Kapı | Zaman | Ne kilitlenir | Denetim |
|---|---|---|---|
| **Kapı 1** | Gün 1 · 12:30 | DB şeması + API sözleşmesi. Bu saatten sonra değişmez | `/kapi-1` |
| **Kapı 2** | Gün 1 · 19:30 | Uçtan uca tek görev akıyor mu. **Akmıyorsa özellik eklenmez, kapsam kesilir** | `/kapi-2` |

Demo öncesi: `/demo-provasi`

## Dizin yapısı

```
CLAUDE.md              Claude Code'un her oturumda okuduğu proje kuralları (≤120 satır)
.claude/
  rules/               Uzun referanslar — kapsam, veri modeli, API, güvenlik, kod standardı
  skills/              Yordamlar — madde doğrulama, endpoint ekleme, migration, seed, risk, demo
  agents/              Denetçiler — kapsam bekçisi, güvenlik denetçisi, madde denetçisi
  commands/            /madde-kontrol  /kapi-1  /kapi-2  /demo-provasi
  hooks/               Oturum özeti, formatter, migration uyarısı, commit öncesi test
api/
  app/domain/          Saf iş kuralları — TDD ZORUNLU (durum makinesi, yetki, risk skoru)
  app/api/             HTTP katmanı; iş kuralı burada durmaz
  app/services/        Orkestrasyon, transaction sınırı
  app/scheduler/       Termin taraması, otomatik Gecikti, bildirim, risk skoru
  alembic/             Migration'lar — elle yazılmaz, üretilir
  tests/birim/         TDD zorunlu alan. DB yok, HTTP yok. make test-hizli bunu koşar
  tests/duman/         Smoke testleri
web/
  src/screens/         Beş ekran
  src/api/mock/        MSW mock sunucu — arayüz API'yi beklemez
docs/iyi-olurdu.md     Kapsam dışı fikirlerin sürgün dosyası
```

## Çalışma kuralları

- **Altı zorunlu madde dışına özellik eklenmez.** Fikir varsa
  [`docs/iyi-olurdu.md`](docs/iyi-olurdu.md) dosyasına `ÖNERİ:` başlığıyla yazılır. Tartışma orada biter.
- **Yetki kontrolü backend'de.** Menüde gizlemek yetmez; jüri URL'yi elle yazacak.
- **Gerekçesiz risk skoru yok.** Her skor okunabilir bir Türkçe cümleyle gelir.
- **Denetim kaydı silinmez.** `gorev_olayi` yalnızca append.
- **Modele gerçek kişi adı gitmez.** Personel verisi sentetik ve takma adlı.
- **Migration elle yazılmaz.** `make revision` ile üretilir.

Ayrıntı: [`CLAUDE.md`](CLAUDE.md)

## Yığın

Python 3.11 · FastAPI · SQLAlchemy 2.0 · Alembic · PostgreSQL 16 + pgvector ·
React 18 + Vite + TypeScript + shadcn/ui · Docker Compose

Yapay zekâ **tam olarak üç yerde** kullanılır ve her birinin freni vardır: görev taslağı üretimi
(taslak, insan onaylar), prosedür asistanı (her iddiaya atıf, eşik altı → devir), risk skoru
(öneri, gerekçe zorunlu). Dokuz mimari katmanın altısı kasten kural motorudur.
