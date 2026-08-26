/** Bos / hata / yukleniyor durumlari.
 *  PDF: "cila tasarimdan degil, durum ekranlarindan gelir." */
import { AlertTriangle, Inbox, Loader2, ShieldOff } from "lucide-react";
import { IstekHatasi } from "@/api/istemci";
import { Button } from "@/components/ui/button";

export function Yukleniyor({ metin = "Yükleniyor…" }: { metin?: string }) {
  return (
    <div className="flex items-center justify-center gap-2 py-16 text-sm text-muted-foreground">
      <Loader2 className="h-4 w-4 animate-spin" />
      {metin}
    </div>
  );
}

export function Bos({ baslik, oneri }: { baslik: string; oneri: string }) {
  return (
    <div className="flex flex-col items-center gap-2 py-16 text-center">
      <Inbox className="h-8 w-8 text-muted-foreground/60" />
      <p className="font-medium">{baslik}</p>
      {/* "Veri yok" demek yetmez: ne yapilacagini soyle */}
      <p className="max-w-sm text-sm text-muted-foreground">{oneri}</p>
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
    <div className="flex flex-col items-center gap-3 py-16 text-center">
      {yetki ? (
        <ShieldOff className="h-8 w-8 text-destructive/70" />
      ) : (
        <AlertTriangle className="h-8 w-8 text-destructive/70" />
      )}
      <p className="font-medium">{yetki ? "Bu içeriğe erişiminiz yok" : "Bir şeyler ters gitti"}</p>
      {/* Ham istisna metni gosterilmez */}
      <p className="max-w-sm text-sm text-muted-foreground">{mesaj}</p>
      {tekrar && !yetki && (
        <Button variant="outline" size="sm" onClick={tekrar}>
          Tekrar dene
        </Button>
      )}
    </div>
  );
}
