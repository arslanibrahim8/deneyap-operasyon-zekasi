# İş Modeli Kanvası

DENEYAP Operasyon Zekâsı · T3 Vakfı Bursiyer Yapay Zekâ Creathonu · Problem 1

> **Görevi takip etmez, görevin yapılmasını sağlar.**

## Çerçeve — bu kanvas neden "satış" üzerine kurulu değil

DENEYAP, T3 Vakfı'nın **kendi** programıdır. Burada bir müşteriye satılan ürün değil, kurumun
kendi operasyonuna gömülen bir iç sistem var. Buna "aylık abonelik ₺X" gelir kalemi yazmak
kanvası baştan yanlış kurardı.

Gelir tarafı bu yüzden **kurtarılan kapasite** olarak modellendi — ve uydurma tasarruf rakamları
yerine, *ürünün hâlihazırda kendi ölçtüğü* metriklerle. Taban değer kurulumda ölçülür, iddia
edilmez. Elimizde vakfın gerçek gecikme oranı yok; sentetik demo verisinden tasarruf hesaplamak
sahtekârlık olur.

---

## 01 · Müşteri Segmentleri

**Birincil — DENEYAP operasyonu.** Segmentler ürünün rol tanımlarıyla birebir aynıdır:

| Segment | Rol | Ne için kullanır |
|---|---|---|
| 81 il sorumlusu | `il_sorumlusu` | Asıl son kullanıcı; günlük ekranı olan tek rol |
| Merkez operasyon | `merkez_operasyon` | Görev üretir, 81 ili izler |
| Koordinatör | `koordinator` | Riskli ile müdahale eder, devir kuyruğunu kapatır |
| Bilgi yöneticisi | `bilgi_yoneticisi` | Kurumsal belgenin sürüm sahibi |
| Yetkili yönetici | `yetkili_yonetici` | Denetim izi ve kurul raporlaması |

**İkincil — taahhüt değil.** Aynı vakfın yarışma programları; veri modeli bunu zaten taşıyor
(`baglam.tur = program | yarisma`). Ötesinde: merkez + taşra yapısıyla çalışan, işi genelgeyle
dağıtan diğer kurumlar.

## 02 · Değer Önerileri

- **Risk gecikmeden önce görünür.** Her skor okunabilir bir gerekçe cümlesiyle gelir:
  *"…sorumlunun 14 açık görevi var, termine 2 gün kala hâlâ başlanmadı."* Kara kutu skor yok.
- **Kurumsal hafıza operasyonun içinde.** Soru göreve gömülü sorulur; cevap madde ve sayfa
  numarasıyla gelir. Kılavuz aramak için işi bırakmak gerekmez.
- **Bilmiyorsa susar.** Kaynağı yoksa cevap üretmez, terimi adıyla söyleyip koordinatöre
  devreder. Güvenilirliği yaratan şey bu.
- **Kapanış kalite kapısı.** Zorunlu kabul kriterleri işaretlenmeden görev "tamamlandı" olamaz —
  kapanış beyanı değil, kanıt.
- **Denetim izi silinemez.** Kim, ne zaman, neden — kurul ve denetim önünde tek kaynak.
- **Yapay zekâ maliyeti sıfır, veri kurum dışına çıkmaz.** Model bağlı değilse ürün kural
  motoruyla tam çalışır.

## 03 · Kanallar

- Rol bazlı web arayüzü — masaüstü ve mobil; il sorumlusu sahada telefondan açar
- Uygulama içi bildirim — T-3, T-1 ve termin geçti; tıklanınca göreve gider
- **Genelgenin kendisi** — mevcut yazışma akışına eklemlenir, yeni bir süreç dayatmaz
- Kurum içi kurulum — `docker compose`; bulut zorunlu değil

## 04 · Müşteri İlişkileri

- **Self-servis.** Rol açılış sayfasını belirler; eğitim gerektirmez
- **İnsana devir.** Asistan cevaplayamadığında soru kaybolmaz, koordinatör kuyruğuna düşer
- **İçerik yönetişimi.** Belge yükleme yetkisi tek elde — bilgi yöneticisinde. Merkez operasyon
  bile kılavuz yükleyemez; sürüm/geçerlilik disiplini bölünmez
- **Kendini besleyen döngü.** İçerik boşluğu raporu → cevaplanamayan sorular → SSS'ye ekle

## 05 · Gelir Akışları — kurtarılan kapasite

Doğrudan satış geliri yoktur. "Gelir" üç kalemde kurtarılan kapasitedir:

- **Önlenen gecikme.** Geciken her görev merkeze takip, hatırlatma ve telafi maliyeti çıkarır.
  Ürün riski gecikmeden önce gösterdiği için bu maliyet oluşmadan kesilir.
- **Kurtarılan uzman saati.** Tekrarlayan prosedür sorusu koordinatörün gününü bölmez; cevap
  kaynağıyla birlikte görevin içinde durur.
- **Denetim hazırlık maliyeti.** Rapor elle derlenmez — denetim izi zaten tek kaynak.

