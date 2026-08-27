# Yapay Zekâ Kullanımı

> Değerlendirme maddesi 05. Bu dosya dört soruyu sırayla ve tek tek cevaplar.

## Özet

Yapay zekâ bu projede **hem ürünün bir özelliği hem de geliştirme sürecinin aracı** olarak
kullanıldı. İkisi ayrı şeylerdir ve aşağıda ayrı ayrı anlatılıyor.

Ürün tarafındaki tasarım kararı tek cümleyle: **model ürünü iyileştirebilir, bozamaz.**
Yapay zekâ üç yerde çalışır, her birinin mekanik bir freni vardır ve model bağlı olmasa
bile ürünün tamamı çalışmaya devam eder.

Maliyet: **sıfır.** Ticari API kullanılmıyor, anahtar gerekmiyor, kota yok. Model yerel
makinede açık kaynak olarak çalışır (Ollama). Bu aynı zamanda bir KVKK gereğidir — veri
kurum dışına çıkmaz.

---

## 1. Yapay zekâ nerede ve nasıl rol oynuyor?

### A. Ürünün bir özelliği olarak

| # | Nerede | Ne yapar | Freni |
|---|---|---|---|
| 1 | **Prosedür asistanı** | İl sorumlusunun görev ekranından sorduğu soruyu doğrulanmış kılavuzlardan, madde ve sayfa göstererek yanıtlar | Güven eşiği altında **metin üretilmez**; soru koordinatöre devredilir. Model çıktısı kaynakla mekanik karşılaştırılır |
| 2 | **Genelgeden görev üretimi** | Merkezden gelen genelge metnini 81 ile dağıtılacak görev taslaklarına ve kabul kriterlerine çevirir | **Taslaktır.** Hiçbir şey kaydedilmez; merkez operasyon tabloda düzeltip onaylamadan görev doğmaz |
| 3 | **Risk skoru** | Henüz gecikmemiş ama gecikme riski taşıyan görevleri öne çıkarır | **Öneridir.** Skor kural tabanlıdır, her skor okunabilir bir gerekçe cümlesiyle döner, nihai karar koordinatördedir |

Ürünün dokuz katmanından yalnızca bu üçünde model vardır. Alım/birleştirme, görev çekirdeği,
durum makinesi, yetkilendirme, kaynak havuzu sürümlemesi ve denetim izi **kasten** kural
motorudur — bunlar doğruluk iddiasının dayanağıdır ve olasılıklı bir bileşene emanet edilmez.

### B. Geliştirme sürecinin aracı olarak

Kod, test, veri modeli ve dokümantasyon **Claude Code (Anthropic)** ile eşli programlama
yaparak yazıldı. Depodaki `.claude/` dizini bunun altyapısıdır: proje kuralları, RBAC
matrisi, kabul kriterleri, commit öncesi test kancası ve denetim ajanları. Yapay zekâ burada
kod yazan bir asistan; ürünün çalışma zamanında yeri yok.

---

## 2. Hangi modeller, API'ler ve araçlar kullanıldı?

### Ürün içinde çalışanlar

| Araç | Ne için | Lisans / maliyet |
|---|---|---|
| **Ollama** (yerel sunucu) | Dil modelini kurum içinde çalıştırmak | MIT · ücretsiz |
| **Llama 3.2 3B** veya **Qwen2.5 7B** sınıfı bir model | Kaynak metni sade bir cevaba dönüştürmek, genelge paragrafından başlık/kriter önermek | Açık ağırlıklı · ücretsiz |
| **nomic-embed-text** / **bge-m3** (isteğe bağlı) | Anlamsal arama vektörleri | Açık kaynak · ücretsiz |
| **pgvector** | Vektörleri veritabanında tutmak ve aramak | PostgreSQL eklentisi · ücretsiz |
| **Kendi yazdığımız Türkçe getirme motoru** | Model olmadan da çalışan kaynak bulma + yanıt vermeme politikası | Bu depo |

Model **isteğe bağlıdır.** `.env` içinde `MODEL_ADI` boşsa ürün kural motoruyla çalışır ve
hiçbir ekran boş kalmaz. `GET /saglik` yanıtındaki `yapay_zeka` alanı hangi modda
olunduğunu söyler; arayüz bunu rozetle gösterir.

```bash
# Yapay zekâ katmanını açmak — tek seferlik, ücretsiz
brew install ollama && ollama serve
ollama pull llama3.2:3b
# .env:  MODEL_ADI=llama3.2:3b
```

### Kural motoru — model olmadan çalışan yapay zekâ

"Yapay zekâ" yalnızca dil modeli demek değil. Bu üründeki asistanın çekirdeği kendi yazdığımız
bir bilgi getirme motorudur ve modelsiz çalışır:

