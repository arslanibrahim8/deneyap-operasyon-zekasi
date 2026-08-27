/** Görev detayı — ÜRÜNÜN KALBİ. Madde 4, 5, 6.
 *  Durum güncelleme + açıklama zorunluluğu + kapanış kalite kapısı + zaman çizelgesi.
 *
 *  Ekranin duzeni tezin kendisi: solda GOREVIN YAPILMASINI saglayan sey
 *  (kriterler, durum, asistan), sagda izleme (risk, zaman cizelgesi). Takip
 *  saga, is sola. */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  Check,
  CheckCircle2,
  Circle,
  Clock,
  FilePlus2,
  Loader2,
  Lock,
  Play,
  Settings,
  User,
} from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { IstekHatasi, api } from "@/api/istemci";
import type { Durum, GorevDetayi as GorevDetayiTipi, Olay, Risk, Sayfa } from "@/api/tipler";
import { AsistanPaneli } from "@/components/AsistanPaneli";
import { Hata, Yukleniyor } from "@/components/Durumlar";
import { RiskGostergesi } from "@/components/RiskGostergesi";
import { RiskKarariKutusu } from "@/components/RiskKarariKutusu";
import { DurumRozeti, KaynakRozeti, OncelikRozeti, TerminRozeti } from "@/components/Rozetler";
import { BolumBasligi } from "@/components/SayfaBasligi";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Label, Textarea } from "@/components/ui/input";
import { Iskelet } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import { useOturum } from "@/oturum";

/** Durum makinesinin izin verdigi kullanici gecisleri.
 *  'gecikti' burada YOK: onu yalnizca zamanlanmis is yazar (kriter 6.1). */
const GECISLER: Record<Durum, { hedef: Durum; etiket: string; ikon: typeof Play }[]> = {
  bekliyor: [{ hedef: "devam_ediyor", etiket: "Çalışmaya başla", ikon: Play }],
  devam_ediyor: [{ hedef: "tamamlandi", etiket: "Tamamlandı olarak kapat", ikon: CheckCircle2 }],
  gecikti: [
    { hedef: "devam_ediyor", etiket: "Çalışmaya başla", ikon: Play },
    { hedef: "tamamlandi", etiket: "Tamamlandı olarak kapat", ikon: CheckCircle2 },
  ],
  tamamlandi: [],
};

