/** Göreve gömülü prosedür asistanı — V1'in en güçlü iddiası görünür olduğu yer.
 *
 *  İki şeyi aynı ekranda göstermek zorundayız:
 *    · yanıt geldiğinde HER İDDİANIN ATFI (hangi belge, hangi madde, hangi sayfa)
 *    · yanıt gelmediğinde NEDEN gelmediği ve sorunun nereye gittiği
 *
 *  İkincisi birincisinden önemli. "Muhtemelen şöyledir" diyen bir asistan il
 *  sorumlusunu yanlış işlem yapmaya ikna eder; sessiz kalan asistan yalnızca bir
 *  insanın zamanını alır. Bu panel o sessizliği bir hata gibi değil, bir güvence
 *  gibi gösterir — kırmızı değil kehribar, ve yanında ne olacağını yazar.
 *
 *  Renkler tema değişkenlerinden gelir; sabit `amber-50` koyu temada okunmuyordu. */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  BookOpen,
  CornerDownLeft,
  Loader2,
  MessageCircleQuestion,
  Quote,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
import { useState } from "react";
import { api } from "@/api/istemci";
import type { AsistanYaniti, Atif, Sayfa, SoruGecmisi } from "@/api/tipler";
import { Hata } from "@/components/Durumlar";
import { BolumBasligi } from "@/components/SayfaBasligi";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Iskelet } from "@/components/ui/skeleton";

const ORNEK_SORULAR = [
  "Bu görevi hangi koşullarda kapatabilirim?",
  "Yoklama formları ne zamana kadar girilmeli?",
  "Hasarlı malzeme tutanağı kaç saat içinde iletilir?",
];