- **Türkçe gövdeleme** — sondan eklemeli dile göre ek soyma (`yoklamalarını` → `yokla`)
- **IDF ağırlıklı kapsama skoru** — nadir terim ağır basar
- **Dağarcık çarpanı** — sorunun ayırt edici terimi belge havuzunda hiç geçmiyorsa cevap yoktur
- **Başlığa duyarlı bölümleme** — atıf "Madde 4.2, sayfa 2" diyebilsin diye

### Geliştirme sürecinde kullanılanlar

| Araç | Ne için |
|---|---|
| **Claude Code (Anthropic)** | Kod yazımı, test üretimi, mimari kararların tartışılması, dokümantasyon |
| `.claude/skills/` · `.claude/agents/` | Kapsam bekçisi, güvenlik denetçisi, madde denetçisi — kod incelemesini otomatikleştiren proje içi ajanlar |
| `.claude/hooks/` | Commit öncesi birim testlerini koşan kanca |

---

## 3. Ürün özelliği mi, geliştirme aracı mı?

**Her ikisi de** — ve ikisi birbirinden bağımsızdır.

- **Ürün özelliği:** yukarıdaki üç yer. Bunlar teslim edilen üründe çalışan, jürinin
  ekranda görebileceği ve deneyebileceği işlevlerdir.
- **Geliştirme aracı:** Claude Code. Teslim edilen ürünün çalışma zamanında Anthropic'e
  hiçbir çağrı yapılmaz; bağımlılık listesinde bulunmaz.

Ayrım önemli çünkü ikisinin riski farklıdır. Geliştirme aracının hatası koda yansır ve
testle yakalanır. Ürün içindeki modelin hatası kullanıcıya yansır — bu yüzden aşağıdaki
frenler var.

---

## 4. Frenler — "uydurma yapmıyoruz" nasıl kanıtlanıyor?

Bir dil modeline "yalnızca verilen metinden cevapla" demek bir **niyet beyanıdır**, güvence
değil. Bu projede güvence koddadır ve testle korunur.

### Fren 1 — Yanıt vermeme politikası (model çağrılmadan önce)

Devir kararı, model çağrılmadan **önce** getirme skoruna göre verilir. Model bu kararı
değiştiremez; dolayısıyla yanlış da veremez.

Kural: *sorunun ayırt edici terimi kaynak havuzunda hiç geçmiyorsa, cevap orada yoktur.*

Devralınan sürümde bu iş sabit bir tuzak kelime listesiyle yapılıyordu (`klima`, `yemek`,
`ödül`…). Listedeki kelime geçmeyen tuzak sorularda uydurma üretiyordu. Şimdiki kural
listesizdir ve yeni tuzaklara da dayanır.

### Fren 2 — Mekanik dayanak kontrolü (model çağrıldıktan sonra)

Model bir cevap yazarsa, kaynakla **otomatik karşılaştırılır**:

1. **Sayı kontrolü** — yanıttaki her sayı kaynakta da geçmeli. Tek bir kaçak sayı çıktıyı
   tümden reddettirir. Bu alanda en tehlikeli hata uydurulmuş sayıdır: "48 saat" yerine
   "72 saat" diyen bir asistan il sorumlusuna kural ihlali yaptırır.
2. **Dayanak oranı** — yanıttaki içerik terimlerinin en az %75'i kaynakta geçmeli.

Kontrolü geçemeyen model çıktısı **atılır** ve kaynağın kendi cümlesi gösterilir. Kod:
`api/app/domain/asistan/dogrulama.py`. Testler: `api/tests/birim/test_model_dayanagi.py`.

Arayüz hangi yolun kullanıldığını rozetle gösterir: *"Kaynaktan alıntı"* veya
*"Model ile yeniden ifade edildi · kaynağa dayanağı %92"*.

### Fren 3 — KVKK

`kisi_adi_maskele()` modele giden her metni tarar; kişi adı modele **hiç** gitmez. Personel
verisi zaten sentetik ve takma adlıdır — bu ikinci savunma hattıdır.

### Ölçüm

`api/tests/olcum/` altında 56 soruluk bir ölçüm seti var ve `make olcum` ile koşar.
Soru kümeleri kasten ayrılmıştır:

| Küme | Soru | Ne ölçer |
|---|---|---|
| `devralinan` | 40 | Takım arkadaşımızın hazırladığı özgün set |
| `ortusen_tuzak_ayar` | 8 | Korpusla kelime paylaşan tuzaklar — eşik kalibrasyonunda kullanıldı |
| `ortusen_tuzak_ayrik` | 8 | Kalibrasyonda **hiç** kullanılmadı; gerçek ölçüm burasıdır |

