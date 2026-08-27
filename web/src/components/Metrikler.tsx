/** Pano ustundeki olcu kartlari.
 *
 *  Her kart bir SORUYU cevaplar, bir sayiyi gostermez. "Geciken: 47" degil,
 *  "47 gorev gecikti — bunlarin 12'si kritik oncelikli". Alt satir olmadan
 *  sayi bir sey anlatmiyor ve kimse tiklamiyor. */
import type { LucideIcon } from "lucide-react";
import { Link } from "react-router-dom";
import { cn } from "@/lib/utils";

type Ton = "notr" | "vurgu" | "uyari" | "tehlike" | "basari";

const TON: Record<Ton, { yazi: string; zemin: string; serit: string }> = {
  notr: { yazi: "text-muted-foreground", zemin: "bg-muted", serit: "text-border" },
  vurgu: { yazi: "text-primary", zemin: "bg-primary/10", serit: "text-primary" },
  uyari: { yazi: "text-uyari", zemin: "bg-uyari/10", serit: "text-uyari" },
  tehlike: { yazi: "text-destructive", zemin: "bg-destructive/10", serit: "text-destructive" },
  basari: { yazi: "text-basari", zemin: "bg-basari/10", serit: "text-basari" },
};

export interface MetrikProps {
  etiket: string;
  deger: number | string;
  /** Sayinin ne anlama geldigi. Bos birakilmaz. */
  alt?: string;
  ikon?: LucideIcon;
  ton?: Ton;
  /** Verilirse kart tiklanabilir olur ve ilgili filtreli listeye gider. */
  yol?: string;
  sonek?: string;
}

export function Metrik({
  etiket,
  deger,
  alt,
  ikon: Ikon,
  ton = "notr",
  yol,
  sonek,
}: MetrikProps) {
  const t = TON[ton];
  const govde = (
    <>
      <div className="flex items-start justify-between gap-3">
        <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
          {etiket}
        </p>
        {Ikon && (
          <span className={cn("rounded-md p-1.5", t.zemin, t.yazi)}>
            <Ikon className="h-4 w-4" />
          </span>
        )}
      </div>
      <p className="sayisal mt-2 text-3xl font-semibold tracking-tight">
        {deger}
        {sonek && <span className="ml-0.5 text-lg text-muted-foreground">{sonek}</span>}
      </p>
      {alt && <p className="mt-1.5 text-xs leading-relaxed text-muted-foreground">{alt}</p>}
    </>
  );

  const sinif = cn(
    "serit-ust rounded-lg border bg-card p-5 shadow-kart transition-all",
    t.serit,
    yol && "hover:-translate-y-0.5 hover:border-foreground/15 hover:shadow-yukselti",
  );

  return yol ? (
    <Link to={yol} className={cn(sinif, "block")}>
      {govde}
    </Link>
  ) : (
    <div className={sinif}>{govde}</div>
  );
}

export function MetrikSeridi({ children }: { children: React.ReactNode }) {
  return (
    <div className="grid animate-belir-yukari gap-4 sm:grid-cols-2 xl:grid-cols-4">{children}</div>
  );
}