export function AsistanPaneli({ gorevId }: { gorevId: string }) {
  const kuyruk = useQueryClient();
  const [soru, setSoru] = useState("");
  const [sonYanit, setSonYanit] = useState<AsistanYaniti | null>(null);

  const gecmis = useQuery({
    queryKey: ["sorular", gorevId],
    queryFn: () => api.get<Sayfa<SoruGecmisi>>(`/gorevler/${gorevId}/sorular`),
  });

  const sor = useMutation({
    mutationFn: () => api.post<AsistanYaniti>(`/gorevler/${gorevId}/sorular`, { metin: soru }),
    onSuccess: (y) => {
      setSonYanit(y);
      setSoru("");
      kuyruk.invalidateQueries({ queryKey: ["sorular", gorevId] });
      kuyruk.invalidateQueries({ queryKey: ["bildirimler"] });
    },
  });

  const gonderilebilir = soru.trim().length >= 3 && !sor.isPending;

  return (
    <div className="overflow-hidden rounded-lg border bg-card shadow-kart">
      <BolumBasligi
        baslik="Prosedür asistanı"
        not="Yalnızca yürürlükteki kılavuzlardan yanıtlar ve dayandığı maddeyi gösterir."
        eylem={
          <span className="hidden rounded-md border bg-muted/60 p-1.5 text-primary sm:block">
            <MessageCircleQuestion className="h-4 w-4" />
          </span>
        }
      />

      <div className="flex flex-col gap-4 p-5">
        <div className="flex gap-2">
          <div className="relative flex-1">
            <Input
              value={soru}
              placeholder="Bu görevi kapatmak için hangi kriterler gerekli?"
              onChange={(e) => setSoru(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && gonderilebilir) sor.mutate();
              }}
              className="pl-3 pr-9"
            />
            <CornerDownLeft className="pointer-events-none absolute left-3 top-1/2 hidden h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground sm:block" />
          </div>
          <Button disabled={!gonderilebilir} onClick={() => sor.mutate()}>
            {sor.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            Sor
          </Button>
        </div>

        {/* Bos ekranda ne sorulacagini gostermek, arama kutusundan cok daha etkili */}
        {!sonYanit && !sor.isPending && (
          <div className="flex flex-wrap gap-1.5">
            {ORNEK_SORULAR.map((s) => (
              <button
                key={s}
                type="button"
                onClick={() => setSoru(s)}
                className="rounded-full border px-3 py-1 text-xs text-muted-foreground transition-colors hover:border-foreground/25 hover:bg-accent hover:text-foreground"
              >
                {s}
              </button>
            ))}
          </div>
        )}

        {sor.isPending && <Iskelet className="h-24 rounded-md" />}
        {sor.isError && <Hata hata={sor.error} />}
        {sonYanit && <YanitKarti yanit={sonYanit} />}

        {/* ── Geçmiş ── */}
        {gecmis.isPending ? (
          <Iskelet className="h-16 rounded-md" />
        ) : gecmis.isError ? (
          <Hata hata={gecmis.error} />
        ) : gecmis.data.veriler.length === 0 ? (
          <p className="border-t pt-4 text-center text-sm text-muted-foreground">
            Bu göreve henüz soru sorulmadı.
          </p>
        ) : (
          <div className="border-t pt-1">
            <p className="py-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Geçmiş sorular
            </p>
            <div className="divide-y">
              {gecmis.data.veriler.map((s) => (
                <div key={s.soru_id} className="flex flex-col gap-1.5 py-3">
                  <p className="text-sm font-medium leading-snug">{s.soru}</p>
                  <p className="text-xs text-muted-foreground">
                    {s.soran} · {new Date(s.zaman).toLocaleString("tr-TR")}
                  </p>
                  {s.durum === "yanitlandi" ? (
                    <>
                      <p className="text-sm leading-relaxed text-muted-foreground">{s.metin}</p>
                      <AtifListesi atiflar={s.atiflar} />
                    </>
                  ) : (
                    <Badge variant="uyari" nokta className="self-start">
                      Koordinatöre devredildi
                    </Badge>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function YanitKarti({ yanit }: { yanit: AsistanYaniti }) {
  // Devir bir hata degil, bir guvence. Kirmizi degil kehribar gosterilir.
  if (yanit.durum === "devredildi") {
    return (
      <div className="animate-belir-yukari rounded-md border border-uyari/30 bg-uyari/[0.07] p-4">
        <div className="flex flex-wrap items-center gap-2">
          <ShieldAlert className="h-4 w-4 shrink-0 text-uyari" />
          <span className="text-sm font-medium">Bu soruya kaynakla cevap veremedim</span>
          <Badge variant="notr" className="ms-auto sayisal">
            güven %{Math.round(yanit.guven * 100)}
          </Badge>
        </div>
        <p className="mt-2 text-sm leading-relaxed">{yanit.devir_gerekcesi}</p>
        <p className="mt-2 border-t border-uyari/20 pt-2 text-xs leading-relaxed text-muted-foreground">
          Soru koordinatör kuyruğuna düştü; cevaplandığında bildirim alacaksınız.
          <b className="font-medium text-foreground"> Uydurma bir cevapla kapatılmadı</b> — kaynakta
          karşılığı olmayan soruya cevap üretmiyoruz.
        </p>
      </div>
    );
  }

  const modelli = yanit.uretim_yolu === "model";
  return (
    <div className="animate-belir-yukari rounded-md border bg-muted/40 p-4">
      <div className="flex flex-wrap items-center gap-2">
        {modelli ? (
          <Sparkles className="h-4 w-4 shrink-0 text-primary" />
        ) : (
          <Quote className="h-4 w-4 shrink-0 text-primary" />
        )}
        <span className="text-sm font-medium">Yanıt</span>
        <Badge variant="basari" className="sayisal">
          güven %{Math.round(yanit.guven * 100)}
        </Badge>
        {/* Kullanici cumlenin nereden geldigini bilmeden guvenemez */}
        <Badge
          variant="outline"
          title={
            modelli
              ? "Model kaynağı yeniden ifade etti ve çıktı kaynakla mekanik olarak karşılaştırıldı"
              : "Kaynak metnin kendi cümlesi; hiçbir model dokunmadı"
          }
        >
          {modelli
            ? `Yeniden ifade · dayanak %${Math.round((yanit.dayanak_orani ?? 0) * 100)}`
            : "Kaynağın kendi cümlesi"}
        </Badge>
      </div>

      <p className="mt-3 border-r-2 border-primary/40 pr-3 text-sm leading-relaxed">
        {yanit.metin}
      </p>

      <div className="mt-3">
        <AtifListesi atiflar={yanit.atiflar} />
      </div>

      {yanit.celiski_uyarisi && (
        <p className="mt-3 flex items-start gap-2 rounded-md border border-uyari/30 bg-uyari/[0.07] p-2.5 text-xs leading-relaxed">
          <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-uyari" />
          {yanit.celiski_uyarisi}
        </p>
      )}
    </div>
  );
}

/** Her iddiaya atif. Atifsiz yanit gosterilmez. */
function AtifListesi({ atiflar }: { atiflar: Atif[] }) {
  if (atiflar.length === 0) return null;
  return (
    <div className="flex flex-wrap items-center gap-1.5">
      <BookOpen className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
      {atiflar.map((a) => (
        <Badge key={a.parca_id} variant="outline" className="font-normal">
          {a.belge}
          {a.madde ? ` · ${a.madde}` : ""}
          {a.sayfa ? ` · s.${a.sayfa}` : ""}
        </Badge>
      ))}
    </div>
  );
}
