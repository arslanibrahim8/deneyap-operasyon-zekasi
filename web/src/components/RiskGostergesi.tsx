/** Risk skoru gostergesi — skor ve GEREKCESI birlikte.
 *
 *  Kara kutu skor kabul edilmez (kabul kriteri 6.4). Bu yuzden gerekce cumlesi
 *  gostergenin yaninda bir ipucu degil, ana govdesidir: sayi kucuk, cumle buyuk.
 *  Skoru gerekcesiz gosteren bir bilesen bu depoda yoktur. */
import { Info } from "lucide-react";
import { cn } from "@/lib/utils";

function seviye(skor: number) {
  if (skor >= 70) return { ad: "Yüksek", renk: "text-destructive", cizgi: "bg-destructive" };
  if (skor >= 40) return { ad: "Orta", renk: "text-uyari", cizgi: "bg-uyari" };
  return { ad: "Düşük", renk: "text-basari", cizgi: "bg-basari" };
}

export function RiskGostergesi({
  skor,
  gerekce,
  baslik = "Risk skoru",
  hesapZamani,
}: {
  skor: number;
  gerekce: string;
  baslik?: string;
  hesapZamani?: string | null;
}) {
  const s = seviye(skor);
  return (
    <div className="rounded-lg border bg-card p-5 shadow-kart">
      <div className="flex items-baseline justify-between gap-3">
        <h3 className="text-sm font-semibold">{baslik}</h3>
        <span className={cn("text-xs font-medium", s.renk)}>{s.ad}</span>
      </div>

      <div className="mt-3 flex items-end gap-3">
        <span className={cn("sayisal text-4xl font-semibold leading-none", s.renk)}>{skor}</span>
        <span className="pb-1 text-xs text-muted-foreground">/ 100</span>
      </div>

      <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-muted">
        <div
          className={cn("h-full rounded-full transition-[width] duration-700", s.cizgi)}
          style={{ width: `${Math.min(Math.max(skor, 0), 100)}%` }}
        />
      </div>

      {/* Gostergenin asil icerigi burasi */}
      <p className="mt-4 border-l-2 border-primary/40 pl-3 text-sm leading-relaxed">{gerekce}</p>

      <p className="mt-3 flex items-start gap-1.5 text-xs text-muted-foreground">
        <Info className="mt-px h-3.5 w-3.5 shrink-0" />
        <span>
          Skor bir <b className="font-medium text-foreground">öneridir</b>, karar değildir. Nihai
          karar koordinatörde; verdiği karar denetim izine yazılır.
          {hesapZamani && (
            <> Son hesap: {new Date(hesapZamani).toLocaleString("tr-TR")}.</>
          )}
        </span>
      </p>
    </div>
  );
}

/** Tablo icinde kullanilan ince surum. */
export function RiskCubugu({ skor }: { skor: number }) {
  const s = seviye(skor);
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-14 overflow-hidden rounded-full bg-muted">
        <div className={cn("h-full", s.cizgi)} style={{ width: `${Math.min(skor, 100)}%` }} />
      </div>
      <span className={cn("sayisal text-xs font-medium", s.renk)}>{skor}</span>
    </div>
  );
}
