/** Göreve gömülü prosedür asistanı — V1'in en güçlü iddiası görünür olduğu yer.
 *
 *  İki şeyi aynı ekranda göstermek zorundayız:
 *    · yanıt geldiğinde HER İDDİANIN ATFI (hangi belge, hangi madde, hangi sayfa)
 *    · yanıt gelmediğinde NEDEN gelmediği ve sorunun nereye gittiği
 *
 *  İkincisi birincisinden önemli. "Muhtemelen şöyledir" diyen bir asistan il
 *  sorumlusunu yanlış işlem yapmaya ikna eder; sessiz kalan asistan yalnızca bir
 *  insanın zamanını alır. Bu panel o sessizliği bir hata gibi değil, bir güvence
 *  gibi gösterir. */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BookOpen, MessageCircleQuestion, ShieldAlert, Sparkles } from "lucide-react";
import { useState } from "react";
import { api } from "@/api/istemci";
import type { AsistanYaniti, Atif, Sayfa, SoruGecmisi } from "@/api/tipler";
import { Hata, Yukleniyor } from "@/components/Durumlar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export function AsistanPaneli({ gorevId }: { gorevId: string }) {
  const kuyruk = useQueryClient();
  const [soru, setSoru] = useState("");
  const [sonYanit, setSonYanit] = useState<AsistanYaniti | null>(null);

  const gecmis = useQuery({
    queryKey: ["sorular", gorevId],
    queryFn: () => api.get<Sayfa<SoruGecmisi>>(`/gorevler/${gorevId}/sorular`),
  });

  const sor = useMutation({
    mutationFn: () => api.post<AsistanYaniti>(`/gorevler/${gorevId}/sorular`, { metin: soru }),
    onSuccess: (y) => {
      setSonYanit(y);
      setSoru("");
      kuyruk.invalidateQueries({ queryKey: ["sorular", gorevId] });
      kuyruk.invalidateQueries({ queryKey: ["bildirimler"] });
    },
  });

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <MessageCircleQuestion className="h-4 w-4" /> Prosedür asistanı
        </CardTitle>
        <p className="text-xs text-muted-foreground">
          Yalnızca yürürlükteki kılavuzlardan yanıtlar ve dayandığı maddeyi gösterir.
          Kaynakta karşılığı yoksa <strong>cevap üretmez</strong>, soruyu koordinatöre devreder.
        </p>
      </CardHeader>
      <CardContent className="flex flex-col gap-3">
        <div className="flex gap-2">
          <Input
            value={soru}
            placeholder="Bu görevi kapatmak için hangi kriterler gerekli?"
            onChange={(e) => setSoru(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && soru.trim().length >= 3 && !sor.isPending) sor.mutate();
            }}
          />
          <Button disabled={soru.trim().length < 3 || sor.isPending} onClick={() => sor.mutate()}>
            {sor.isPending ? "…" : "Sor"}
          </Button>
        </div>

        {sor.isError && <Hata hata={sor.error} />}
        {sonYanit && <YanitKarti yanit={sonYanit} />}

        {gecmis.isPending ? (
          <Yukleniyor metin="Geçmiş yükleniyor…" />
        ) : gecmis.isError ? (
          <Hata hata={gecmis.error} />
        ) : gecmis.data.veriler.length === 0 ? (
          <p className="py-3 text-center text-sm text-muted-foreground">
            Bu göreve henüz soru sorulmadı.
          </p>
        ) : (
          <div className="flex flex-col divide-y border-t pt-1">
            {gecmis.data.veriler.map((s) => (
              <div key={s.soru_id} className="flex flex-col gap-1.5 py-3">
                <p className="text-sm font-medium">{s.soru}</p>
                <p className="text-xs text-muted-foreground">
                  {s.soran} · {new Date(s.zaman).toLocaleString("tr-TR")}
                </p>
                {s.durum === "yanitlandi" ? (
                  <>
                    <p className="text-sm text-muted-foreground">{s.metin}</p>
                    <AtifListesi atiflar={s.atiflar} />
                  </>
                ) : (
                  <Badge variant="uyari" className="self-start">
                    Koordinatöre devredildi
                  </Badge>
                )}
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function YanitKarti({ yanit }: { yanit: AsistanYaniti }) {
  // Devir bir hata degil, bir guvence. Kirmizi degil amber gosterilir.
  if (yanit.durum === "devredildi") {
    return (
      <div className="flex flex-col gap-2 rounded-md border border-amber-500/40 bg-amber-50/60 p-3">
        <div className="flex items-center gap-2">
          <ShieldAlert className="h-4 w-4 shrink-0 text-amber-600" />
          <span className="text-sm font-medium">Bu soruya kaynakla cevap veremedim</span>
          <Badge variant="notr" className="ms-auto">
            güven %{Math.round(yanit.guven * 100)}
          </Badge>
        </div>
        <p className="text-sm text-muted-foreground">{yanit.devir_gerekcesi}</p>
        <p className="text-xs text-muted-foreground">
          Soru koordinatör kuyruğuna düştü. Cevaplandığında bildirim alacaksınız — uydurma bir
          cevapla kapatılmadı.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2 rounded-md border bg-muted/40 p-3">
      <div className="flex flex-wrap items-center gap-2">
        <Sparkles className="h-4 w-4 shrink-0 text-sky-600" />
        <span className="text-sm font-medium">Yanıt</span>
        <Badge variant="basari">güven %{Math.round(yanit.guven * 100)}</Badge>
        {/* Kullanici cumlenin nereden geldigini bilmeden guvenemez */}
        <Badge variant="outline" title="Yanıtın nereden geldiği">
          {yanit.uretim_yolu === "model" ? "Yeniden ifade · dayanak doğrulandı" : "Kaynağın kendi cümlesi"}
        </Badge>
      </div>
      <p className="text-sm">{yanit.metin}</p>
      <AtifListesi atiflar={yanit.atiflar} />
      {yanit.celiski_uyarisi && (
        <p className="flex items-start gap-1.5 rounded-md border border-amber-500/40 bg-amber-50/60 p-2 text-xs">
          <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-600" />
          {yanit.celiski_uyarisi}
        </p>
      )}
    </div>
  );
}

/** Her iddiaya atif. Atifsiz yanit gosterilmez. */
function AtifListesi({ atiflar }: { atiflar: Atif[] }) {
  if (atiflar.length === 0) return null;
  return (
    <div className="flex flex-wrap items-center gap-1.5">
      <BookOpen className="h-3.5 w-3.5 text-muted-foreground" />
      {atiflar.map((a) => (
        <Badge key={a.parca_id} variant="outline" className="font-normal">
          {a.belge}
          {a.madde ? ` · ${a.madde}` : ""}
          {a.sayfa ? ` · s.${a.sayfa}` : ""}
        </Badge>
      ))}
    </div>
  );
}
