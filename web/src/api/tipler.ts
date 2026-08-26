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
