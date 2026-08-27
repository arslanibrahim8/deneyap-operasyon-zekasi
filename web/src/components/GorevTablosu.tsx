/** Gorev listesi — pano satiri: hangi gorev kimde, hangi durumda, kac gun gecti
 *  (kabul kriteri 4.3).
 *
 *  Genis ekranda tablo, dar ekranda kart. Tabloyu yatay kaydirmaya birakmak
 *  telefonda risk sutununu ekran disinda birakiyordu — panonun tek isi riski
 *  gostermekken. */
import { ChevronRight } from "lucide-react";
import { useNavigate } from "react-router-dom";
import type { GorevOzeti } from "@/api/tipler";
import { RiskCubugu } from "@/components/RiskGostergesi";
import { DurumRozeti, OncelikRozeti, TerminRozeti } from "@/components/Rozetler";
import { cn } from "@/lib/utils";

/** Gecikmis satir sol kenardan isaretlenir: goz taramada once onu bulur. */
function kenarRengi(g: GorevOzeti) {
  if (g.durum === "gecikti") return "before:bg-destructive";
  if (g.yaklasan_termin) return "before:bg-uyari";
  if (g.riskli) return "before:bg-primary/60";
  return "before:bg-transparent";
}

export function GorevTablosu({
  gorevler,
  riskGoster,
}: {
  gorevler: GorevOzeti[];
  riskGoster: boolean;
}) {
  const gezin = useNavigate();

  return (
    <div>
      {/* ── Genis ekran ── */}
      <div className="hidden overflow-hidden rounded-lg border md:block">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b bg-muted/50 text-left">
              <th className="px-4 py-2.5 font-medium text-muted-foreground">Görev</th>
              <th className="px-3 py-2.5 font-medium text-muted-foreground">İl</th>
              <th className="px-3 py-2.5 font-medium text-muted-foreground">Sorumlu</th>
              <th className="px-3 py-2.5 font-medium text-muted-foreground">Durum</th>
              <th className="px-3 py-2.5 font-medium text-muted-foreground">Öncelik</th>
              <th className="px-3 py-2.5 font-medium text-muted-foreground">Termin</th>
              {riskGoster && (
                <th className="px-3 py-2.5 font-medium text-muted-foreground">Risk</th>
              )}
              <th className="w-8" />
            </tr>
          </thead>
          <tbody>
            {gorevler.map((g) => (
              <tr
                key={g.id}
                onClick={() => gezin(`/gorev/${g.id}`)}
                className={cn(
                  "group relative cursor-pointer border-b transition-colors last:border-0 hover:bg-accent/50",
                  "before:absolute before:inset-y-0 before:left-0 before:w-0.5",
                  kenarRengi(g),
                )}
              >
                <td className="max-w-sm px-4 py-3">
                  <span className="line-clamp-2 font-medium leading-snug">{g.baslik}</span>
                </td>
                <td className="whitespace-nowrap px-3 py-3 text-muted-foreground">{g.il}</td>
                <td className="whitespace-nowrap px-3 py-3 text-muted-foreground">
                  {g.sorumlu_ad}
                </td>
                <td className="px-3 py-3">
                  <DurumRozeti durum={g.durum} />
                </td>
                <td className="px-3 py-3">
                  <OncelikRozeti oncelik={g.oncelik} />
                </td>
                <td className="whitespace-nowrap px-3 py-3">
                  <TerminRozeti gorev={g} />
                </td>
                {riskGoster && (
                  <td className="px-3 py-3">
                    {g.risk_skoru === null ? (
                      <span className="text-xs text-muted-foreground">—</span>
                    ) : (
                      <RiskCubugu skor={g.risk_skoru} />
                    )}
                  </td>
                )}
                <td className="pr-3 text-muted-foreground">
                  <ChevronRight className="h-4 w-4 opacity-0 transition-opacity group-hover:opacity-100" />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* ── Dar ekran ── */}
      <div className="grid gap-2 md:hidden">
        {gorevler.map((g) => (
          <button
            key={g.id}
            type="button"
            onClick={() => gezin(`/gorev/${g.id}`)}
            className={cn(
              "relative overflow-hidden rounded-lg border bg-card p-4 text-left transition-colors hover:bg-accent/50",
              "before:absolute before:inset-y-0 before:left-0 before:w-1",
              kenarRengi(g),
            )}
          >
            <p className="pr-2 font-medium leading-snug">{g.baslik}</p>
            <p className="mt-1 text-xs text-muted-foreground">
              {g.il} · {g.sorumlu_ad}
            </p>
            <div className="mt-3 flex flex-wrap items-center gap-1.5">
              <DurumRozeti durum={g.durum} />
              <OncelikRozeti oncelik={g.oncelik} />
              <TerminRozeti gorev={g} />
            </div>
            {riskGoster && g.risk_skoru !== null && (
              <div className="mt-3 border-t pt-2.5">
                <RiskCubugu skor={g.risk_skoru} />
              </div>
            )}
          </button>
        ))}
      </div>
    </div>
  );
}
