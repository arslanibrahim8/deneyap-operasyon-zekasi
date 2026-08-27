/** Görev detayı — ÜRÜNÜN KALBİ. Madde 4, 5, 6.
 *  Durum güncelleme + açıklama zorunluluğu + kapanış kalite kapısı + zaman çizelgesi. */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertCircle, ArrowRight, Check, Clock } from "lucide-react";
import { useState } from "react";
import { useParams } from "react-router-dom";
import { IstekHatasi, api } from "@/api/istemci";
import type { Durum, GorevDetayi as GorevDetayiTipi, Olay, Risk, Sayfa } from "@/api/tipler";
import { AsistanPaneli } from "@/components/AsistanPaneli";
import { Hata, Yukleniyor } from "@/components/Durumlar";
import { DurumRozeti, OncelikRozeti, TerminRozeti } from "@/components/Rozetler";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label, Textarea } from "@/components/ui/input";
import { useOturum } from "@/oturum";

/** Durum makinesinin izin verdigi kullanici gecisleri.
 *  'gecikti' burada YOK: onu yalnizca zamanlanmis is yazar (kriter 6.1). */
const GECISLER: Record<Durum, { hedef: Durum; etiket: string }[]> = {
  bekliyor: [{ hedef: "devam_ediyor", etiket: "Çalışmaya başla" }],
  devam_ediyor: [{ hedef: "tamamlandi", etiket: "Tamamlandı olarak kapat" }],
  gecikti: [
    { hedef: "devam_ediyor", etiket: "Çalışmaya başla" },
    { hedef: "tamamlandi", etiket: "Tamamlandı olarak kapat" },
  ],
  tamamlandi: [],
};

