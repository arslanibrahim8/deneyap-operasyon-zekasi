/** Uygulama kabugu: rol bazli gezinme, bildirim kuyrugu, model durumu.
 *
 *  Ust seritte yatay menu yerine KENAR CUBUGU var. Sebep bicimsel degil:
 *  yatay menude rol basina 2-4 baglanti sayfanin ustunde kayboluyordu ve
 *  ekranin ne ise yaradigi hic yazmiyordu. Kenar cubugu her baglantiya bir
 *  ikon ve gruba bir baslik verir; kullanici uygulamanin sinirlarini bir
 *  bakista gorur.
 *
 *  Menude gizlemek YETMEZ; backend her istegi ayrica reddeder. Bu liste
 *  yalnizca kullaniciya bosuna 403 gostermemek icin — yetki kaynagi degil. */
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Bell,
  BookOpen,
  Check,
  ChevronsLeft,
  ClipboardList,
  Cpu,
  FileStack,
  Inbox,
  LayoutDashboard,
  ListTodo,
  LogOut,
  Menu,
  Moon,
  PlusCircle,
  ShieldAlert,
  Sun,
  X,
} from "lucide-react";
import { useEffect, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { api } from "@/api/istemci";
import type { Bildirim, Sayfa } from "@/api/tipler";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { ROL_ADI, useOturum } from "@/oturum";

const MENU = [
  {
    grup: "Operasyon",
    ogeler: [
      {
        yol: "/pano",
        ad: "Operasyon Panosu",
        ikon: LayoutDashboard,
        roller: ["merkez_operasyon", "koordinator", "yetkili_yonetici"],
      },
      {
        yol: "/bugun",
        ad: "Bugün Ne Yapmalıyım",
        ikon: ListTodo,
        roller: ["il_sorumlusu"],
      },
      {
        yol: "/risk",
        ad: "Risk Listesi",
        ikon: ShieldAlert,
        roller: ["koordinator"],
      },
    ],
  },
  {
    grup: "Görev üretimi",
    ogeler: [
      {
        yol: "/gorev-olustur",
        ad: "Görev Oluştur",
        ikon: PlusCircle,
        roller: ["merkez_operasyon"],
      },
      {
        yol: "/genelgeden",
        ad: "Genelgeden Üret",
        ikon: FileStack,
        roller: ["merkez_operasyon"],
      },
    ],
  },
  {
    grup: "Bilgi",
    ogeler: [
      {
        yol: "/devirler",
        ad: "Devir Kuyruğu",
        ikon: Inbox,
        roller: ["koordinator"],
      },
      {
        yol: "/kaynaklar",
        ad: "Kaynak Kütüphanesi",
        ikon: BookOpen,
        roller: ["bilgi_yoneticisi", "koordinator", "merkez_operasyon"],
      },
      {
        yol: "/raporlar",
        ad: "Raporlar",
        ikon: ClipboardList,
        roller: ["yetkili_yonetici"],
      },
    ],
  },
] as const;

// ── Tema ─────────────────────────────────────────────────────────────────────
// Nobet ekrani gun boyu acik kalir; koyu varsayilan bu yuzden. Tercih
// tarayicida saklanir, sunucuya gitmez.
function useTema() {
  const [koyu, setKoyu] = useState(() => {
    try {
      return localStorage.getItem("tema") !== "acik";
    } catch {
      return true;
    }
  });
  useEffect(() => {
    document.documentElement.classList.toggle("dark", koyu);
    try {
      localStorage.setItem("tema", koyu ? "koyu" : "acik");
    } catch {
      /* gizli sekmede yazilamaz; tema yine calisir */
    }
  }, [koyu]);
  return [koyu, () => setKoyu((v) => !v)] as const;
}

/** Yerel model bagli mi? Bagli degilse urun yine calisir — kural motoruyla. */
function ModelRozeti() {
  const { data } = useQuery({
    queryKey: ["saglik"],
    queryFn: () => api.ham<{ yapay_zeka?: { model_hazir: boolean; sebep: string } }>("/saglik"),
    staleTime: 60_000,
    retry: false,
  });
  const yz = data?.yapay_zeka;
  if (!yz) return null;
  return (
    <div
      className="flex items-center gap-2 rounded-md border border-white/10 px-2.5 py-1.5 text-[11px] text-kenarcubugu-metin"
      title={yz.sebep}
    >
      <Cpu className={cn("h-3.5 w-3.5", yz.model_hazir ? "text-kenarcubugu-aktif" : "opacity-60")} />
      <span className="truncate">{yz.model_hazir ? "Yerel model bağlı" : "Kural motoru"}</span>
    </div>
  );
}

export function Kabuk({ children }: { children: React.ReactNode }) {
  const { ben, cikisYap } = useOturum();
  const gezin = useNavigate();
  const kuyruk = useQueryClient();
  const [bildirimAcik, setBildirimAcik] = useState(false);
  const [menuAcik, setMenuAcik] = useState(false);
  const [koyu, temaDegistir] = useTema();

  const { data: bildirimler } = useQuery({
    queryKey: ["bildirimler"],
    queryFn: () => api.get<Sayfa<Bildirim>>("/bildirimler", { boyut: 20 }),
    refetchInterval: 30_000,
    enabled: !!ben,
  });
  const okunmamis = bildirimler?.veriler.filter((b) => !b.okundu) ?? [];

  if (!ben) return <>{children}</>;

  const gruplar = MENU.map((g) => ({
    ...g,
    ogeler: g.ogeler.filter((o) => (o.roller as readonly string[]).includes(ben.rol)),
  })).filter((g) => g.ogeler.length > 0);

  const kenarCubugu = (
    <div className="flex h-full flex-col bg-kenarcubugu text-kenarcubugu-metin">
      <Link
        to="/"
        className="flex items-center gap-2.5 border-b border-white/10 px-5 py-4"
        onClick={() => setMenuAcik(false)}
      >
        <img src="/simge.svg" alt="" className="h-8 w-8 rounded-lg" />
        <div className="leading-tight">
          <p className="text-sm font-semibold text-white">DENEYAP</p>
          <p className="text-[11px] text-kenarcubugu-metin/80">Operasyon Zekâsı</p>
        </div>
      </Link>

      <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-4">
        {gruplar.map((g) => (
          <div key={g.grup}>
            <p className="px-2.5 pb-1.5 text-[10px] font-semibold uppercase tracking-wider text-kenarcubugu-metin/50">
              {g.grup}
            </p>
            <div className="space-y-0.5">
              {g.ogeler.map((o) => (
                <NavLink
                  key={o.yol}
                  to={o.yol}
                  onClick={() => setMenuAcik(false)}
                  className={({ isActive }) =>
                    cn(
                      "group flex items-center gap-2.5 rounded-md px-2.5 py-2 text-sm transition-colors",
                      isActive
                        ? "bg-white/10 font-medium text-white"
                        : "hover:bg-white/5 hover:text-white",
                    )
                  }
                >
                  {({ isActive }) => (
                    <>
                      <o.ikon
                        className={cn(
                          "h-4 w-4 shrink-0",
                          isActive ? "text-kenarcubugu-aktif" : "opacity-70",
                        )}
                      />
                      <span className="truncate">{o.ad}</span>
                      {isActive && (
                        <span className="ml-auto h-4 w-0.5 rounded-full bg-kenarcubugu-aktif" />
                      )}
                    </>
                  )}
                </NavLink>
              ))}
            </div>
          </div>
        ))}
      </nav>

      <div className="space-y-2 border-t border-white/10 p-3">
        <ModelRozeti />
        <div className="flex items-center gap-2 rounded-md px-1 py-1">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-kenarcubugu-aktif/15 text-xs font-semibold text-kenarcubugu-aktif">
            {ben.ad
              .split(" ")
              .map((p) => p[0])
              .slice(0, 2)
              .join("")}
          </div>
          <div className="min-w-0 flex-1 leading-tight">
            <p className="truncate text-xs font-medium text-white">{ben.ad}</p>
            <p className="truncate text-[11px] text-kenarcubugu-metin/70">
              {ROL_ADI[ben.rol]} · {ben.birim_tur === "merkez" ? "Merkez" : ben.il}
            </p>
          </div>
          <button
            type="button"
            onClick={cikisYap}
            aria-label="Çıkış"
            className="rounded-md p-1.5 text-kenarcubugu-metin/70 transition-colors hover:bg-white/10 hover:text-white"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-yuzey-batik">
      {/* Masaustu kenar cubugu */}
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-60 lg:block">{kenarCubugu}</aside>

      {/* Mobil cekmece */}
      {menuAcik && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <button
            type="button"
            aria-label="Menüyü kapat"
            className="absolute inset-0 bg-black/60"
            onClick={() => setMenuAcik(false)}
          />
          <aside className="absolute inset-y-0 left-0 w-64 animate-ac-asagi shadow-yukselti">
            <button
              type="button"
              onClick={() => setMenuAcik(false)}
              className="absolute right-2 top-3 z-10 rounded-md p-1.5 text-white/70 hover:bg-white/10"
              aria-label="Kapat"
            >
              <ChevronsLeft className="h-4 w-4" />
            </button>
            {kenarCubugu}
          </aside>
        </div>
      )}

      <div className="lg:pl-60">
        <header className="sticky top-0 z-30 border-b bg-background/85 backdrop-blur">
          <div className="flex h-14 items-center gap-3 px-4 sm:px-6">
            <Button
              variant="ghost"
              size="icon"
              className="lg:hidden"
              onClick={() => setMenuAcik(true)}
              aria-label="Menü"
            >
              <Menu className="h-5 w-5" />
            </Button>

            <Badge variant="outline" nokta className="hidden sm:flex">
              {ben.birim_tur === "merkez" ? "Tüm iller · merkez kapsamı" : `${ben.il} kapsamı`}
            </Badge>

            <div className="ml-auto flex items-center gap-1">
              <Button
                variant="ghost"
                size="icon"
                onClick={temaDegistir}
                aria-label={koyu ? "Açık temaya geç" : "Koyu temaya geç"}
              >
                {koyu ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
              </Button>

              <div className="relative">
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => setBildirimAcik((v) => !v)}
                  aria-label={`Bildirimler${okunmamis.length ? ` (${okunmamis.length} okunmamış)` : ""}`}
                >
                  <Bell className="h-4 w-4" />
                  {okunmamis.length > 0 && (
                    <span className="sayisal absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-destructive px-1 text-[10px] font-semibold text-destructive-foreground">
                      {okunmamis.length}
                    </span>
                  )}
                </Button>

                {bildirimAcik && (
                  <>
                    <button
                      type="button"
                      aria-label="Kapat"
                      className="fixed inset-0 z-40 cursor-default"
                      onClick={() => setBildirimAcik(false)}
                    />
                    <div className="absolute right-0 z-50 mt-2 w-[22rem] animate-ac-asagi overflow-hidden rounded-lg border bg-card shadow-yukselti">
                      <div className="flex items-center justify-between border-b px-4 py-2.5">
                        <p className="text-sm font-semibold">Bildirimler</p>
                        <div className="flex items-center gap-1">
                          {okunmamis.length > 0 && (
                            <Badge variant="destructive">{okunmamis.length} yeni</Badge>
                          )}
                          <button
                            type="button"
                            onClick={() => setBildirimAcik(false)}
                            className="rounded p-1 text-muted-foreground hover:bg-muted"
                            aria-label="Kapat"
                          >
                            <X className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </div>

                      <div className="max-h-[26rem] overflow-y-auto">
                        {(bildirimler?.veriler ?? []).length === 0 && (
                          <div className="px-4 py-10 text-center">
                            <Check className="mx-auto h-6 w-6 text-basari/70" />
                            <p className="mt-2 text-sm font-medium">Bildiriminiz yok</p>
                            <p className="mt-1 text-xs text-muted-foreground">
                              Termini yaklaşan veya geçen bir görev olduğunda burada belirir.
                            </p>
                          </div>
                        )}
                        {bildirimler?.veriler.map((b) => (
                          // Tiklaninca goreve gider (kabul kriteri 6.3)
                          <button
                            key={b.id}
                            type="button"
                            className={cn(
                              "flex w-full items-start gap-3 border-b px-4 py-3 text-left transition-colors last:border-0 hover:bg-accent/60",
                              !b.okundu && "bg-primary/[0.06]",
                            )}
                            onClick={async () => {
                              await api.post(`/bildirimler/${b.id}/okundu`);
                              kuyruk.invalidateQueries({ queryKey: ["bildirimler"] });
                              setBildirimAcik(false);
                              gezin(`/gorev/${b.gorev_id}`);
                            }}
                          >
                            <span
                              className={cn(
                                "mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full",
                                b.okundu ? "bg-transparent" : "bg-primary",
                              )}
                            />
                            <span className="min-w-0 flex-1">
                              <span className="block text-sm leading-snug">{b.metin}</span>
                              <span className="mt-1 block truncate text-xs text-muted-foreground">
                                {b.gorev_basligi} · {new Date(b.zaman).toLocaleString("tr-TR")}
                              </span>
                            </span>
                          </button>
                        ))}
                      </div>
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        </header>

        <main className="mx-auto max-w-[1400px] animate-belir-yukari px-4 py-6 sm:px-6">
          {children}
        </main>
      </div>
    </div>
  );
}
