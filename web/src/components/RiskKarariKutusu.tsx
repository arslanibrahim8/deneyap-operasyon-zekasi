/** Risk önerisine karar verme — AI'ın üçüncü freni.
 *
 *  CLAUDE.md: risk skoru bir ÖNERİDİR, "nihai karar koordinatörde, kararı
 *  loglanır". Bu kutu o cümlenin arayüzdeki karşılığı. Karar denetim izine
 *  `risk_karari` tipiyle yazılır; modelin ne önerdiği ile insanın ne yaptığı
 *  sonradan ayrı ayrı okunabilir.
 *
 *  Görev DURUMUNA dokunmaz — durum yalnızca durum makinesinden geçer. */
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Gavel } from "lucide-react";
import { useState } from "react";
import { api } from "@/api/istemci";
import type { Olay } from "@/api/tipler";
import { Hata } from "@/components/Durumlar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

type Karar = "mudahale" | "izle" | "yoksay";

const KARARLAR: { deger: Karar; ad: string; aciklama: string }[] = [
  { deger: "mudahale", ad: "Müdahale et", aciklama: "Öneriye katılıyorum, aksiyona geçiyorum" },
  { deger: "izle", ad: "İzlemede bırak", aciklama: "Şimdilik takip ediyorum" },
  { deger: "yoksay", ad: "Yoksay", aciklama: "Bu skor bu görev için yanıltıcı" },
];

export function RiskKarariKutusu({ gorevId }: { gorevId: string | number }) {
  const kuyruk = useQueryClient();
  const [karar, setKarar] = useState<Karar | null>(null);
  const [gerekce, setGerekce] = useState("");
  const [yazildi, setYazildi] = useState(false);

  const gonder = useMutation({
    mutationFn: () => api.post<Olay>(`/gorevler/${gorevId}/risk/karar`, { karar, gerekce }),
    onSuccess: () => {
      setYazildi(true);
      setKarar(null);
      setGerekce("");
      kuyruk.invalidateQueries({ queryKey: ["olaylar", String(gorevId)] });
    },
  });

  if (yazildi) {
    return (
      <div className="rounded-md border border-emerald-500/40 bg-emerald-50/60 p-2.5 text-sm">
        Kararınız denetim izine yazıldı. Zaman çizelgesinde görünür.
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2 border-t pt-3">
      <p className="flex items-center gap-1.5 text-xs font-medium">
        <Gavel className="h-3.5 w-3.5" /> Kararınız
        <Badge variant="outline" className="ms-auto font-normal">
          denetim izine yazılır
        </Badge>
      </p>
      <div className="flex flex-wrap gap-1.5">
        {KARARLAR.map((k) => (
          <Button
            key={k.deger}
            size="sm"
            variant={karar === k.deger ? "default" : "outline"}
            title={k.aciklama}
            onClick={() => setKarar(k.deger)}
          >
            {k.ad}
          </Button>
        ))}
      </div>
      {karar && (
        <>
          {/* Skoru gerekcesiz uretmiyoruz; skora gerekcesiz karar da verilmez */}
          <Input
            placeholder="Neden? (zorunlu)"
            value={gerekce}
            onChange={(e) => setGerekce(e.target.value)}
          />
          {gonder.isError && <Hata hata={gonder.error} />}
          <Button
            size="sm"
            className="self-start"
            disabled={gerekce.trim().length < 3 || gonder.isPending}
            onClick={() => gonder.mutate()}
          >
            {gonder.isPending ? "Yazılıyor…" : "Kararı kaydet"}
          </Button>
        </>
      )}
    </div>
  );
}
