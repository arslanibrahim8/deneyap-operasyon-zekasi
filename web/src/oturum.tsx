/** Oturum baglami ve rol yonlendirmesi — madde 1.
 *  Giris ayri ekran degildir; rol, kullanicinin dustugu ana sayfayi belirler. */
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, jeton } from "@/api/istemci";
import type { Ben, Rol } from "@/api/tipler";

interface OturumDurumu {
  ben: Ben | null;
  yukleniyor: boolean;
  girisYap: (eposta: string, parola: string) => Promise<void>;
  cikisYap: () => void;
}

const Baglam = createContext<OturumDurumu | null>(null);

/** Bes rol, bes FARKLI acilis (kabul kriteri 1.1).
 *  Uc rolu ayni panoya dusurmek kriteri dusurur: her rolun ilk ekrani onun
 *  ilk sorusuna cevap vermeli. Merkez "ne dagittim", il sorumlusu "bugun ne
 *  yapmaliyim", koordinator "nerede yangin cikacak", bilgi yoneticisi "hangi
 *  kilavuz eksik", yonetici "genel durum ne". */
export const ROL_ANA_SAYFA: Record<Rol, string> = {
  merkez_operasyon: "/pano",
  il_sorumlusu: "/bugun",
  koordinator: "/risk",
  bilgi_yoneticisi: "/kaynaklar",
  yetkili_yonetici: "/raporlar",
};

export const ROL_ADI: Record<Rol, string> = {
  merkez_operasyon: "Merkez Operasyon",
  il_sorumlusu: "İl Sorumlusu",
  koordinator: "Koordinatör",
  bilgi_yoneticisi: "Bilgi Yöneticisi",
  yetkili_yonetici: "Yetkili Yönetici",
};

export function OturumSaglayici({ children }: { children: React.ReactNode }) {
  const [ben, setBen] = useState<Ben | null>(null);
  const [yukleniyor, setYukleniyor] = useState(true);

  useEffect(() => {
    if (!jeton.al()) {
      setYukleniyor(false);
      return;
    }
    api
      .get<Ben>("/oturum/ben")
      .then(setBen)
      .catch(() => jeton.sil())
      .finally(() => setYukleniyor(false));
  }, []);

  const girisYap = useCallback(async (eposta: string, parola: string) => {
    const y = await api.post<{ erisim_jetonu: string }>("/oturum/giris", { eposta, parola });
    jeton.yaz(y.erisim_jetonu);
    setBen(await api.get<Ben>("/oturum/ben"));
  }, []);

  const cikisYap = useCallback(() => {
    jeton.sil();
    setBen(null);
  }, []);

  const deger = useMemo(
    () => ({ ben, yukleniyor, girisYap, cikisYap }),
    [ben, yukleniyor, girisYap, cikisYap],
  );
  return <Baglam.Provider value={deger}>{children}</Baglam.Provider>;
}

export function useOturum() {
  const d = useContext(Baglam);
  if (!d) throw new Error("useOturum, OturumSaglayici içinde kullanılmalı");
  return d;
}
