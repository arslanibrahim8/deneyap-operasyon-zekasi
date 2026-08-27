/** Devir kuyruğu — koordinatör.
 *
 *  Asistan güven eşiğinin altında kalınca uydurma bir cevapla kapatmaz, soruyu
 *  buraya düşürür. Kuyruk yoksa "devrediyoruz" cümlesi boş bir vaattir; bu ekran
 *  o vaadin görünür olduğu yerdir.
 *
 *  Cevap yazıldığında soruyu SORANA bildirim düşer — devir bir kaybolma biçimi
 *  olmasın diye. */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Inbox, MessageSquareWarning } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "@/api/istemci";
import { SayfaBasligi } from "@/components/SayfaBasligi";
import type { Devir, Sayfa } from "@/api/tipler";
import { Bos, Hata, Yukleniyor } from "@/components/Durumlar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function DevirKuyrugu() {
  const [yalnizcaAcik, setYalnizcaAcik] = useState(true);
  const sorgu = useQuery({
    queryKey: ["devirler", yalnizcaAcik],
    queryFn: () => api.get<Sayfa<Devir>>("/devirler", { yalnizca_acik: yalnizcaAcik, boyut: 25 }),
  });

  return (
    <div className="flex flex-col gap-5">
      <div>
        <SayfaBasligi
          ikon={Inbox}
          baslik="Devir Kuyruğu"
          aciklama="Asistanın kaynakla doğrulayamadığı sorular. Uydurma cevap üretilmedi; soru buraya düştü. Cevapladığınızda soruyu sorana bildirim gider."
        />
      </div>

      <div className="flex gap-2">
        <Button size="sm" variant={yalnizcaAcik ? "default" : "outline"} onClick={() => setYalnizcaAcik(true)}>
          Cevap bekleyenler
        </Button>
        <Button size="sm" variant={!yalnizcaAcik ? "default" : "outline"} onClick={() => setYalnizcaAcik(false)}>
          Tümü
        </Button>
      </div>

      {sorgu.isPending ? (
        <Yukleniyor />
      ) : sorgu.isError ? (
        <Hata hata={sorgu.error} tekrar={() => sorgu.refetch()} />
      ) : sorgu.data.veriler.length === 0 ? (
        <Bos
          baslik={yalnizcaAcik ? "Cevap bekleyen soru yok" : "Kuyrukta hiç soru yok"}
          oneri="İl sorumluları görev ekranından soru sordukça, kaynakta karşılığı bulunmayanlar buraya düşer."
        />
      ) : (
        <div className="flex flex-col gap-3">
          {sorgu.data.veriler.map((d) => (
            <DevirKarti key={d.id} devir={d} />
          ))}
        </div>
      )}
    </div>
  );
}

function DevirKarti({ devir }: { devir: Devir }) {
  const kuyruk = useQueryClient();
  const [cevap, setCevap] = useState("");
  const [sssAdayi, setSssAdayi] = useState(false);

  const gonder = useMutation({
    mutationFn: () => api.post<Devir>(`/devirler/${devir.id}/cevap`, { cevap, sss_adayi_mi: sssAdayi }),
    onSuccess: () => {
      kuyruk.invalidateQueries({ queryKey: ["devirler"] });
      kuyruk.invalidateQueries({ queryKey: ["raporlar-ozet"] });
    },
  });

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="flex flex-wrap items-start gap-2 text-base">
          <MessageSquareWarning className="mt-0.5 h-4 w-4 shrink-0 text-uyari" />
          <span className="min-w-0 flex-1">{devir.soru_metni}</span>
          {devir.cevap ? (
            <Badge variant="basari">Cevaplandı</Badge>
          ) : (
            <Badge variant="uyari">Bekliyor</Badge>
          )}
        </CardTitle>
        <p className="pt-1 text-xs text-muted-foreground">
          {devir.soran_il} ·{" "}
          <Link to={`/gorev/${devir.gorev_id}`} className="hover:underline">
            {devir.gorev_basligi}
          </Link>{" "}
          · {new Date(devir.zaman).toLocaleString("tr-TR")}
        </p>
      </CardHeader>
      <CardContent>
        {devir.cevap ? (
          <div className="flex items-start gap-2">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-basari" />
            <div>
              <p className="text-sm">{devir.cevap}</p>
              {devir.sss_adayi_mi && (
                <Badge variant="outline" className="mt-1.5">
                  SSS adayı
                </Badge>
              )}
            </div>
          </div>
        ) : (
          <div className="flex flex-col gap-2">
            <textarea
              className="min-h-24 rounded-md border bg-background px-3 py-2 text-sm"
              placeholder="Kaynağa dayanan cevabınızı yazın…"
              value={cevap}
              onChange={(e) => setCevap(e.target.value)}
            />
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input type="checkbox" checked={sssAdayi} onChange={(e) => setSssAdayi(e.target.checked)} />
              Bu soru sık soruluyor — kılavuza eklenmeli
            </label>
            {gonder.isError && <Hata hata={gonder.error} />}
            <div>
              <Button size="sm" disabled={!cevap.trim() || gonder.isPending} onClick={() => gonder.mutate()}>
                {gonder.isPending ? "Gönderiliyor…" : "Cevapla ve soranı bilgilendir"}
              </Button>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
