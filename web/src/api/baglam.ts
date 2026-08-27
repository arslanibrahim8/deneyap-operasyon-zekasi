/** Aktif baglam secimi.
 *
 *  `baglam_id` gorev ve belge govdelerinde ZORUNLU. Sabit 1 yazmak her
 *  `make seed` sonrasi kiriliyordu: baglam satirlari silinip yeniden
 *  yazildigi icin id'ler ilerliyor. Artik sunucudan okunuyor. */
import { useQuery } from "@tanstack/react-query";
import { api } from "@/api/istemci";
import type { Baglam, Sayfa } from "@/api/tipler";

export function useBaglamlar() {
  return useQuery({
    queryKey: ["baglamlar"],
    queryFn: () => api.get<Sayfa<Baglam>>("/baglamlar"),
    staleTime: Infinity,
    retry: false,
  });
}

/** Varsayilan baglam: program turu, yoksa ilk kayit. */
export function varsayilanBaglam(veriler: Baglam[] | undefined): number | undefined {
  if (!veriler?.length) return undefined;
  return (veriler.find((b) => b.tur === "program") ?? veriler[0]).id;
}