const OLAY_IKONU: Record<string, typeof Play> = {
  olusturuldu: FilePlus2,
  durum_degisikligi: ArrowRight,
  kriter_isaretlendi: Check,
  atandi: User,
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
    for (const k of [["gorev", id], ["olaylar", id], ["risk", id], ["gorevler"]]) {
      kuyruk.invalidateQueries({ queryKey: k });
    }
  };

  const gecis = useMutation({
    mutationFn: (hedef: Durum) =>
      api.post(`/gorevler/${id}/durum`, { yeni_durum: hedef, aciklama }),
    onSuccess: () => {
      setAciklama("");
      setGecisHatasi(null);
      tazele();
    },
    onError: (h) => setGecisHatasi(h instanceof IstekHatasi ? h : null),
  });

  const kriterIsaretle = useMutation({
    mutationFn: ({ kid, karsilandi }: { kid: number; karsilandi: boolean }) =>
      api.patch(`/gorevler/${id}/kriterler/${kid}`, { karsilandi, gerekce: null }),
    onSuccess: tazele,
  });

  if (gorev.isPending) return <Yukleniyor metin="Görev yükleniyor…" />;
  if (gorev.isError) return <Hata hata={gorev.error} tekrar={() => gorev.refetch()} />;

  const g = gorev.data;
  const zorunlular = g.kriterler.filter((k) => k.zorunlu);
  const karsilanan = zorunlular.filter((k) => k.karsilandi).length;
  const kapiAcik = zorunlular.every((k) => k.karsilandi);
  const kilitli = g.durum === "tamamlandi";

  return (
    <div>
      <Link
        to={ben?.rol === "il_sorumlusu" ? "/bugun" : "/pano"}
        className="mb-4 inline-flex items-center gap-1.5 text-sm text-muted-foreground transition-colors hover:text-foreground"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        Listeye dön
      </Link>

      <div className="grid gap-5 lg:grid-cols-3">
        <div className="flex flex-col gap-5 lg:col-span-2">
          {/* ── Başlık ── */}
          <div className="rounded-lg border bg-card p-5 shadow-kart">
            <div className="flex flex-wrap items-center gap-1.5">
              <DurumRozeti durum={g.durum} />
              <OncelikRozeti oncelik={g.oncelik} />
              <TerminRozeti gorev={g} />
              <Badge variant="outline">{g.il}</Badge>
              <KaynakRozeti kaynak={g.kaynak} />
            </div>

            <h1 className="mt-3 text-lg font-semibold leading-snug tracking-tight">{g.baslik}</h1>
            <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
              {g.aciklama || "Açıklama girilmemiş."}
            </p>

            <dl className="mt-4 grid grid-cols-2 gap-4 border-t pt-4 text-sm sm:grid-cols-3">
              <Alan ad="Sorumlu" deger={g.sorumlu_ad} />
              <Alan ad="Termin" deger={new Date(g.termin).toLocaleDateString("tr-TR")} />
              <Alan
                ad="Oluşturulma"
                deger={new Date(g.olusturma_zamani).toLocaleDateString("tr-TR")}
              />
            </dl>
          </div>

          {/* ── Kapanış kalite kapısı (kriter 5.4) ── */}
          <div className="overflow-hidden rounded-lg border bg-card shadow-kart">
            <BolumBasligi
              baslik="Kabul kriterleri"
              not={
                zorunlular.length > 0
                  ? "Zorunlu kriterler işaretlenmeden görev kapatılamaz."
                  : "Bu görevde zorunlu kriter yok."
              }
              eylem={
                zorunlular.length > 0 ? (
                  <Badge variant={kapiAcik ? "basari" : "uyari"} nokta>
                    {karsilanan}/{zorunlular.length} zorunlu
                  </Badge>
                ) : undefined
              }
            />

            {zorunlular.length > 0 && (
              <div className="h-1 bg-muted">
                <div
                  className={cn(
                    "h-full transition-[width] duration-500",
                    kapiAcik ? "bg-basari" : "bg-uyari",
                  )}
                  style={{ width: `${(karsilanan / zorunlular.length) * 100}%` }}
                />
              </div>
            )}

            <div className="flex flex-col gap-2 p-5">
              {g.kriterler.length === 0 && (
                <p className="py-2 text-sm text-muted-foreground">Kriter tanımlanmamış.</p>
              )}
              {g.kriterler.map((k) => (
                <label
                  key={k.id}
                  className={cn(
                    "flex items-start gap-3 rounded-md border p-3 transition-colors",
                    kilitli ? "cursor-default opacity-70" : "cursor-pointer hover:bg-accent/40",
                    k.karsilandi && "border-basari/30 bg-basari/[0.06]",
                  )}
                >
                  <input
                    type="checkbox"
                    className="sr-only"
                    checked={k.karsilandi}
                    disabled={kilitli || kriterIsaretle.isPending}
                    onChange={(e) =>
                      kriterIsaretle.mutate({ kid: k.id, karsilandi: e.target.checked })
                    }
                  />
                  <span
                    className={cn(
                      "mt-px flex h-4 w-4 shrink-0 items-center justify-center rounded border transition-colors",
                      k.karsilandi
                        ? "border-basari bg-basari text-white"
                        : "border-muted-foreground/40",
                    )}
                  >
                    {k.karsilandi && <Check className="h-3 w-3" />}
                  </span>
                  <span className="flex-1 text-sm leading-snug">
                    {k.metin}
                    {k.zorunlu && (
                      <Badge variant="uyari" className="ms-2 align-middle">
                        Zorunlu
                      </Badge>
                    )}
                    {k.gerekce && (
                      <span className="mt-1 block text-xs text-muted-foreground">{k.gerekce}</span>
                    )}
                  </span>
                </label>
              ))}
            </div>
          </div>

          {/* ── Durum güncelleme (kriter 5.2, 5.3) ── */}
          {GECISLER[g.durum].length > 0 ? (
            <div className="overflow-hidden rounded-lg border bg-card shadow-kart">
              <BolumBasligi
                baslik="Durumu güncelle"
                not="Devam Ediyor ve Tamamlandı geçişlerinde açıklama zorunludur."
              />
              <div className="flex flex-col gap-4 p-5">
                <div className="flex flex-col gap-1.5">
                  <Label htmlFor="aciklama">
                    Açıklama <span className="text-destructive">*</span>
                  </Label>
                  <Textarea
                    id="aciklama"
                    value={aciklama}
                    rows={3}
                    placeholder="Ne yapıldı? Kısaca yazın — bu metin denetim izine yazılır ve silinemez."
                    onChange={(e) => {
                      setAciklama(e.target.value);
                      setGecisHatasi(null);
                    }}
                  />
                </div>

                {/* Kapi kapaliysa butonu denemeden once soyle */}
                {!kapiAcik && zorunlular.length > 0 && (
                  <div className="flex items-start gap-2 rounded-md border border-uyari/30 bg-uyari/[0.07] p-3 text-sm">
                    <Lock className="mt-0.5 h-4 w-4 shrink-0 text-uyari" />
                    <p>
                      Kapanış kalite kapısı kapalı:{" "}
                      <b className="font-medium">
                        {zorunlular.length - karsilanan} zorunlu kriter
                      </b>{" "}
                      işaretlenmemiş. Sunucu bu durumda 409 döner.
                    </p>
                  </div>
                )}

                {gecisHatasi && (
                  <div
                    role="alert"
                    className="flex items-start gap-2 rounded-md border border-destructive/30 bg-destructive/[0.07] p-3 text-sm"
                  >
                    <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-destructive" />
                    <div>
                      <p className="font-medium text-destructive">{gecisHatasi.hata.mesaj}</p>
                      {gecisHatasi.hata.kod === "kriter_karsilanmadi" && (
                        <p className="mt-0.5 text-muted-foreground">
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
                      <Button
                        key={gec.hedef}
                        disabled={gecis.isPending || !aciklama.trim()}
                        variant={kapiKapali ? "outline" : "default"}
                        title={
                          kapiKapali ? "Zorunlu kriterler işaretlenmeden kapatılamaz" : undefined
                        }
                        onClick={() => gecis.mutate(gec.hedef)}
                      >
                        {gecis.isPending ? (
                          <Loader2 className="h-4 w-4 animate-spin" />
                        ) : (
                          <gec.ikon className="h-4 w-4" />
                        )}
                        {gec.etiket}
                      </Button>
                    );
                  })}
                </div>
              </div>
            </div>
          ) : (
            <div className="flex items-center gap-2.5 rounded-lg border border-basari/30 bg-basari/[0.06] p-4 text-sm">
              <CheckCircle2 className="h-4 w-4 shrink-0 text-basari" />
              <p>
                Görev tamamlandı. <b className="font-medium">Tamamlandı terminal bir durumdur</b>;
                geri dönüş yoktur. Denetim izi aşağıda ve değiştirilemez.
              </p>
            </div>
          )}

          {/* ── Göreve gömülü prosedür asistanı — V1 ── */}
          {id && <AsistanPaneli gorevId={id} />}
        </div>

        {/* ── Sağ sütun: izleme ── */}
        <div className="flex flex-col gap-5 lg:sticky lg:top-20 lg:self-start">
          {/* Risk skoru ve GEREKÇESİ (kriter 6.4) */}
          {riskGorebilir &&
            (risk.isPending ? (
              <Iskelet className="h-44 rounded-lg" />
            ) : risk.data ? (
              <div className="flex flex-col gap-3 overflow-hidden rounded-lg border bg-card p-5 shadow-kart">
                <RiskGostergesi
                  skor={risk.data.skor}
                  gerekce={risk.data.gerekce_metni}
                  hesapZamani={risk.data.hesap_zamani}
                />
                {/* AI'in ucuncu freni: karar insanindir ve LOGLANIR (CLAUDE.md).
                    YY skoru okur ama karar vermez — denetleyen ile karar veren ayri. */}
                {id && (ben?.rol === "koordinator" || ben?.rol === "merkez_operasyon") && (
                  <RiskKarariKutusu gorevId={id} />
                )}
              </div>
            ) : null)}

          {/* Zaman çizelgesi (kriter 4.1, 4.2) */}
          <div className="overflow-hidden rounded-lg border bg-card shadow-kart">
            <BolumBasligi
              baslik="Zaman çizelgesi"
              not="Kim, ne zaman, ne yaptı. Bu kayıt silinemez."
            />
            <div className="p-5">
              {olaylar.isPending ? (
                <div className="space-y-4">
                  {[0, 1, 2].map((i) => (
                    <div key={i} className="flex gap-3">
                      <Iskelet className="h-6 w-6 rounded-full" />
                      <div className="flex-1 space-y-1.5">
                        <Iskelet className="h-3 w-2/3" />
                        <Iskelet className="h-3 w-1/3" />
                      </div>
                    </div>
                  ))}
                </div>
              ) : olaylar.isError ? (
                <Hata hata={olaylar.error} />
              ) : (
                <ol className="relative space-y-5 before:absolute before:bottom-3 before:right-[11px] before:top-3 before:w-px before:bg-border">
                  {olaylar.data.veriler.map((o) => {
                    const Ikon = OLAY_IKONU[o.tip] ?? Circle;
                    const sistem = o.aktor_id === null;
                    return (
                      <li key={o.id} className="relative flex gap-3 pr-0">
                        <span
                          className={cn(
                            "z-10 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border bg-card",
                            sistem ? "text-uyari" : "text-muted-foreground",
                          )}
                        >
                          {sistem ? (
                            <Settings className="h-3 w-3" />
                          ) : (
                            <Ikon className="h-3 w-3" />
                          )}
                        </span>
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center gap-1.5 text-sm">
                            <span className="font-medium">{o.aktor_ad}</span>
                            {/* aktor_id NULL = zamanlanmis is (kriter 6.1) */}
                            {sistem && (
                              <Badge variant="uyari" className="text-[10px]">
                                otomatik
                              </Badge>
                            )}
                          </div>
                          {o.eski_durum && o.yeni_durum && (
                            <p className="mt-0.5 text-xs text-muted-foreground">
                              {o.eski_durum} <span className="mx-0.5">→</span>
                              <span className="font-medium text-foreground">{o.yeni_durum}</span>
                            </p>
                          )}
                          {!o.eski_durum && o.yeni_durum && (
                            <p className="mt-0.5 text-xs text-muted-foreground">
                              görevi oluşturdu
                            </p>
                          )}
                          {o.aciklama && (
                            <p className="mt-1 text-sm leading-relaxed text-muted-foreground">
                              {o.aciklama}
                            </p>
                          )}
                          <p className="mt-1 flex items-center gap-1 text-[11px] text-muted-foreground/70">
                            <Clock className="h-3 w-3" />
                            {new Date(o.zaman).toLocaleString("tr-TR")}
                          </p>
                        </div>
                      </li>
                    );
                  })}
                </ol>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function Alan({ ad, deger }: { ad: string; deger: string }) {
  return (
    <div>
      <dt className="text-xs text-muted-foreground">{ad}</dt>
      <dd className="mt-0.5 font-medium">{deger}</dd>
    </div>
  );
}
