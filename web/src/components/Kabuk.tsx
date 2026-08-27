/** Uygulama kabugu: rol bazli gezinme + bildirim kuyrugu. */
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, LogOut } from "lucide-react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { api } from "@/api/istemci";
import type { Bildirim, Sayfa } from "@/api/tipler";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ROL_ADI, useOturum } from "@/oturum";
import { cn } from "@/lib/utils";
import { useState } from "react";

// Menude gizlemek YETMEZ; backend her istegi ayrica reddeder. Bu liste
// yalnizca kullaniciya bosuna 403 gostermemek icin — yetki kaynagi degil.
const MENU = [
  { yol: "/pano", ad: "Operasyon Panosu", roller: ["merkez_operasyon", "koordinator", "yetkili_yonetici"] },
  { yol: "/bugun", ad: "Bugün Ne Yapmalıyım", roller: ["il_sorumlusu"] },
  { yol: "/gorev-olustur", ad: "Görev Oluştur", roller: ["merkez_operasyon"] },
  { yol: "/genelgeden", ad: "Genelgeden Üret", roller: ["merkez_operasyon"] },
  { yol: "/risk", ad: "Risk Listesi", roller: ["koordinator"] },
  { yol: "/devirler", ad: "Devir Kuyruğu", roller: ["koordinator"] },
  { yol: "/kaynaklar", ad: "Kaynak Kütüphanesi", roller: ["bilgi_yoneticisi", "koordinator", "merkez_operasyon"] },
  { yol: "/raporlar", ad: "Raporlar", roller: ["yetkili_yonetici"] },
] as const;

export function Kabuk({ children }: { children: React.ReactNode }) {
  const { ben, cikisYap } = useOturum();
  const gezin = useNavigate();
  const kuyruk = useQueryClient();
  const [acik, setAcik] = useState(false);

  const { data: bildirimler } = useQuery({
    queryKey: ["bildirimler"],
    queryFn: () => api.get<Sayfa<Bildirim>>("/bildirimler", { boyut: 20 }),
    refetchInterval: 30_000,
    enabled: !!ben,
  });
  const okunmamis = bildirimler?.veriler.filter((b) => !b.okundu) ?? [];

  if (!ben) return <>{children}</>;

  const menu = MENU.filter((m) => (m.roller as readonly string[]).includes(ben.rol));

  return (
    <div className="min-h-screen bg-muted/30">
      <header className="border-b bg-background">
        <div className="mx-auto flex h-14 max-w-7xl items-center gap-6 px-4">
          <Link to="/" className="text-sm font-semibold tracking-tight">
            DENEYAP <span className="text-muted-foreground">Operasyon Zekâsı</span>
          </Link>
          <nav className="flex items-center gap-1">
            {menu.map((m) => (
              <NavLink
                key={m.yol}
                to={m.yol}
                className={({ isActive }) =>
                  cn(
                    "rounded-md px-3 py-1.5 text-sm transition-colors",
                    isActive ? "bg-secondary font-medium" : "text-muted-foreground hover:bg-accent",
                  )
                }
              >
                {m.ad}
              </NavLink>
            ))}
          </nav>

          <div className="ml-auto flex items-center gap-3">
            <div className="relative">
              <Button variant="ghost" size="icon" onClick={() => setAcik((v) => !v)} aria-label="Bildirimler">
                <Bell className="h-4 w-4" />
                {okunmamis.length > 0 && (
                  <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-destructive px-1 text-[10px] font-semibold text-destructive-foreground">
                    {okunmamis.length}
                  </span>
                )}
              </Button>
              {acik && (
                <div className="absolute right-0 z-50 mt-2 w-80 rounded-lg border bg-background shadow-lg">
                  <div className="border-b px-3 py-2 text-xs font-medium text-muted-foreground">
                    Bildirimler
                  </div>
                  <div className="max-h-80 overflow-auto">
                    {(bildirimler?.veriler ?? []).length === 0 && (
                      <p className="px-3 py-6 text-center text-sm text-muted-foreground">
                        Bildiriminiz yok.
                      </p>
                    )}
                    {bildirimler?.veriler.map((b) => (
                      // Tiklaninca goreve gider (kriter 6.3)
                      <button
                        key={b.id}
                        type="button"
                        className={cn(
                          "flex w-full flex-col gap-0.5 border-b px-3 py-2 text-right text-sm hover:bg-accent",
                          !b.okundu && "bg-amber-50/60",
                        )}
                        onClick={async () => {
                          await api.post(`/bildirimler/${b.id}/okundu`);
                          kuyruk.invalidateQueries({ queryKey: ["bildirimler"] });
                          setAcik(false);
                          gezin(`/gorev/${b.gorev_id}`);
                        }}
                      >
                        <span>{b.metin}</span>
                        <span className="text-xs text-muted-foreground">
                          {new Date(b.zaman).toLocaleString("tr-TR")}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="text-left">
              <p className="text-sm font-medium leading-tight">{ben.ad}</p>
              <p className="text-xs text-muted-foreground leading-tight">
                {ROL_ADI[ben.rol]} · {ben.il}
              </p>
            </div>
            <Badge variant="outline">{ben.birim_tur === "merkez" ? "Merkez" : ben.il}</Badge>
            <Button variant="ghost" size="icon" onClick={cikisYap} aria-label="Çıkış">
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-6">{children}</main>
    </div>
  );
}
