/** Operasyon panosu — madde 4, 6. Merkez + Koordinatör + Yetkili Yönetici.
 *  Risk sirali liste: gecikmeyi olduktan sonra degil, olmadan once gormek. */
import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  CheckCircle2,
  ClockAlert,
  LayoutDashboard,
  PlayCircle,
  Search,
  X,
} from "lucide-react";
import { useState } from "react";
import { api } from "@/api/istemci";
import type { Durum, GorevOzeti, Sayfa } from "@/api/tipler";
import { Bos, Hata } from "@/components/Durumlar";
import { GorevTablosu } from "@/components/GorevTablosu";
import { Metrik, MetrikSeridi } from "@/components/Metrikler";
import { BolumBasligi, SayfaBasligi } from "@/components/SayfaBasligi";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { KartIskeleti, TabloIskeleti } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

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

  const sifirla = () => {
    setDurum("");
    setIl("");
    setRiskli(false);
    setSayfa(1);
  };
  const filtreVar = durum !== "" || il !== "" || riskli;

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
      const [gecikti, riskliler, acik, tamam] = await Promise.all([
        api.get<Sayfa<GorevOzeti>>("/gorevler", { durum: "gecikti", boyut: 1 }),
        api.get<Sayfa<GorevOzeti>>("/gorevler", { riskli: true, boyut: 1 }),
        api.get<Sayfa<GorevOzeti>>("/gorevler", { durum: "devam_ediyor", boyut: 1 }),
        api.get<Sayfa<GorevOzeti>>("/gorevler", { durum: "tamamlandi", boyut: 1 }),
      ]);
      return {
        gecikti: gecikti.toplam,
        riskli: riskliler.toplam,
        acik: acik.toplam,
        tamamlandi: tamam.toplam,
      };
    },
  });

  const d = ozet.data;

  return (
    <div>
      <SayfaBasligi
        ikon={LayoutDashboard}
        baslik="Operasyon Panosu"
        aciklama="Risk sıralı liste. En üstteki görevler henüz gecikmedi — neden riskli oldukları görev detayında gerekçe cümlesiyle yazıyor."
      />

      {ozet.isPending ? (
        <KartIskeleti adet={4} />
      ) : (
        <MetrikSeridi>
          <Metrik
            etiket="Geciken görev"
            deger={d?.gecikti ?? "—"}
            alt="Termini geçmiş ve kapanmamış. Bu geçişi sistem yaptı, kullanıcı değil."
            ikon={AlertTriangle}
            ton="tehlike"
          />
          <Metrik
            etiket="Riskli"
            deger={d?.riskli ?? "—"}
            alt="Henüz gecikmedi ama gecikme öngörülüyor. Ürünün asıl işi bu sayı."
            ikon={ClockAlert}
            ton="uyari"
          />
          <Metrik
            etiket="Devam eden"
            deger={d?.acik ?? "—"}
            alt="Bir il sorumlusu üzerinde açık ve çalışılıyor."
            ikon={PlayCircle}
            ton="vurgu"
          />
          <Metrik
            etiket="Tamamlanan"
            deger={d?.tamamlandi ?? "—"}
            alt="Zorunlu kabul kriterleri karşılanarak kapatıldı."
            ikon={CheckCircle2}
            ton="basari"
          />
        </MetrikSeridi>
      )}

      <div className="mt-6 overflow-hidden rounded-lg border bg-card shadow-kart">
        <BolumBasligi
          baslik="Görevler"
          not={
            sorgu.data
              ? `${sorgu.data.toplam} kayıt · en riskli üstte`
              : "Kapsam filtresi sunucuda uygulanır"
          }
          eylem={
            filtreVar ? (
              <Button variant="ghost" size="sm" onClick={sifirla}>
                <X className="h-3.5 w-3.5" />
                Filtreleri temizle
              </Button>
            ) : undefined
          }
        />

        <div className="flex flex-wrap items-center gap-1.5 border-b bg-muted/30 px-5 py-3">
          {DURUMLAR.map((x) => (
            <button
              key={x.deger}
              type="button"
              onClick={() => {
                setDurum(x.deger);
                setSayfa(1);
              }}
              className={cn(
                "rounded-md border px-2.5 py-1 text-xs font-medium transition-colors",
                durum === x.deger
                  ? "border-primary/40 bg-primary/10 text-primary"
                  : "border-transparent text-muted-foreground hover:bg-accent",
              )}
            >
              {x.ad}
            </button>
          ))}

          <span className="mx-1 h-4 w-px bg-border" />

          <button
            type="button"
            onClick={() => {
              setRiskli((v) => !v);
              setSayfa(1);
            }}
            className={cn(
              "rounded-md border px-2.5 py-1 text-xs font-medium transition-colors",
              riskli
                ? "border-uyari/40 bg-uyari/10 text-uyari"
                : "border-transparent text-muted-foreground hover:bg-accent",
            )}
          >
            Yalnızca riskli
          </button>

          <div className="relative ml-auto">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
            <Input
              className="h-8 w-44 pl-8 text-xs"
              placeholder="İl ara…"
              value={il}
              onChange={(e) => {
                setIl(e.target.value);
                setSayfa(1);
              }}
            />
          </div>
        </div>

        <div className="p-5">
          {sorgu.isPending ? (
            <TabloIskeleti />
          ) : sorgu.isError ? (
            <Hata hata={sorgu.error} tekrar={() => sorgu.refetch()} />
          ) : sorgu.data.veriler.length === 0 ? (
            <Bos
              baslik="Bu filtrelerle görev bulunamadı"
              oneri="Filtreleri gevşetin veya 'Tümü' seçeneğine dönün."
            />
          ) : (
            <>
              <GorevTablosu gorevler={sorgu.data.veriler} riskGoster />
              <div className="flex items-center justify-between pt-4 text-xs text-muted-foreground">
                <span className="sayisal">
                  {sorgu.data.toplam} görev · sayfa {sorgu.data.sayfa}
                </span>
                <div className="flex gap-2">
                  <Button
                    size="sm"
                    variant="outline"
                    disabled={sayfa === 1}
                    onClick={() => setSayfa((s) => s - 1)}
                  >
                    Önceki
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    disabled={sayfa * sorgu.data.boyut >= sorgu.data.toplam}
                    onClick={() => setSayfa((s) => s + 1)}
                  >
                    Sonraki
                  </Button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
