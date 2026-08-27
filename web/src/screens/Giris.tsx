/** Giris — madde 1. Ayri bir ekran degil, oturum yoksa gosterilen kapi.
 *
 *  Sol sutun urunun tezini bir cumleyle anlatir ve uc somut iddiayla destekler.
 *  Juri ekrani ilk kez gorurken "bu ne yapiyor" sorusunu giris formundan once
 *  cevaplamak gerekiyor. */
import { ArrowRight, FileCheck2, Loader2, ShieldCheck, TrendingUp } from "lucide-react";
import { useState } from "react";
import { IstekHatasi } from "@/api/istemci";
import { Button } from "@/components/ui/button";
import { Input, Label } from "@/components/ui/input";
import { useOturum } from "@/oturum";
import { cn } from "@/lib/utils";

/** Demo hesaplari — sentetik veri, takma adlar. Gercek personel verisi yok. */
const DEMO = [
  { rol: "Merkez Operasyon", eposta: "merkez@deneyap.test", ekran: "Operasyon panosu" },
  { rol: "Koordinatör", eposta: "koordinator@deneyap.test", ekran: "Risk listesi" },
  // Konya kasten secildi: asiri yuklenmis sorumlu profili (14 esazamanli acik
  // gorev). Bos bir ekran urunu anlatmiyor. Her il icin hesap var —
  // e-posta il adindan turer: ankara@, erzurum@, sanliurfa@ …
  { rol: "İl Sorumlusu", eposta: "konya@deneyap.test", ekran: "Bugün ne yapmalıyım" },
  { rol: "Bilgi Yöneticisi", eposta: "bilgi@deneyap.test", ekran: "Kaynak kütüphanesi" },
  { rol: "Yetkili Yönetici", eposta: "yonetici@deneyap.test", ekran: "Raporlar" },
];

const IDDIALAR = [
  {
    ikon: TrendingUp,
    baslik: "Risk gecikmeden önce görünür",
    metin: "Her skor okunabilir bir gerekçe cümlesiyle gelir; kara kutu skor yok.",
  },
  {
    ikon: FileCheck2,
    baslik: "Cevap kaynağıyla gelir",
    metin: "Kılavuzda karşılığı yoksa asistan cevap üretmez, koordinatöre devreder.",
  },
  {
    ikon: ShieldCheck,
    baslik: "Yetki arayüzde değil sunucuda",
    metin: "Başka ilin görevine URL ile gitmeyi deneyin — 403 dönüyor.",
  },
];

export default function Giris() {
  const { girisYap } = useOturum();
  const [eposta, setEposta] = useState("merkez@deneyap.test");
  const [parola, setParola] = useState("demo1234");
  const [hata, setHata] = useState<string | null>(null);
  const [bekliyor, setBekliyor] = useState(false);

  async function gonder(e: React.FormEvent) {
    e.preventDefault();
    setHata(null);
    setBekliyor(true);
    try {
      await girisYap(eposta, parola);
    } catch (h) {
      setHata(h instanceof IstekHatasi ? h.hata.mesaj : "Sunucuya ulaşılamadı.");
    } finally {
      setBekliyor(false);
    }
  }

  return (
    <div className="relative min-h-screen bg-background">
      <div className="izgara-zemin pointer-events-none absolute inset-0" />

      <div className="relative mx-auto grid min-h-screen max-w-6xl items-center gap-10 px-5 py-10 lg:grid-cols-[1.1fr_0.9fr] lg:gap-16">
        {/* ── Tez ── */}
        <div className="animate-belir-yukari">
          <div className="flex items-center gap-2.5">
            <img src="/simge.svg" alt="" className="h-9 w-9 rounded-lg" />
            <span className="text-sm font-semibold tracking-tight">
              DENEYAP <span className="font-normal text-muted-foreground">Operasyon Zekâsı</span>
            </span>
          </div>

          <h1 className="mt-8 text-3xl font-semibold leading-[1.15] tracking-tight sm:text-4xl">
            Görevi takip etmez,
            <br />
            <span className="text-primary">görevin yapılmasını sağlar.</span>
          </h1>

          <p className="mt-4 max-w-lg text-[15px] leading-relaxed text-muted-foreground">
            81 ildeki DENEYAP il sorumlularına verilen görevler merkezden izlenir, termin riski
            gecikmeden <b className="font-medium text-foreground">önce</b> görünür olur. Üzerine,
            doğrulanmış kurumsal belgelerden kaynak göstererek yanıt veren asistan katmanı biner.
          </p>

          <ul className="mt-8 space-y-4">
            {IDDIALAR.map((i) => (
              <li key={i.baslik} className="flex gap-3">
                <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border bg-card text-primary shadow-kart">
                  <i.ikon className="h-4 w-4" />
                </span>
                <div>
                  <p className="text-sm font-medium">{i.baslik}</p>
                  <p className="mt-0.5 text-sm leading-relaxed text-muted-foreground">{i.metin}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>

        {/* ── Giris ── */}
        <div className="w-full animate-belir-yukari rounded-xl border bg-card p-6 shadow-yukselti sm:p-7">
          <h2 className="text-lg font-semibold tracking-tight">Giriş</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Rolünüz açılış ekranınızı belirler — giriş ayrı bir adım değildir.
          </p>

          <form onSubmit={gonder} className="mt-5 flex flex-col gap-4">
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="eposta">E-posta</Label>
              <Input
                id="eposta"
                value={eposta}
                onChange={(e) => setEposta(e.target.value)}
                autoComplete="username"
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="parola">Parola</Label>
              <Input
                id="parola"
                type="password"
                value={parola}
                onChange={(e) => setParola(e.target.value)}
                autoComplete="current-password"
              />
            </div>

            {hata && (
              <p
                role="alert"
                className="rounded-md border border-destructive/25 bg-destructive/10 px-3 py-2 text-sm text-destructive"
              >
                {hata}
              </p>
            )}

            <Button type="submit" disabled={bekliyor} className="mt-1">
              {bekliyor ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Giriş yapılıyor…
                </>
              ) : (
                <>
                  Giriş yap
                  <ArrowRight className="h-4 w-4" />
                </>
              )}
            </Button>
          </form>

          <div className="mt-6 border-t pt-4">
            <p className="mb-2.5 text-xs font-medium text-muted-foreground">
              Demo hesapları · parola <code className="font-mono text-foreground">demo1234</code>
            </p>
            <div className="grid gap-1.5">
              {DEMO.map((d) => (
                <button
                  key={d.eposta}
                  type="button"
                  onClick={() => {
                    setEposta(d.eposta);
                    setParola("demo1234");
                  }}
                  className={cn(
                    "flex items-center justify-between rounded-md border px-3 py-2 text-left text-sm transition-colors",
                    eposta === d.eposta
                      ? "border-primary/40 bg-primary/[0.07]"
                      : "hover:border-foreground/20 hover:bg-accent/60",
                  )}
                >
                  <span className="font-medium">{d.rol}</span>
                  {/* Rolun nereye dustugu, madde 1'in kendisi */}
                  <span className="text-xs text-muted-foreground">{d.ekran}</span>
                </button>
              ))}
            </div>
            <p className="mt-3 text-[11px] leading-relaxed text-muted-foreground">
              Personel verisi tamamen sentetik ve takma adlıdır; gerçek kişi verisi
              bulunmaz.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
