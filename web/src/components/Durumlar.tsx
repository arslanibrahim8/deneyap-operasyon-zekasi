/** Bos / hata / yukleniyor durumlari.
 *
 *  PDF: "cila tasarimdan degil, durum ekranlarindan gelir."
 *
 *  Uc kural:
 *   - Bos ekran "veri yok" demez, NE YAPILACAGINI soyler.
 *   - Yetki hatasi ile ag hatasi ayri gorunur; ikisinin cozumu ayri.
 *   - Ham istisna metni kullaniciya gosterilmez. */
import { AlertTriangle, Inbox, Loader2, RefreshCw, ShieldOff } from "lucide-react";
import { IstekHatasi } from "@/api/istemci";
import { Button } from "@/components/ui/button";

export function Yukleniyor({ metin = "Yükleniyor…" }: { metin?: string }) {
  return (
    <div className="flex items-center justify-center gap-2.5 py-16 text-sm text-muted-foreground">
      <Loader2 className="h-4 w-4 animate-spin text-primary" />
      {metin}
    </div>
  );
}

export function Bos({
  baslik,
  oneri,
  eylem,
}: {
  baslik: string;
  oneri: string;
  eylem?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col items-center gap-3 px-6 py-16 text-center">
      <span className="rounded-xl border bg-muted/50 p-3">
        <Inbox className="h-6 w-6 text-muted-foreground" />
      </span>
      <div>
        <p className="font-medium">{baslik}</p>
        {/* "Veri yok" demek yetmez: ne yapilacagini soyle */}
        <p className="mx-auto mt-1 max-w-sm text-sm leading-relaxed text-muted-foreground">
          {oneri}
        </p>
      </div>
      {eylem}
    </div>
  );
}

export function Hata({ hata, tekrar }: { hata: unknown; tekrar?: () => void }) {
  const yetki = hata instanceof IstekHatasi && hata.yetkiSorunu;
  const mesaj =
    hata instanceof IstekHatasi
      ? hata.hata.mesaj
      : "Sunucuya ulaşılamadı. Bağlantınızı kontrol edin.";

  return (
    <div className="flex flex-col items-center gap-3 px-6 py-16 text-center">
      <span className="rounded-xl border border-destructive/25 bg-destructive/10 p-3 text-destructive">
        {yetki ? <ShieldOff className="h-6 w-6" /> : <AlertTriangle className="h-6 w-6" />}
      </span>
      <div>
        <p className="font-medium">
          {yetki ? "Bu içeriğe erişiminiz yok" : "Bir şeyler ters gitti"}
        </p>
        {/* Ham istisna metni gosterilmez */}
        <p className="mx-auto mt-1 max-w-sm text-sm leading-relaxed text-muted-foreground">
          {mesaj}
        </p>
        {yetki && (
          <p className="mx-auto mt-2 max-w-sm text-xs text-muted-foreground">
            Yetki kontrolü sunucuda yapılır; menüden gizlemek yeterli sayılmaz.
          </p>
        )}
      </div>
      {tekrar && !yetki && (
        <Button variant="outline" size="sm" onClick={tekrar}>
          <RefreshCw className="h-3.5 w-3.5" />
          Tekrar dene
        </Button>
      )}
    </div>
  );
}