export default function GorevDetayi() {
  const { id } = useParams();
  const kuyruk = useQueryClient();
  const { ben } = useOturum();
  const [aciklama, setAciklama] = useState("");
  const [gecisHatasi, setGecisHatasi] = useState<IstekHatasi | null>(null);

  const gorev = useQuery({
    queryKey: ["gorev", id],
    queryFn: () => api.get<GorevDetayiTipi>(`/gorevler/${id}`),
  });
  const olaylar = useQuery({
    queryKey: ["olaylar", id],
    queryFn: () => api.get<Sayfa<Olay>>(`/gorevler/${id}/olaylar`),
  });
  // Risk skoru il sorumlusuna kapali (RBAC matrisi) — istek bile atilmaz
  const riskGorebilir = ben && ben.rol !== "il_sorumlusu" && ben.rol !== "bilgi_yoneticisi";
  const risk = useQuery({
    queryKey: ["risk", id],
    queryFn: () => api.get<Risk>(`/gorevler/${id}/risk`),
    enabled: !!riskGorebilir,
    retry: false,
  });

  const tazele = () => {
    kuyruk.invalidateQueries({ queryKey: ["gorev", id] });
    kuyruk.invalidateQueries({ queryKey: ["olaylar", id] });
    kuyruk.invalidateQueries({ queryKey: ["risk", id] });
    kuyruk.invalidateQueries({ queryKey: ["gorevler"] });
  };

  const gecis = useMutation({
    mutationFn: (hedef: Durum) =>
      api.post(`/gorevler/${id}/durum`, { yeni_durum: hedef, aciklama }),
    onSuccess: () => { setAciklama(""); setGecisHatasi(null); tazele(); },
    onError: (h) => setGecisHatasi(h instanceof IstekHatasi ? h : null),
  });

  const kriterIsaretle = useMutation({
    mutationFn: ({ kid, karsilandi }: { kid: number; karsilandi: boolean }) =>
      api.patch(`/gorevler/${id}/kriterler/${kid}`, { karsilandi, gerekce: null }),
    onSuccess: tazele,
  });

  if (gorev.isPending) return <Yukleniyor />;
  if (gorev.isError) return <Hata hata={gorev.error} tekrar={() => gorev.refetch()} />;

  const g = gorev.data;
  const zorunlular = g.kriterler.filter((k) => k.zorunlu);
  const kapiAcik = zorunlular.every((k) => k.karsilandi);

  return (
    <div className="grid gap-5 lg:grid-cols-3">
      <div className="flex flex-col gap-5 lg:col-span-2">
        <Card>
          <CardHeader className="pb-3">
            <div className="flex flex-wrap items-center gap-2">
              <DurumRozeti durum={g.durum} />
              <OncelikRozeti oncelik={g.oncelik} />
              <TerminRozeti gorev={g} />
              <Badge variant="outline">{g.il}</Badge>
              <Badge variant="notr">{g.kaynak === "genelge" ? "Genelgeden" : g.kaynak === "import" ? "İçe aktarım" : "Manuel"}</Badge>
            </div>
            <CardTitle className="pt-2">{g.baslik}</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-3">
            <p className="text-sm text-muted-foreground">{g.aciklama || "Açıklama girilmemiş."}</p>
            <div className="grid grid-cols-2 gap-3 border-t pt-3 text-sm sm:grid-cols-3">
              <Alan ad="Sorumlu" deger={g.sorumlu_ad} />
              <Alan ad="Termin" deger={new Date(g.termin).toLocaleDateString("tr-TR")} />
              <Alan ad="Oluşturulma" deger={new Date(g.olusturma_zamani).toLocaleDateString("tr-TR")} />
            </div>
          </CardContent>
        </Card>

        {/* ── Kapanış kalite kapısı (kriter 5.4) ── */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Kabul kriterleri</CardTitle>
            <p className="text-sm text-muted-foreground">
              {zorunlular.length > 0
                ? `Zorunlu kriterler işaretlenmeden görev Tamamlandı'ya geçirilemez. (${zorunlular.filter((k) => k.karsilandi).length}/${zorunlular.length})`
                : "Bu görevde zorunlu kriter yok."}
            </p>
          </CardHeader>
          <CardContent className="flex flex-col gap-2">
            {g.kriterler.length === 0 && (
              <p className="py-2 text-sm text-muted-foreground">Kriter tanımlanmamış.</p>
            )}
            {g.kriterler.map((k) => (
              <label key={k.id} className="flex cursor-pointer items-start gap-3 rounded-md border p-3 hover:bg-accent/40">
                <input
                  type="checkbox"
                  className="mt-0.5 h-4 w-4"
                  checked={k.karsilandi}
                  disabled={g.durum === "tamamlandi" || kriterIsaretle.isPending}
                  onChange={(e) => kriterIsaretle.mutate({ kid: k.id, karsilandi: e.target.checked })}
                />
                <span className="flex-1 text-sm">
                  {k.metin}
                  {k.zorunlu && <Badge variant="uyari" className="mr-2 ms-2">Zorunlu</Badge>}
                </span>
                {k.karsilandi && <Check className="h-4 w-4 text-emerald-600" />}
              </label>
            ))}
          </CardContent>
        </Card>

        {/* ── Durum güncelleme (kriter 5.2, 5.3) ── */}
        {GECISLER[g.durum].length > 0 && (
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base">Durumu güncelle</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="aciklama">Açıklama <span className="text-destructive">*</span></Label>
                <Textarea id="aciklama" value={aciklama} placeholder="Ne yapıldı? Kısaca yazın."
                  onChange={(e) => { setAciklama(e.target.value); setGecisHatasi(null); }} />
                <p className="text-xs text-muted-foreground">
                  Devam Ediyor ve Tamamlandı geçişlerinde açıklama zorunludur.
                </p>
              </div>

              {gecisHatasi && (
                <div className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm">
                  <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-destructive" />
                  <div>
                    <p className="font-medium text-destructive">{gecisHatasi.hata.mesaj}</p>
                    {gecisHatasi.hata.kod === "kriter_karsilanmadi" && (
                      <p className="text-muted-foreground">
                        Yukarıdaki zorunlu kriterleri işaretledikten sonra tekrar deneyin.
                      </p>
                    )}
                  </div>
                </div>
              )}

              <div className="flex flex-wrap gap-2">
                {GECISLER[g.durum].map((gec) => {
                  const kapiKapali = gec.hedef === "tamamlandi" && !kapiAcik;
                  return (
                    <Button key={gec.hedef} disabled={gecis.isPending || !aciklama.trim()}
                      variant={kapiKapali ? "outline" : "default"}
                      title={kapiKapali ? "Zorunlu kriterler işaretlenmeden kapatılamaz" : undefined}
                      onClick={() => gecis.mutate(gec.hedef)}>
                      {gec.etiket} <ArrowRight className="h-4 w-4" />
                    </Button>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        )}

        {/* ── Göreve gömülü prosedür asistanı — V1 ── */}
        {id && <AsistanPaneli gorevId={id} />}
      </div>

      <div className="flex flex-col gap-5">
        {/* ── Risk skoru ve GEREKÇESİ (kriter 6.4) ── */}
        {riskGorebilir && risk.data && (
          <Card className={risk.data.skor >= 40 ? "border-destructive/40" : undefined}>
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-base">
                Risk skoru
                <Badge variant={risk.data.skor >= 40 ? "destructive" : "notr"}>{risk.data.skor}</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-2">
              <p className="text-sm">{risk.data.gerekce_metni}</p>
              <p className="text-xs text-muted-foreground">
                Skor bir öneridir; nihai karar koordinatördedir.
              </p>
            </CardContent>
          </Card>
        )}

        {/* ── Zaman çizelgesi (kriter 4.1, 4.2) ── */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-base">
              <Clock className="h-4 w-4" /> Zaman çizelgesi
            </CardTitle>
            <p className="text-xs text-muted-foreground">Kim, ne zaman, ne yaptı. Bu kayıt silinemez.</p>
          </CardHeader>
          <CardContent>
            {olaylar.isPending ? (
              <Yukleniyor metin="Olaylar yükleniyor…" />
            ) : olaylar.isError ? (
              <Hata hata={olaylar.error} />
            ) : (
              <ol className="flex flex-col gap-3">
                {olaylar.data.veriler.map((o) => (
                  <li key={o.id} className="border-r-2 pr-3">
                    <div className="flex flex-wrap items-center gap-1.5 text-sm">
                      <span className="font-medium">{o.aktor_ad}</span>
                      {o.eski_durum && o.yeni_durum && (
                        <span className="text-muted-foreground">
                          {o.eski_durum} → <span className="text-foreground">{o.yeni_durum}</span>
                        </span>
                      )}
                      {!o.eski_durum && o.yeni_durum && (
                        <span className="text-muted-foreground">görevi oluşturdu</span>
                      )}
                    </div>
                    {o.aciklama && <p className="text-sm text-muted-foreground">{o.aciklama}</p>}
                    <p className="text-xs text-muted-foreground/70">
                      {new Date(o.zaman).toLocaleString("tr-TR")}
                    </p>
                  </li>
                ))}
              </ol>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function Alan({ ad, deger }: { ad: string; deger: string }) {
  return (
    <div>
      <p className="text-xs text-muted-foreground">{ad}</p>
      <p className="font-medium">{deger}</p>
    </div>
  );
}
