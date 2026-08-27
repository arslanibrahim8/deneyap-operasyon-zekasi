/** API istemcisi. Hata zarfini ({hata:{kod,mesaj}}) tipli bir istisnaya cevirir. */
import type { ApiHatasi } from "./tipler";

const TABAN = import.meta.env.VITE_API_TABANI ?? "http://localhost:18000/api/v1";
const JETON_ANAHTARI = "deneyap_jeton";

export class IstekHatasi extends Error {
  constructor(
    readonly httpKodu: number,
    readonly hata: ApiHatasi,
  ) {
    super(hata.mesaj);
  }
  /** Yetki hatalarini arayuzde ayirt etmek icin */
  get yetkiSorunu() {
    return this.hata.kod === "yetki_yok" || this.hata.kod === "kapsam_disi";
  }
}

export const jeton = {
  al: () => localStorage.getItem(JETON_ANAHTARI),
  yaz: (v: string) => localStorage.setItem(JETON_ANAHTARI, v),
  sil: () => localStorage.removeItem(JETON_ANAHTARI),
};

export async function istek<T>(
  yol: string,
  secenekler: RequestInit & { sorgu?: Record<string, unknown> } = {},
): Promise<T> {
  const { sorgu, ...kalan } = secenekler;
  const url = new URL(TABAN + yol, window.location.origin);
  if (sorgu) {
    for (const [k, v] of Object.entries(sorgu)) {
      if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, String(v));
    }
  }
  const t = jeton.al();
  const yanit = await fetch(url.toString(), {
    ...kalan,
    headers: {
      "Content-Type": "application/json",
      ...(t ? { Authorization: `Bearer ${t}` } : {}),
      ...kalan.headers,
    },
  });

  if (yanit.status === 204) return undefined as T;

  const govde = await yanit.text();
  const veri = govde ? JSON.parse(govde) : null;

  if (!yanit.ok) {
    const hata: ApiHatasi = veri?.hata ?? {
      kod: "hata",
      mesaj: `Sunucu ${yanit.status} döndü.`,
      ayrinti: {},
    };
    if (yanit.status === 401) jeton.sil();
    throw new IstekHatasi(yanit.status, hata);
  }
  return veri as T;
}

/** Kok altindaki uclar icin taban yolu. `/saglik` /api/v1 altinda DEGIL. */
const KOK = TABAN.replace(/\/api\/v1\/?$/, "");

export const api = {
  get: <T>(yol: string, sorgu?: Record<string, unknown>) => istek<T>(yol, { sorgu }),
  /** /api/v1 disindaki uclar (bugun yalnizca /saglik). */
  ham: async <T>(yol: string): Promise<T> => {
    const yanit = await fetch(KOK + yol);
    if (!yanit.ok) throw new IstekHatasi(yanit.status, { kod: "hata", mesaj: "", ayrinti: {} });
    return (await yanit.json()) as T;
  },
  post: <T>(yol: string, govde?: unknown) =>
    istek<T>(yol, { method: "POST", body: govde ? JSON.stringify(govde) : undefined }),
  patch: <T>(yol: string, govde: unknown) =>
    istek<T>(yol, { method: "PATCH", body: JSON.stringify(govde) }),
};
