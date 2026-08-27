/** İl sorumlusunun açılış ekranı — madde 1, 2, 4.
 *  Sabah tek ekran: ne yapmalıyım. Kapsam sunucuda uygulanır; burada filtre yok.
 *
 *  Bilerek filtre, arama ve sıralama YOK. İl sorumlusu güne başlarken seçim
 *  yapmak istemez, sıradaki işi görmek ister — ekran sıralamayı kendisi
 *  dayatır: geçmiş, yaklaşan, diğerleri. */
import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, CheckCircle2, Clock, ListTodo, Sunrise } from "lucide-react";
import { api } from "@/api/istemci";
import type { GorevOzeti, Sayfa } from "@/api/tipler";
import { Bos, Hata } from "@/components/Durumlar";
import { GorevTablosu } from "@/components/GorevTablosu";
import { SayfaBasligi } from "@/components/SayfaBasligi";
import { Badge } from "@/components/ui/badge";
import { TabloIskeleti } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import { useOturum } from "@/oturum";

export default function BugunNeYapmaliyim() {
  const { ben } = useOturum();
  const sorgu = useQuery({
    queryKey: ["gorevler", "bugun"],
    queryFn: () => api.get<Sayfa<GorevOzeti>>("/gorevler", { boyut: 100 }),
  });

  if (sorgu.isPending)
    return (
      <div>
        <SayfaBasligi ikon={Sunrise} baslik="Bugün ne yapmalıyım" />
        <TabloIskeleti />
      </div>
    );
  if (sorgu.isError) return <Hata hata={sorgu.error} tekrar={() => sorgu.refetch()} />;

  const hepsi = sorgu.data.veriler;
  const acik = hepsi.filter((g) => g.durum !== "tamamlandi");
  const geciken = acik.filter((g) => g.durum === "gecikti");
  const yaklasan = acik.filter((g) => g.durum !== "gecikti" && g.yaklasan_termin);
  const digerleri = acik.filter((g) => g.durum !== "gecikti" && !g.yaklasan_termin);
  const kapanan = hepsi.filter((g) => g.durum === "tamamlandi");

  return (
    <div>
      <SayfaBasligi
        ikon={Sunrise}
        baslik="Bugün ne yapmalıyım"
        aciklama={`${ben?.il} sorumluluk alanınızdaki açık görevler, aciliyet sırasına göre. Yalnızca kendi ilinizin görevleri listelenir — bu kısıt sunucuda uygulanır.`}
        eylem={
          <div className="flex items-center gap-1.5">
            <Badge variant="outline" nokta>
              {acik.length} açık
            </Badge>
            <Badge variant="basari">{kapanan.length} tamamlanmış</Badge>
          </div>
        }
      />

      {acik.length === 0 ? (
        <div className="rounded-lg border bg-card shadow-kart">
          <Bos
            baslik="Açık göreviniz yok"
            oneri="Merkezden yeni görev atandığında burada görünecek ve bildirim alacaksınız."
          />
        </div>
      ) : (
        <div className="flex flex-col gap-5">
          <Bolum
            baslik="Termini geçmiş"
            alt="Bunlar önce kapanmalı. Bu duruma sistem taşıdı, siz değil."
            gorevler={geciken}
            ikon={AlertTriangle}
            ton="tehlike"
          />
          <Bolum
            baslik="Termini yaklaşan"
            alt="T-3 ve T-1 eşiğine gelen görevler; bildirimleri de bunlar üretti."
            gorevler={yaklasan}
            ikon={Clock}
            ton="uyari"
          />
          <Bolum
            baslik="Diğer açık görevler"
            alt="Termini uzak; sırası geldiğinde yukarı taşınacak."
            gorevler={digerleri}
            ikon={ListTodo}
            ton="notr"
          />
          {kapanan.length > 0 && (
            <Bolum
              baslik="Bu dönem tamamladıklarınız"
              alt="Kapanış açıklamaları denetim izinde duruyor ve değiştirilemez."
              gorevler={kapanan.slice(0, 5)}
              ikon={CheckCircle2}
              ton="basari"
              kapali
            />
          )}
        </div>
      )}
    </div>
  );
}

const TON = {
  tehlike: { kenar: "border-destructive/30", yazi: "text-destructive", zemin: "bg-destructive/10" },
  uyari: { kenar: "border-uyari/30", yazi: "text-uyari", zemin: "bg-uyari/10" },
  basari: { kenar: "border-basari/25", yazi: "text-basari", zemin: "bg-basari/10" },
  notr: { kenar: "", yazi: "text-muted-foreground", zemin: "bg-muted" },
} as const;

function Bolum({
  baslik,
  alt,
  gorevler,
  ikon: Ikon,
  ton,
  kapali,
}: {
  baslik: string;
  alt: string;
  gorevler: GorevOzeti[];
  ikon: typeof Clock;
  ton: keyof typeof TON;
  kapali?: boolean;
}) {
  if (gorevler.length === 0) return null;
  const t = TON[ton];
  return (
    <section className={cn("overflow-hidden rounded-lg border bg-card shadow-kart", t.kenar)}>
      <div className="flex items-start gap-3 border-b px-5 py-3.5">
        <span className={cn("rounded-md p-1.5", t.zemin, t.yazi)}>
          <Ikon className="h-4 w-4" />
        </span>
        <div className="min-w-0">
          <h2 className="text-sm font-semibold">
            {baslik} <span className="text-muted-foreground">({gorevler.length})</span>
          </h2>
          {alt && <p className="mt-0.5 text-xs text-muted-foreground">{alt}</p>}
        </div>
      </div>
      <div className={cn("p-5", kapali && "opacity-75")}>
        <GorevTablosu gorevler={gorevler} riskGoster={false} />
      </div>
    </section>
  );
}