Son kümenin ayrılması bilinçlidir: kendi ayarladığın sorularla ölçtüğün sayı ölçüm değil,
ezberdir.

**Güven eşiği tahminle değil bu setle seçildi:**

| Eşik | Tuzak devri | Uydurma | Kaynak isabeti |
|---|---|---|---|
| 0.40 | 20/26 | %23 | %90 |
| 0.45 | 22/26 | %15 | %87 |
| 0.50 | 23/26 | %12 | %83 |
| **0.55** | **24/26** | **%8** | **%80** |
| 0.60 | 24/26 | %8 | %73 |
| 0.65 | 25/26 | %4 | %70 |

0.55 diz noktasıdır: 0.60'a çıkmak kaynak isabetinden 7 puan götürür ama uydurmayı hiç
düşürmez. Bu üründe yanlış cevap, cevapsızlıktan pahalıdır — cevapsız soru bir insana gider,
yanlış cevap il sorumlusuna kural ihlali yaptırır.

Kalan dört uydurma, her içerik kelimesi korpusta geçen ama **önermesi** kılavuzda
karşılanmayan sorulardır ("ilişiği kesilen öğrenci tekrar başvurabilir mi?"). Bunlar sözcük
tabanlı getirmenin dürüst sınırıdır; anlamsal arama (pgvector kolonu hazır) ve model
katmanı tam olarak bu boşluğu kapatmak içindir.

---

## 5. Yapay zekâ olmasaydı bu çözüm neden mümkün olmazdı?

Üç ayrı cevap, üç ayrı yerde.

**Prosedür asistanı olmasaydı** — 81 ilin sorularının tamamı merkeze telefonla ve
WhatsApp'la gelirdi. Bugün olan da budur. Ürünün tezi "görevi takip etmez, görevin
yapılmasını sağlar" cümlesidir; bir il sorumlusunun görevi yapamamasının en yaygın sebebi
prosedürü bilmemesidir. Kılavuzu kimse baştan sona okumaz; **soruyu sorduğu yerde,
kaynağıyla birlikte** cevap alması gerekir. Bunu bir arama kutusu çözmez — arama sonucu
"bakın şu 40 sayfalık PDF" demektir, cevap değil.

**Genelgeden görev üretimi olmasaydı** — merkez operasyon her genelge için 81 il × 3-5 görev
= 250-400 kaydı elle girerdi. Bu iş bugün ya yapılmıyor ya da eksik yapılıyor. Metinden
yapılandırılmış görev ve **doğrulanabilir kabul kriteri** çıkarmak, kural tabanlı bir
ayrıştırıcının tek başına iyi yapamayacağı bir iştir; dil anlayışı gerekir.

**Risk skoru olmasaydı** — gecikme ancak gerçekleştikten sonra görünürdü. Ürünün en somut
vaadi "termin riski gecikmeden ÖNCE görünür olur" cümlesidir ve bu, geçmiş davranıştan
çıkarım yapmayı gerektirir.

### Dürüst sınır

Bunları söylerken şunu da söylemek gerekir: **bu üründe risk skoru ve getirme motoru kural
tabanlıdır, eğitilmiş bir model değildir.** 48 saatte eğitilmiş bir model, üzerinde
konuşulabilir bir doğruluk iddiası üretmezdi; kural motoru ise ölçülebilir, açıklanabilir
ve gerekçesi cümleyle yazılabilir durumda. Dil modeli, kural motorunun yapamadığı tek işe —
metni okunur bir cevaba çevirmeye — ve yalnızca freni geçerse dokunur.

Bu bir eksiklik değil, tercih. Kara kutu bir skor jüriye savunulamaz; "bu görev riskli
çünkü bu ilin son dönemdeki gecikme oranı %60, sorumlunun 14 açık görevi var ve termine
3 gün kala hâlâ başlanmadı" cümlesi savunulur.

---

## Nereye bakılır

| Ne | Dosya |
|---|---|
| Yanıt vermeme politikası | `api/app/domain/asistan/motor.py` |
| Getirme motoru ve dağarcık çarpanı | `api/app/domain/asistan/getirme.py` |
| Türkçe gövdeleme ve bölümleme | `api/app/domain/asistan/metin.py` |
| Mekanik dayanak kontrolü | `api/app/domain/asistan/dogrulama.py` |
| Model istemcisi ve KVKK freni | `api/app/services/model_istemcisi.py` |
| İstemler | `api/app/services/istemler.py` |
| Genelge ayrıştırma | `api/app/domain/genelge.py` |
| Risk skoru kuralları ve gerekçe üretimi | `api/app/domain/risk/` |
| Ölçüm seti | `api/tests/olcum/` — `make olcum` |
