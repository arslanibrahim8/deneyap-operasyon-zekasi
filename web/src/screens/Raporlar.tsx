/** Yönetici rapor sekmesi — yetkili yöneticinin açılış ekranı (kabul kriteri 1.1).
 *
 *  İki sekme: özet ve denetim izi. Denetim izi YALNIZCA bu roldedir — kriter 1.2
 *  il sorumlusu jetonuyla bu uca gidildiğinde 403 bekliyor, backend reddediyor.
 *
 *  Hiçbir sayı burada hesaplanmaz; hepsi /raporlar/ozet'ten gelir. İki yerde
 *  hesaplanan sayı er geç ikiye ayrılır. */
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";
import { ClipboardList } from "lucide-react";
import { api } from "@/api/istemci";
import { SayfaBasligi } from "@/components/SayfaBasligi";
import type { DenetimSatiri, OzetRaporu, Sayfa } from "@/api/tipler";
import { Bos, Hata, Yukleniyor } from "@/components/Durumlar";
import { DurumRozeti } from "@/components/Rozetler";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

type Sekme = "ozet" | "denetim";

export default function Raporlar() {
  const [sekme, setSekme] = useState<Sekme>("ozet");

  return (
    <div className="flex flex-col gap-5">
      <div>
        <SayfaBasligi
          ikon={ClipboardList}
          baslik="Raporlar"
          aciklama="Her sayı görev tablosundan sayılır; tahmin yok. Denetim izi append-only bir tablodan okunur — silinemez ve düzeltilemez."
        />
      </div>

      <div className="flex gap-2">
        <Button size="sm" variant={sekme === "ozet" ? "default" : "outline"} onClick={() => setSekme("ozet")}>
          Operasyon özeti
        </Button>
        <Button size="sm" variant={sekme === "denetim" ? "default" : "outline"} onClick={() => setSekme("denetim")}>
          Denetim izi
        </Button>
      </div>

      {sekme === "ozet" ? <Ozet /> : <DenetimIzi />}
    </div>
  );
}

