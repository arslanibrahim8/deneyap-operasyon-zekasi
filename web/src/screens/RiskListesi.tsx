/** Risk listesi — koordinatörün açılış ekranı (kabul kriteri 1.1).
 *
 *  Buradaki sıra tez cümlesinin kendisi: liste "gecikmiş görevler" değil,
 *  "henüz gecikmemiş ama gecikeceği öngörülen görevler". Gecikmişi görmek
 *  için rapor yeter; müdahale penceresi bu listede.
 *
 *  Skor bir ÖNERİDİR. Her satır gerekçesini yanında taşır; nihai karar
 *  koordinatördedir. */
import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, ArrowRight, Inbox, ShieldAlert } from "lucide-react";
import { Link } from "react-router-dom";
import { api } from "@/api/istemci";
import { SayfaBasligi } from "@/components/SayfaBasligi";
import type { Devir, GorevOzeti, OzetRaporu, Risk, Sayfa } from "@/api/tipler";
import { Bos, Hata, Yukleniyor } from "@/components/Durumlar";
import { DurumRozeti, OncelikRozeti, TerminRozeti } from "@/components/Rozetler";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function RiskListesi() {
  const riskliler = useQuery({
    queryKey: ["gorevler", "riskli"],
    queryFn: () => api.get<Sayfa<GorevOzeti>>("/gorevler", { riskli: true, boyut: 25 }),
  });

  // Ozet raporu il bazinda toplulastirmayi zaten hesapliyor; burada tekrar edilmez.
  const ozet = useQuery({
    queryKey: ["raporlar-ozet"],
    queryFn: () => api.get<OzetRaporu>("/raporlar/ozet"),
  });

  const devirler = useQuery({
    queryKey: ["devirler", "acik"],
    queryFn: () => api.get<Sayfa<Devir>>("/devirler", { yalnizca_acik: true, boyut: 5 }),
  });

  return (
    <div className="flex flex-col gap-5">
      <div>
        <SayfaBasligi
          ikon={ShieldAlert}
          baslik="Risk Listesi"
          aciklama="Bu görevler henüz gecikmedi. Skor bir öneridir; her satırın gerekçesi yanındadır, kararı siz verirsiniz ve verdiğiniz karar denetim izine yazılır."
        />
      </div>

      <div className="grid gap-3 sm:grid-cols-3">
        <Metrik baslik="Riskli görev" deger={riskliler.data?.toplam} vurgu="uyari" />
        <Metrik baslik="Geciken" deger={ozet.data?.geciken} vurgu="destructive" />
        <Metrik baslik="Bekleyen devir" deger={ozet.data?.acik_devir} />
      </div>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Riskli görevler ve gerekçeleri</CardTitle>
        </CardHeader>
        <CardContent>
          {riskliler.isPending ? (
            <Yukleniyor />
          ) : riskliler.isError ? (
            <Hata hata={riskliler.error} tekrar={() => riskliler.refetch()} />
          ) : riskliler.data.veriler.length === 0 ? (
            <Bos
              baslik="Risk eşiğini aşan görev yok"
              oneri="Termin taraması her 15 dakikada bir çalışıyor. Skorlar bir sonraki taramada tazelenecek."
            />
          ) : (
            <div className="flex flex-col divide-y">
              {riskliler.data.veriler.map((g) => (
                <RiskSatiri key={g.id} gorev={g} />
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {(ozet.data?.en_riskli_iller.length ?? 0) > 0 && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">İl bazında yoğunlaşma</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col divide-y">
            {ozet.data!.en_riskli_iller.slice(0, 6).map((i) => (
              <div key={i.birim_id} className="flex items-start gap-3 py-2.5">
                <Badge variant={i.risk_skoru >= 40 ? "destructive" : "notr"} className="mt-0.5 shrink-0">
                  {i.il} · {i.risk_skoru}
                </Badge>
                <p className="text-sm text-muted-foreground">{i.gerekce}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader className="flex-row items-center justify-between space-y-0 pb-3">
          <CardTitle className="text-base">Yanıtlanamayan sorular</CardTitle>
          <Button asChild size="sm" variant="outline">
            <Link to="/devirler">
              Kuyruğa git <ArrowRight className="ml-1 h-3.5 w-3.5" />
            </Link>
          </Button>
        </CardHeader>
        <CardContent>
          {devirler.isPending ? (
            <Yukleniyor />
          ) : devirler.isError ? (
            <Hata hata={devirler.error} />
          ) : devirler.data.veriler.length === 0 ? (
            <p className="flex items-center justify-center gap-2 py-8 text-sm text-muted-foreground">
              <Inbox className="h-4 w-4" /> Kuyrukta bekleyen soru yok.
            </p>
          ) : (
            <div className="flex flex-col divide-y">
              {devirler.data.veriler.map((d) => (
                <Link key={d.id} to="/devirler" className="py-2.5 hover:bg-accent/40">
                  <p className="text-sm">{d.soru_metni}</p>
                  <p className="text-xs text-muted-foreground">
                    {d.soran_il} · {d.gorev_basligi}
                  </p>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

/** Tek satir: gorev + GEREKCE. Gerekce ayri bir istek gerektirir cunku
 *  liste ucu skoru verir, cumleyi vermez — kara kutu skor gostermemek icin
 *  cumle gelene kadar "hesaplanıyor" yazar. */
function RiskSatiri({ gorev }: { gorev: GorevOzeti }) {
  const risk = useQuery({
    queryKey: ["risk", gorev.id],
    queryFn: () => api.get<Risk>(`/gorevler/${gorev.id}/risk`),
    staleTime: 60_000,
  });

  return (
    <div className="flex flex-col gap-2 py-3">
      <div className="flex flex-wrap items-center gap-2">
        <Link to={`/gorev/${gorev.id}`} className="font-medium hover:underline">
          {gorev.baslik}
        </Link>
        <span className="text-sm text-muted-foreground">
          {gorev.il} · {gorev.sorumlu_ad}
        </span>
        <div className="ml-auto flex items-center gap-2">
          <DurumRozeti durum={gorev.durum} />
          <OncelikRozeti oncelik={gorev.oncelik} />
          <TerminRozeti gorev={gorev} />
          <Badge variant="destructive">Risk {gorev.risk_skoru}</Badge>
        </div>
      </div>
      <p className="flex items-start gap-1.5 text-sm text-muted-foreground">
        <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-uyari" />
        {risk.data?.gerekce_metni ?? "Gerekçe hesaplanıyor…"}
      </p>
    </div>
  );
}

function Metrik({
  baslik,
  deger,
  vurgu,
}: {
  baslik: string;
  deger?: number;
  vurgu?: "destructive" | "uyari";
}) {
  return (
    <Card>
      <CardContent className="pt-6">
        <p className="text-xs text-muted-foreground">{baslik}</p>
        <p
          className={
            vurgu === "destructive"
              ? "text-2xl font-semibold text-destructive"
              : vurgu === "uyari"
                ? "text-2xl font-semibold text-uyari"
                : "text-2xl font-semibold"
          }
        >
          {deger ?? "—"}
        </p>
      </CardContent>
    </Card>
  );
}
