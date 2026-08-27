/** Kapi 1'de kilitlenen API sozlesmesinin TypeScript karsiligi.
 *  Alan adlari Turkce ve .claude/rules/20-api-sozlesmesi.md'den sapmaz. */

export type Rol =
  | "merkez_operasyon"
  | "il_sorumlusu"
  | "koordinator"
  | "bilgi_yoneticisi"
  | "yetkili_yonetici";

export type Durum = "bekliyor" | "devam_ediyor" | "tamamlandi" | "gecikti";
export type Oncelik = "dusuk" | "orta" | "yuksek" | "kritik";

export interface Sayfa<T> {
  veriler: T[];
  sayfa: number;
  boyut: number;
  toplam: number;
}

export interface Oturum {
  erisim_jetonu: string;
  rol: Rol;
  birim_id: number;
  ad: string;
  il: string;
}

export interface Ben {
  id: number;
  ad: string;
  eposta: string;
  rol: Rol;
  birim_id: number;
  birim_tur: "il" | "merkez";
  il: string;
}

export interface GorevOzeti {
  id: number;
  baslik: string;
  sorumlu_id: number;
  sorumlu_ad: string;
  birim_id: number;
  il: string;
  baglam_id: number;
  oncelik: Oncelik;
  termin: string;
  durum: Durum;
  kaynak: "manuel" | "genelge" | "import";
  /** Pozitif = termine kalan gun, negatif = gecen gun */
  gun_farki: number;
  yaklasan_termin: boolean;
  riskli: boolean;
  risk_skoru: number | null;
}

export interface Kriter {
  id: number;
  metin: string;
  zorunlu: boolean;
  karsilandi: boolean;
  gerekce: string | null;
}

export interface GorevDetayi extends GorevOzeti {
  aciklama: string;
  olusturma_zamani: string;
  kriterler: Kriter[];
}

export interface Olay {
  id: number;
  tip: string;
  eski_durum: Durum | null;
  yeni_durum: Durum | null;
  aciklama: string | null;
  aktor_id: number | null;
  /** aktor_id null ise "Sistem" */
  aktor_ad: string;
  zaman: string;
}

export interface Risk {
  gorev_id: number;
  skor: number;
  /** Kara kutu skor kabul edilmez: okunabilir cumle */
  gerekce_metni: string;
  hesap_zamani: string | null;
}

export interface Bildirim {
  id: number;
  gorev_id: number;
  gorev_basligi: string;
  tip: string;
  metin: string;
  okundu: boolean;
  zaman: string;
}

export interface ApiHatasi {
  kod: string;
  mesaj: string;
  ayrinti: Record<string, unknown>;
}

// ── V1 · sablon, taslak, kaynak, asistan, rapor ────────────────────────────

export interface KriterGirdisi {
  metin: string;
  zorunlu: boolean;
}

export interface Sablon {
  id: number;
  ad: string;
  varsayilan_kriterler: KriterGirdisi[];
  varsayilan_sure: number;
}

export interface GorevTaslagi {
  baslik: string;
  aciklama: string;
  iller: string[];
  oncelik: Oncelik;
  onerilen_termin: string;
  kriterler: KriterGirdisi[];
  /** Onceligin ve terminin NEDEN o oldugu. Gerekcesiz oneri gosterilmez. */
  gerekce: string;
}

export interface TaslakYaniti {
  /** Sunucu hicbir sey kaydetmedi. Kaydetme POST /gorevler/toplu ile. */
  kaydedilmedi: boolean;
  taslaklar: GorevTaslagi[];
}

export interface Belge {
  id: number;
  ad: string;
  baglam_id: number;
  surum: string;
  gecerli_baslangic: string;
  gecerli_bitis: string | null;
  aktif: boolean;
  parca_sayisi: number;
}

export interface Celiski {
  konu: string;
  birim: string;
  kaynak_a: string;
  deger_a: number;
  kaynak_b: string;
  deger_b: number;
  uyari: string;
}

export interface Atif {
  belge: string;
  madde: string | null;
  sayfa: number | null;
  parca_id: number;
}

export type YanitDurumu = "yanitlandi" | "devredildi";

export interface AsistanYaniti {
  /** durum='devredildi' iken BOS. Kaynaksiz metin uretilmez. */
  metin: string;
  guven: number;
  atiflar: Atif[];
  durum: YanitDurumu;
  devir_gerekcesi: string | null;
  celiski_uyarisi: string | null;
  /** "alinti" = kaynagin kendi cumlesi · "model" = yeniden ifade + dayanak kontrolu gecti */
  uretim_yolu: string;
  dayanak_orani: number | null;
}

export interface SoruGecmisi {
  soru_id: number;
  soru: string;
  soran: string;
  zaman: string;
  metin: string;
  guven: number;
  atiflar: Atif[];
  durum: YanitDurumu;
}

export interface Devir {
  id: number;
  soru_id: number;
  soru_metni: string;
  gorev_id: number;
  gorev_basligi: string;
  soran_il: string;
  cevap: string | null;
  sss_adayi_mi: boolean;
  zaman: string;
}

export interface DurumDagilimi {
  bekliyor: number;
  devam_ediyor: number;
  tamamlandi: number;
  gecikti: number;
}

export interface IlRiski {
  birim_id: number;
  il: string;
  acik_gorev: number;
  geciken_gorev: number;
  riskli_gorev: number;
  ortalama_gecikme_gun: number;
  gecikme_orani: number;
  risk_skoru: number;
  seviye: string;
  /** Kara kutu skor kabul edilmez: okunabilir cumle */
  gerekce: string;
}

export interface OzetRaporu {
  bugun: string;
  toplam_gorev: number;
  durum_dagilimi: DurumDagilimi;
  tamamlanma_orani: number;
  geciken: number;
  yaklasan_termin: number;
  riskli: number;
  acik_devir: number;
  en_riskli_iller: IlRiski[];
  brifing: { baslik: string; icerik: string }[];
}

export interface DenetimSatiri {
  id: number;
  gorev_id: number;
  gorev_basligi: string;
  il: string;
  tip: string;
  eski_durum: Durum | null;
  yeni_durum: Durum | null;
  aciklama: string | null;
  aktor_ad: string;
  zaman: string;
}

export interface IcerikBoslugRaporu {
  toplam_soru: number;
  devredilen: number;
  devir_orani: number;
  bosluklar: { terim: string; kez: number; ornek_soru: string }[];
  celiskiler: Celiski[];
}

export interface Baglam {
  id: number;
  tur: "program" | "yarisma";
  ad: string;
  donem: string;
}
