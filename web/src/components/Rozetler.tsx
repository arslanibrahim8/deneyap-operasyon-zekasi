import { Badge } from "@/components/ui/badge";
import type { Durum, GorevOzeti, Oncelik } from "@/api/tipler";

const DURUM_ETIKET: Record<Durum, { ad: string; variant: "notr" | "bilgi" | "basari" | "destructive" }> = {
  bekliyor: { ad: "Bekliyor", variant: "notr" },
  devam_ediyor: { ad: "Devam Ediyor", variant: "bilgi" },
  tamamlandi: { ad: "Tamamlandı", variant: "basari" },
  gecikti: { ad: "Gecikti", variant: "destructive" },
};

const ONCELIK_ETIKET: Record<Oncelik, string> = {
  dusuk: "Düşük",
  orta: "Orta",
  yuksek: "Yüksek",
  kritik: "Kritik",
};

export function DurumRozeti({ durum }: { durum: Durum }) {
  const d = DURUM_ETIKET[durum];
  return <Badge variant={d.variant}>{d.ad}</Badge>;
}

export function OncelikRozeti({ oncelik }: { oncelik: Oncelik }) {
  return (
    <Badge variant={oncelik === "kritik" ? "destructive" : oncelik === "yuksek" ? "uyari" : "outline"}>
      {ONCELIK_ETIKET[oncelik]}
    </Badge>
  );
}

/** Termine kalan/gecen gun. Yaklasan termin ayrica isaretlenir (kriter 6.2). */
export function TerminRozeti({ gorev }: { gorev: Pick<GorevOzeti, "gun_farki" | "durum" | "yaklasan_termin"> }) {
  const { gun_farki: fark, durum, yaklasan_termin } = gorev;
  if (durum === "tamamlandi") return <span className="text-xs text-muted-foreground">—</span>;
  if (fark < 0) return <Badge variant="destructive">{Math.abs(fark)} gün geçti</Badge>;
  if (fark === 0) return <Badge variant="destructive">Bugün son gün</Badge>;
  return (
    <Badge variant={yaklasan_termin ? "uyari" : "outline"}>
      {fark} gün kaldı{yaklasan_termin ? ` · T-${fark}` : ""}
    </Badge>
  );
}

/** Skor ONERIDIR; gerekce cumlesi zorunludur (kriter 6.4). */
export function RiskRozeti({ skor, riskli }: { skor: number | null; riskli: boolean }) {
  if (skor === null) return <span className="text-xs text-muted-foreground">—</span>;
  return (
    <Badge variant={riskli ? "destructive" : "notr"} title="Risk skoru bir öneridir">
      {riskli ? `Riskli · ${skor}` : String(skor)}
    </Badge>
  );
}