function Ozet() {
  const sorgu = useQuery({
    queryKey: ["raporlar-ozet"],
    queryFn: () => api.get<OzetRaporu>("/raporlar/ozet"),
  });

  if (sorgu.isPending) return <Yukleniyor metin="Rapor hazırlanıyor…" />;
  if (sorgu.isError) return <Hata hata={sorgu.error} tekrar={() => sorgu.refetch()} />;
  const d = sorgu.data;

  return (
    <div className="flex flex-col gap-5">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Metrik baslik="Toplam görev" deger={d.toplam_gorev} />
        <Metrik baslik="Tamamlanma" deger={`%${Math.round(d.tamamlanma_orani * 100)}`} />
        <Metrik baslik="Geciken" deger={d.geciken} vurgu="destructive" />
        <Metrik baslik="Riskli (henüz gecikmemiş)" deger={d.riskli} vurgu="uyari" />
      </div>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Brifing</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col divide-y">
          {d.brifing.map((b) => (
            <div key={b.baslik} className="py-2.5">
              <p className="text-sm font-medium">{b.baslik}</p>
              <p className="text-sm text-muted-foreground">{b.icerik}</p>
            </div>
          ))}
        </CardContent>
      </Card>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Durum dağılımı</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-2.5">
            <Cubuk ad="Bekliyor" deger={d.durum_dagilimi.bekliyor} toplam={d.toplam_gorev} renk="bg-muted-foreground" />
            <Cubuk ad="Devam Ediyor" deger={d.durum_dagilimi.devam_ediyor} toplam={d.toplam_gorev} renk="bg-bilgi" />
            <Cubuk ad="Tamamlandı" deger={d.durum_dagilimi.tamamlandi} toplam={d.toplam_gorev} renk="bg-basari" />
            <Cubuk ad="Gecikti" deger={d.durum_dagilimi.gecikti} toplam={d.toplam_gorev} renk="bg-destructive" />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">En riskli iller</CardTitle>
          </CardHeader>
          <CardContent>
            {d.en_riskli_iller.length === 0 ? (
              <Bos baslik="Risk işareti yok" oneri="Gecikme veya risk eşiğini aşan il bulunmuyor." />
            ) : (
              <div className="flex flex-col divide-y">
                {d.en_riskli_iller.slice(0, 6).map((i) => (
                  <div key={i.birim_id} className="flex items-start gap-3 py-2.5">
                    <Badge
                      variant={i.risk_skoru >= 40 ? "destructive" : i.risk_skoru >= 20 ? "uyari" : "notr"}
                      className="mt-0.5 shrink-0"
                    >
                      {i.il} · {i.risk_skoru}
                    </Badge>
                    {/* Kara kutu skor kabul edilmez: cumle skorun yaninda durur */}
                    <p className="text-sm text-muted-foreground">{i.gerekce}</p>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function DenetimIzi() {
  const [sayfa, setSayfa] = useState(1);
  const sorgu = useQuery({
    queryKey: ["denetim-izi", sayfa],
    queryFn: () => api.get<Sayfa<DenetimSatiri>>("/raporlar/denetim-izi", { sayfa, boyut: 25 }),
  });

  if (sorgu.isPending) return <Yukleniyor />;
  if (sorgu.isError) return <Hata hata={sorgu.error} tekrar={() => sorgu.refetch()} />;
  if (sorgu.data.veriler.length === 0)
    return <Bos baslik="Denetim izinde kayıt yok" oneri="Görevlerde durum değişikliği oldukça buraya yazılır." />;

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">
          Denetim izi{" "}
          <span className="font-normal text-muted-foreground">· {sorgu.data.toplam} kayıt · append-only</span>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Zaman</TableHead>
                <TableHead>Kim</TableHead>
                <TableHead>Görev</TableHead>
                <TableHead>İl</TableHead>
                <TableHead>Geçiş</TableHead>
                <TableHead>Açıklama</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {sorgu.data.veriler.map((o) => (
                <TableRow key={o.id}>
                  <TableCell className="whitespace-nowrap text-xs text-muted-foreground">
                    {new Date(o.zaman).toLocaleString("tr-TR")}
                  </TableCell>
                  <TableCell className="whitespace-nowrap">
                    {/* aktor_id NULL ise "Sistem" — zamanlanmis is */}
                    {o.aktor_ad === "Sistem" ? (
                      <Badge variant="notr">Sistem</Badge>
                    ) : (
                      <span className="text-sm">{o.aktor_ad}</span>
                    )}
                  </TableCell>
                  <TableCell className="max-w-xs">
                    <Link to={`/gorev/${o.gorev_id}`} className="text-sm hover:underline">
                      {o.gorev_basligi}
                    </Link>
                  </TableCell>
                  <TableCell className="text-sm text-muted-foreground">{o.il}</TableCell>
                  <TableCell className="whitespace-nowrap">
                    {o.yeni_durum ? (
                      <span className="flex items-center gap-1.5">
                        {o.eski_durum && <DurumRozeti durum={o.eski_durum} />}
                        {o.eski_durum && <span className="text-muted-foreground">→</span>}
                        <DurumRozeti durum={o.yeni_durum} />
                      </span>
                    ) : (
                      <span className="text-xs text-muted-foreground">{o.tip}</span>
                    )}
                  </TableCell>
                  <TableCell className="max-w-sm text-sm text-muted-foreground">{o.aciklama ?? "—"}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
        <div className="flex items-center justify-between pt-4 text-sm text-muted-foreground">
          <span>sayfa {sorgu.data.sayfa}</span>
          <div className="flex gap-2">
            <Button size="sm" variant="outline" disabled={sayfa === 1} onClick={() => setSayfa((s) => s - 1)}>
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
      </CardContent>
    </Card>
  );
}

function Cubuk({ ad, deger, toplam, renk }: { ad: string; deger: number; toplam: number; renk: string }) {
  const yuzde = toplam ? (deger / toplam) * 100 : 0;
  return (
    <div className="flex items-center gap-3">
      <span className="w-28 shrink-0 text-sm text-muted-foreground">{ad}</span>
      <div className="h-2 flex-1 overflow-hidden rounded-full bg-muted">
        <div className={`h-full ${renk}`} style={{ width: `${yuzde}%` }} />
      </div>
      <span className="w-16 shrink-0 text-right text-sm tabular-nums">{deger}</span>
    </div>
  );
}

function Metrik({
  baslik,
  deger,
  vurgu,
}: {
  baslik: string;
  deger: number | string;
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
          {deger}
        </p>
      </CardContent>
    </Card>
  );
}
