/** Giris — madde 1. Ayri bir ekran degil, oturum yoksa gosterilen kapi. */
import { useState } from "react";
import { IstekHatasi } from "@/api/istemci";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label } from "@/components/ui/input";
import { useOturum } from "@/oturum";

/** Demo hesaplari — sentetik veri, takma adlar. Gercek personel verisi yok. */
const DEMO = [
  { rol: "Merkez Operasyon", eposta: "merkez@deneyap.test" },
  { rol: "Koordinatör", eposta: "koordinator@deneyap.test" },
  { rol: "Bilgi Yöneticisi", eposta: "bilgi@deneyap.test" },
  { rol: "Yetkili Yönetici", eposta: "yonetici@deneyap.test" },
  { rol: "İl Sorumlusu (Ankara)", eposta: "il7@deneyap.test" },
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
    <div className="flex min-h-screen items-center justify-center bg-muted/40 p-4">
      <div className="w-full max-w-4xl grid gap-6 md:grid-cols-2">
        <div className="flex flex-col justify-center gap-3 px-2">
          <h1 className="text-2xl font-semibold tracking-tight">DENEYAP Operasyon Zekâsı</h1>
          <p className="text-lg text-muted-foreground">
            Görevi takip etmez, <span className="text-foreground font-medium">görevin yapılmasını sağlar.</span>
          </p>
          <p className="text-sm text-muted-foreground">
            81 ildeki görevler merkezden izlenir; termin riski gecikmeden önce görünür olur.
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Giriş</CardTitle>
            <CardDescription>Rolünüz açılış ekranınızı belirler.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={gonder} className="flex flex-col gap-3">
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="eposta">E-posta</Label>
                <Input id="eposta" value={eposta} onChange={(e) => setEposta(e.target.value)} autoComplete="username" />
              </div>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="parola">Parola</Label>
                <Input id="parola" type="password" value={parola} onChange={(e) => setParola(e.target.value)} autoComplete="current-password" />
              </div>
              {hata && <p className="text-sm text-destructive">{hata}</p>}
              <Button type="submit" disabled={bekliyor}>
                {bekliyor ? "Giriş yapılıyor…" : "Giriş yap"}
              </Button>
            </form>

            <div className="mt-5 border-t pt-4">
              <p className="mb-2 text-xs font-medium text-muted-foreground">
                Demo hesapları (parola: demo1234)
              </p>
              <div className="flex flex-wrap gap-1.5">
                {DEMO.map((d) => (
                  <Button key={d.eposta} type="button" variant="outline" size="sm"
                    onClick={() => { setEposta(d.eposta); setParola("demo1234"); }}>
                    {d.rol}
                  </Button>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
