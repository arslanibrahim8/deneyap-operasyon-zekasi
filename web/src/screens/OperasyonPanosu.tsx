/** Operasyon panosu — madde 4, 6. Merkez + Koordinatör + Yetkili Yönetici.
 *  Risk sirali liste: gecikmeyi olduktan sonra degil, olmadan once gormek. */
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { api } from "@/api/istemci";
import type { Durum, GorevOzeti, Sayfa } from "@/api/tipler";
import { Bos, Hata, Yukleniyor } from "@/components/Durumlar";
import { GorevTablosu } from "@/components/GorevTablosu";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

const DURUMLAR: { deger: Durum | ""; ad: string }[] = [
  { deger: "", ad: "Tümü" },
  { deger: "bekliyor", ad: "Bekliyor" },
  { deger: "devam_ediyor", ad: "Devam Ediyor" },
  { deger: "gecikti", ad: "Gecikti" },
  { deger: "tamamlandi", ad: "Tamamlandı" },
];

export default function OperasyonPanosu() {
  const [durum, setDurum] = useState<Durum | "">("");
  const [il, setIl] = useState("");
  const [riskli, setRiskli] = useState(false);
  const [sayfa, setSayfa] = useState(1);

  const sorgu = useQuery({
    queryKey: ["gorevler", { durum, il, riskli, sayfa }],
    queryFn: () =>
      api.get<Sayfa<GorevOzeti>>("/gorevler", {
        durum: durum || undefined,
        il: il || undefined,
        riskli: riskli || undefined,
        sayfa,
        boyut: 25,
      }),
  });

  const ozet = useQuery({
    queryKey: ["gorevler-ozet"],
    queryFn: async () => {
      const [gecikti, riskliler, acik] = await Promise.all([
        api.get<Sayfa<GorevOzeti>>("/gorevler", { durum: "gecikti", boyut: 1 }),
        api.get<Sayfa<GorevOzeti>>("/gorevler", { riskli: true, boyut: 1 }),
        api.get<Sayfa<GorevOzeti>>("/gorevler", { durum: "devam_ediyor", boyut: 1 }),
      ]);
      return { gecikti: gecikti.toplam, riskli: riskliler.toplam, acik: acik.toplam };
    },
  });

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h1 className="text-xl font-semibold tracking-tight">Operasyon Panosu</h1>
        <p className="text-sm text-muted-foreground">
          Risk sıralı liste. En üstteki görevler henüz gecikmedi — gerekçesi görev detayında.
        </p>
      </div>

      <div className="grid gap-3 sm:grid-cols-3">
        <MetrikKarti baslik="Geciken görev" deger={ozet.data?.gecikti} vurgu="destructive" />
        <MetrikKarti baslik="Riskli (henüz gecikmemiş)" deger={ozet.data?.riskli} vurgu="uyari" />
        <MetrikKarti baslik="Devam eden" deger={ozet.data?.acik} />
      </div>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Görevler</CardTitle>
          <div className="flex flex-wrap items-center gap-2 pt-2">
            {DURUMLAR.map((d) => (
              <Button key={d.deger} size="sm" variant={durum === d.deger ? "default" : "outline"}
                onClick={() => { setDurum(d.deger); setSayfa(1); }}>
                {d.ad}
              </Button>
            ))}
            <Button size="sm" variant={riskli ? "destructive" : "outline"}
              onClick={() => { setRiskli((v) => !v); setSayfa(1); }}>
              Yalnızca riskli
            </Button>
            <Input className="h-9 w-40" placeholder="İl ara…" value={il}
              onChange={(e) => { setIl(e.target.value); setSayfa(1); }} />
          </div>
        </CardHeader>
        <CardContent>
          {sorgu.isPending ? (
            <Yukleniyor />
          ) : sorgu.isError ? (
            <Hata hata={sorgu.error} tekrar={() => sorgu.refetch()} />
          ) : sorgu.data.veriler.length === 0 ? (
            <Bos baslik="Bu filtrelerle görev bulunamadı"
              oneri="Filtreleri gevşetin veya 'Tümü' seçeneğine dönün." />
          ) : (
            <>
              <GorevTablosu gorevler={sorgu.data.veriler} riskGoster />
              <div className="flex items-center justify-between pt-4 text-sm text-muted-foreground">
                <span>{sorgu.data.toplam} görev · sayfa {sorgu.data.sayfa}</span>
                <div className="flex gap-2">
                  <Button size="sm" variant="outline" disabled={sayfa === 1} onClick={() => setSayfa((s) => s - 1)}>
                    Önceki
                  </Button>
                  <Button size="sm" variant="outline"
                    disabled={sayfa * sorgu.data.boyut >= sorgu.data.toplam}
                    onClick={() => setSayfa((s) => s + 1)}>
                    Sonraki
                  </Button>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function MetrikKarti({ baslik, deger, vurgu }: { baslik: string; deger?: number; vurgu?: "destructive" | "uyari" }) {
  return (
    <Card>
      <CardContent className="pt-6">
        <p className="text-xs text-muted-foreground">{baslik}</p>
        <p className={
          vurgu === "destructive" ? "text-2xl font-semibold text-destructive"
          : vurgu === "uyari" ? "text-2xl font-semibold text-amber-600"
          : "text-2xl font-semibold"
        }>
          {deger ?? "—"}
        </p>
      </CardContent>
    </Card>
  );
}