**Genişleme (taahhüt değil):** aynı mimarinin başka bir programa veya kuruma kurulumu +
içerik uyarlaması.

### Ölçüm ürünün içinde

Tasarruf iddia edilmez, okunur. Dört gösterge bugün çalışıyor:

| Gösterge | Nereden geliyor | Neyi kanıtlar |
|---|---|---|
| Gecikme oranı | `GET /raporlar/ozet` · `gorev.durum` + `termin` | Sistem öncesi/sonrası tek karşılaştırılabilir sayı |
| Risk isabeti | `risk_skoru` + `gorev_olayi(risk_karari)` | Riskli işaretlenenlerin kaçı gerçekten gecikti |
| Devir oranı | `yanit.durum = devredildi` | Asistanın kapattığı soru yükü; düşüyorsa hafıza büyüyor |
| İçerik boşluğu | `GET /raporlar/icerik-boslugu` | Hangi konuda kılavuz yok — yatırım nereye |

Kurulumun ilk döneminde taban değer oluşur; ikinci dönemden itibaren fark okunabilir hale gelir.

## 06 · Kilit Kaynaklar

- **Doğrulanmış belge havuzu** — sürüm + geçerlilik tarihli. *Ürünün asıl varlığı yazılım değil,
  budur.*
- **Denetim izi** — append-only kurumsal hafıza; veritabanı seviyesinde silinemez
- **81 il birim ve beş rol tanımı** — kapsam kilidinin dayanağı
- **56 soruluk ölçüm seti** — kalite iddiasının dayanağı; bir kümesi kalibrasyonda hiç kullanılmaz
- **Açık kaynak yığın + yerel model** — lisans ve kota bağımlılığı yok

## 07 · Kilit Faaliyetler

- **Belge sürüm ve geçerlilik yönetimi** — eski yönerge silinmez, pasife alınır; asistan yalnızca
  geçerli sürümden konuşur
- **Devir kuyruğunun işletilmesi** — asistanın cevaplayamadığı soru koordinatöre düşer, cevap
  SSS'ye döner
- **Eşik ve risk kuralı kalibrasyonu** — `make olcum` ile ölçülür, tahminle ayarlanmaz
- **Çelişki taraması** — iki sürüm aynı konuda farklı değer veriyorsa uyarı üretilir

## 08 · Kilit Ortaklar

- **T3 Vakfı DENEYAP program yönetimi** — içeriğin ve yetkinin sahibi; kılavuz kimin imzasıyla
  geçerli olur, burada belirlenir
- **81 il sorumlusu** — yalnızca kullanıcı değil, içerik geri besleyicisi: cevaplanamayan her
  soru bir içerik boşluğu bildirimi
- **Kurum BT ve KVKK birimi** — kurum içi konuşlanma; veri dışarı çıkmadığı için onay süreci kısa
- **Açık kaynak ekosistem** — PostgreSQL + pgvector, FastAPI, Ollama, açık ağırlıklı modeller

## 09 · Maliyet Yapısı

| Kalem | Tutar / ölçek | Not |
|---|---|---|
| Yazılım lisansı | **₺0** | Yığının tamamı açık kaynak |
| Yapay zekâ | **₺0** | Yerel model; API anahtarı, kota, jeton ücreti yok |
| Altyapı | Düşük | Tek sunucu yeterli; dönem başına bin mertebesinde görev |
| Geliştirme ve bakım | Asıl kalem | — |
| **İçerik hazırlığı** | Gerçek kalem | Kılavuzların taranıp sürümlenerek yüklenmesi. Çoğu ekibin atladığı maliyet: asistanın değeri doğrudan buna bağlı, yazılıma değil |
| Değişim yönetimi | İlk dönem | 81 ile yayılım, destek |

---

## Kanvası ayakta tutan üç ürün kararı

Kanvastaki her kutu bir iddiadır. Üçü doğrudan koda bağlıdır ve demo sırasında gösterilebilir;
kanvasın geri kalanı bunların üstünde durur.

| Karar | Hangi kutuyu ayakta tutuyor | Kanıt |
|---|---|---|
| **Model zorunlu değil** — kural motoru tek başına tam çalışır | Maliyet ₺0 · kurum içi konuşlanma · KVKK onayının kısalığı | `/saglik → kural_motoru: etkin` |
| **Kaynağı yoksa cevap yok** — devir kararı model çağrılmadan önce verilir | Değer önerisinin tamamı; yanlış cevap veren asistan negatif değer üretir | 24/26 tuzak devri |
| **Denetim izi append-only** — veritabanı tetikleyicisiyle | Kurumsal hafıza kaynağı · denetim hazırlık maliyeti kalemi | `DELETE → ERROR (reddedildi)` |

---

Kanvastaki teknik iddiaların tamamı çalışan sistemden doğrulanmıştır. **Finansal projeksiyon
içermez — kasten.** Ayrıntı: `docs/yapay-zeka-kullanimi.md` · kapsam kararları `docs/iyi-olurdu.md`
