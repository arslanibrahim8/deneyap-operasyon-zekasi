/** Sayfa basligi — her ekranin ilk satiri.
 *
 *  `aciklama` sus degil: bu ekranin NE ISE YARADIGINI soyler. Juri ekrani
 *  ilk kez goruyor ve "burada ne yapiyorum" sorusunu bir cumleyle cevaplamak
 *  gezinme menusunden daha hizli. */
import type { LucideIcon } from "lucide-react";

export function SayfaBasligi({
  baslik,
  aciklama,
  ikon: Ikon,
  eylem,
}: {
  baslik: string;
  aciklama?: string;
  ikon?: LucideIcon;
  eylem?: React.ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
      <div className="flex items-start gap-3">
        {Ikon && (
          <span className="mt-0.5 rounded-lg border bg-card p-2 text-primary shadow-kart">
            <Ikon className="h-5 w-5" />
          </span>
        )}
        <div>
          <h1 className="text-xl font-semibold tracking-tight">{baslik}</h1>
          {aciklama && (
            <p className="mt-1 max-w-2xl text-sm leading-relaxed text-muted-foreground">
              {aciklama}
            </p>
          )}
        </div>
      </div>
      {eylem && <div className="flex shrink-0 items-center gap-2">{eylem}</div>}
    </div>
  );
}

/** Kart icindeki bolum basligi. */
export function BolumBasligi({
  baslik,
  not,
  eylem,
}: {
  baslik: string;
  not?: string;
  eylem?: React.ReactNode;
}) {
  return (
    <div className="flex items-center justify-between gap-3 border-b px-5 py-3.5">
      <div>
        <h2 className="text-sm font-semibold">{baslik}</h2>
        {not && <p className="mt-0.5 text-xs text-muted-foreground">{not}</p>}
      </div>
      {eylem}
    </div>
  );
}
