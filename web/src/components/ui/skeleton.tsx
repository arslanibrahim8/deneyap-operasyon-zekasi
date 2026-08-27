import { cn } from "@/lib/utils";

/** Yukleniyor iskeleti.
 *
 *  Donen carkla degil iskeletle bekletiyoruz: kullanici gelecek icerigin
 *  SEKLINI onceden gorur, ekran yerinden oynamaz. Tabloda bu fark buyuk —
 *  cark kaybolunca satirlar sicriyordu. */
export function Iskelet({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-md bg-muted",
        "after:absolute after:inset-0 after:-translate-x-full after:animate-parilti",
        "after:bg-gradient-to-r after:from-transparent after:via-foreground/[0.06] after:to-transparent",
        className,
      )}
      {...props}
    />
  );
}

export function TabloIskeleti({ satir = 6 }: { satir?: number }) {
  return (
    <div className="space-y-px overflow-hidden rounded-lg border">
      {Array.from({ length: satir }).map((_, i) => (
        <div key={i} className="flex items-center gap-4 bg-card px-4 py-3.5">
          <Iskelet className="h-4 w-4 rounded-full" />
          <Iskelet className="h-4 flex-1" style={{ maxWidth: `${55 - (i % 3) * 12}%` }} />
          <Iskelet className="ml-auto h-5 w-20 rounded-md" />
          <Iskelet className="h-5 w-24 rounded-md" />
        </div>
      ))}
    </div>
  );
}

export function KartIskeleti({ adet = 3 }: { adet?: number }) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {Array.from({ length: adet }).map((_, i) => (
        <div key={i} className="rounded-lg border bg-card p-5">
          <Iskelet className="h-3 w-24" />
          <Iskelet className="mt-3 h-8 w-16" />
          <Iskelet className="mt-3 h-3 w-32" />
        </div>
      ))}
    </div>
  );
}
