import type { Durum, GorevOzeti, Oncelik } from "@/api/tipler";
import { Badge } from "@/components/ui/badge";

type Ton = "notr" | "bilgi" | "basari" | "destructive" | "uyari" | "outline";

const DURUM_ETIKET: Record<Durum, { ad: string; variant: Ton }> = {
  bekliyor: { ad: "Bekliyor", variant: "notr" },
  devam_ediyor: { ad: "Devam Ediyor", variant: "bilgi" },
  tamamlandi: { ad: "Tamamlandı", variant: "basari" },
  gecikti: { ad: "Gecikti", variant: "destructive" },
};

const ONCELIK_ETIKET: Record<Oncelik, { ad: string; variant: Ton }> = {
  dusuk: { ad: "Düşük", variant: "outline" },
  orta: { ad: "Orta", variant: "outline" },
  yuksek: { ad: "Yüksek", variant: "uyari" },
  kritik: { ad: "Kritik", variant: "destructive" },
};

export function DurumRozeti({ durum }: { durum: Durum }) {
  const d = DURUM_ETIKET[durum];
  return (
    <Badge variant={d.variant} nokta>
      {d.ad}
    </Badge>
  );
}

export function OncelikRozeti({ oncelik }: { oncelik: Oncelik }) {
  const o = ONCELIK_ETIKET[oncelik];
  return <Badge variant={o.variant}>{o.ad}</Badge>;
}

/** Termine kalan/gecen gun. Yaklasan termin ayrica isaretlenir (kriter 6.2).
 *  T-3 / T-1 etiketi bilincli: bildirimin hangi esikten dogdugunu ekranda da
 *  gormek, "bana haber gelmedi" tartismasini bitiriyor. */
export function TerminRozeti({
  gorev,
}: {
  gorev: Pick<GorevOzeti, "gun_farki" | "durum" | "yaklasan_termin">;
}) {
  const { gun_farki: fark, durum, yaklasan_termin } = gorev;
  if (durum === "tamamlandi") return <span className="text-xs text-muted-foreground">—</span>;
  if (fark < 0)
    return (
      <Badge variant="destructive" nokta>
        {Math.abs(fark)} gün geçti
      </Badge>
    );
  if (fark === 0)
    return (
      <Badge variant="destructive" nokta>
        Bugün son gün
      </Badge>
    );
  return (
    <Badge variant={yaklasan_termin ? "uyari" : "outline"} nokta={yaklasan_termin}>
      {fark} gün kaldı{yaklasan_termin ? ` · T-${fark}` : ""}
    </Badge>
  );
}

/** Skor ONERIDIR; gerekce cumlesi zorunludur (kriter 6.4).
 *  Gerekcenin gosterildigi yer RiskGostergesi; bu rozet yalnizca listede. */
export function RiskRozeti({ skor, riskli }: { skor: number | null; riskli: boolean }) {
  if (skor === null) return <span className="text-xs text-muted-foreground">—</span>;
  return (
    <Badge variant={riskli ? "destructive" : "notr"} title="Risk skoru bir öneridir">
      {riskli ? `Riskli · ${skor}` : String(skor)}
    </Badge>
  );
}

export function KaynakRozeti({ kaynak }: { kaynak: GorevOzeti["kaynak"] }) {
  const ad =
    kaynak === "genelge" ? "Genelgeden üretildi" : kaynak === "import" ? "İçe aktarım" : "Manuel";
  return <Badge variant="outline">{ad}</Badge>;
}
