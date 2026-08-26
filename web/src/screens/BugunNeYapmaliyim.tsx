/** İl sorumlusunun açılış ekranı — madde 1, 2, 4.
 *  Sabah tek ekran: ne yapmalıyım. Kapsam sunucuda uygulanır; burada filtre yok. */
import { useQuery } from "@tanstack/react-query";
import { api } from "@/api/istemci";
import type { GorevOzeti, Sayfa } from "@/api/tipler";
import { Bos, Hata, Yukleniyor } from "@/components/Durumlar";
import { GorevTablosu } from "@/components/GorevTablosu";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useOturum } from "@/oturum";

export default function BugunNeYapmaliyim() {
  const { ben } = useOturum();
  const sorgu = useQuery({
    queryKey: ["gorevler", "bugun"],
    queryFn: () => api.get<Sayfa<GorevOzeti>>("/gorevler", { boyut: 100 }),
  });

  if (sorgu.isPending) return <Yukleniyor />;
  if (sorgu.isError) return <Hata hata={sorgu.error} tekrar={() => sorgu.refetch()} />;

  const hepsi = sorgu.data.veriler;
  const acik = hepsi.filter((g) => g.durum !== "tamamlandi");
  const geciken = acik.filter((g) => g.durum === "gecikti");
  const yaklasan = acik.filter((g) => g.durum !== "gecikti" && g.yaklasan_termin);
  const digerleri = acik.filter((g) => g.durum !== "gecikti" && !g.yaklasan_termin);
  const kapanan = hepsi.filter((g) => g.durum === "tamamlandi");

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h1 className="text-xl font-semibold tracking-tight">Bugün ne yapmalıyım</h1>
        <p className="text-sm text-muted-foreground">
          {ben?.il} · {acik.length} açık görev, {kapanan.length} tamamlanmış
        </p>
      </div>

      {acik.length === 0 ? (
        <Bos baslik="Açık göreviniz yok"
          oneri="Merkezden yeni görev atandığında burada görünecek ve bildirim alacaksınız." />
      ) : (
        <>
          <Bolum baslik="Termini geçmiş" alt="Bunlar önce kapanmalı." gorevler={geciken} vurgu />
          <Bolum baslik="Termini yaklaşan" alt="T-3 ve T-1 işaretli görevler." gorevler={yaklasan} />
          <Bolum baslik="Diğer açık görevler" alt="" gorevler={digerleri} />
        </>
      )}
    </div>
  );
}

function Bolum({ baslik, alt, gorevler, vurgu }: {
  baslik: string; alt: string; gorevler: GorevOzeti[]; vurgu?: boolean;
}) {
  if (gorevler.length === 0) return null;
  return (
    <Card className={vurgu ? "border-destructive/40" : undefined}>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">
          {baslik} <span className="text-muted-foreground">({gorevler.length})</span>
        </CardTitle>
        {alt && <p className="text-sm text-muted-foreground">{alt}</p>}
      </CardHeader>
      <CardContent>
        <GorevTablosu gorevler={gorevler} riskGoster={false} />
      </CardContent>
    </Card>
  );
}
