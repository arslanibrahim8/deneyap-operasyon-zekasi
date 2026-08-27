/** Genelgeden toplu görev üretimi — merkez operasyon (kabul kriteri 3.4).
 *
 *  İNSAN ONAY KAPISI BU EKRANDIR. Üretim ucu hiçbir şey kaydetmez; taslaklar
 *  aşağıda DÜZENLENEBİLİR bir tabloda açılır. "Kaydet" düğmesine basılana kadar
 *  veritabanında tek satır oluşmaz.
 *
 *  Her taslak önceliğinin ve termininin gerekçesini yanında taşır: merkez
 *  operasyon neyi neden düzelttiğini bilmeden düzeltemez. */
import { useMutation } from "@tanstack/react-query";
import { CheckCircle2, FileStack, FileWarning, Sparkles } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useBaglamlar, varsayilanBaglam } from "@/api/baglam";
import { api } from "@/api/istemci";
import { SayfaBasligi } from "@/components/SayfaBasligi";
import type { GorevOzeti, GorevTaslagi, Oncelik, Sayfa, TaslakYaniti } from "@/api/tipler";
import { Hata } from "@/components/Durumlar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

const ONCELIKLER: Oncelik[] = ["dusuk", "orta", "yuksek", "kritik"];
const ONCELIK_ADI: Record<Oncelik, string> = {
  dusuk: "Düşük",
  orta: "Orta",
  yuksek: "Yüksek",
  kritik: "Kritik",
};

export default function GenelgedenUretim() {
  const gezin = useNavigate();
  const [metin, setMetin] = useState("");
  const [taslaklar, setTaslaklar] = useState<GorevTaslagi[] | null>(null);
  const [secili, setSecili] = useState<Set<number>>(new Set());

  // baglam_id sunucudan okunur; sabit 1 her seed sonrasi kiriliyordu.
  const baglamlar = useBaglamlar();
  const baglamId = varsayilanBaglam(baglamlar.data?.veriler);

  const uret = useMutation({
    mutationFn: () => api.post<TaslakYaniti>("/taslaklar/genelgeden", { metin, baglam_id: baglamId }),
    onSuccess: (y) => {
      setTaslaklar(y.taslaklar);
      setSecili(new Set(y.taslaklar.map((_, i) => i)));
    },
  });

  const kaydet = useMutation({
    mutationFn: () =>
      api.post<Sayfa<GorevOzeti>>("/gorevler/toplu", {
        baglam_id: baglamId,
        taslaklar: (taslaklar ?? []).filter((_, i) => secili.has(i)),
      }),
    onSuccess: () => gezin("/pano"),
  });

  const guncelle = (i: number, yama: Partial<GorevTaslagi>) =>
    setTaslaklar((t) => t!.map((x, j) => (j === i ? { ...x, ...yama } : x)));

  const seciliSayisi = secili.size;
  const uretilecekGorev = (taslaklar ?? [])
    .filter((_, i) => secili.has(i))
    .reduce((t, x) => t + x.iller.length, 0);

  return (
    <div className="flex flex-col gap-5">
      <div>
        <SayfaBasligi
          ikon={FileStack}
          baslik="Genelgeden Görev Üretimi"
          aciklama="Üretilen taslaklar kaydedilmez. Aşağıda düzeltir, seçer ve onaylarsınız; veritabanına ancak ondan sonra yazılır. İnsan onay kapısı tam burasıdır."
        />
      </div>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Genelge metni</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-3">
          <textarea
            className="min-h-48 rounded-md border bg-background px-3 py-2 font-mono text-sm"
            placeholder={"Sayı: 2026/14\nKonu: Dönem Sonu İşlemleri\n\nTüm illerde … 15 Eylül 2026 tarihine kadar ivedilikle tamamlanması gerekmektedir."}
            value={metin}
            onChange={(e) => setMetin(e.target.value)}
          />
          {uret.isError && <Hata hata={uret.error} />}
          <div className="flex items-center gap-3">
            <Button disabled={metin.trim().length < 20 || !baglamId || uret.isPending} onClick={() => uret.mutate()}>
              <Sparkles className="mr-1.5 h-3.5 w-3.5" />
              {uret.isPending ? "Okunuyor…" : "Taslak üret"}
            </Button>
            <span className="text-xs text-muted-foreground">
              Kural tabanlı çıkarım — model çağrısı yok, aynı metin her zaman aynı taslağı verir.
            </span>
          </div>
        </CardContent>
      </Card>

      {taslaklar !== null && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex flex-wrap items-center gap-2 text-base">
              Taslaklar
              <Badge variant="uyari">
                <FileWarning className="mr-1 h-3 w-3" /> Henüz kaydedilmedi
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            {taslaklar.length === 0 && (
              <p className="py-8 text-center text-sm text-muted-foreground">
                Bu metinden aksiyon tarif eden bir paragraf çıkarılamadı. Başlık ve imza satırları
                elenir; iş tarif eden en az bir paragraf gerekir.
              </p>
            )}

            {taslaklar.map((t, i) => (
              <div
                key={i}
                className={`rounded-lg border p-3 ${secili.has(i) ? "" : "opacity-50"}`}
              >
                <div className="flex items-start gap-3">
                  <input
                    type="checkbox"
                    className="mt-1.5"
                    checked={secili.has(i)}
                    onChange={(e) =>
                      setSecili((s) => {
                        const y = new Set(s);
                        e.target.checked ? y.add(i) : y.delete(i);
                        return y;
                      })
                    }
                  />
                  <div className="flex min-w-0 flex-1 flex-col gap-2.5">
                    <Input
                      value={t.baslik}
                      onChange={(e) => guncelle(i, { baslik: e.target.value })}
                      className="font-medium"
                    />

                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs text-muted-foreground">Öncelik</span>
                      {ONCELIKLER.map((o) => (
                        <Button
                          key={o}
                          size="sm"
                          variant={t.oncelik === o ? "default" : "outline"}
                          onClick={() => guncelle(i, { oncelik: o })}
                        >
                          {ONCELIK_ADI[o]}
                        </Button>
                      ))}
                      <span className="ml-2 text-xs text-muted-foreground">Termin</span>
                      <Input
                        type="date"
                        className="h-9 w-40"
                        value={t.onerilen_termin}
                        onChange={(e) => guncelle(i, { onerilen_termin: e.target.value })}
                      />
                      <Badge variant="outline">{t.iller.length} il</Badge>
                    </div>

                    {/* Gerekcesiz oneri gosterilmez: neden bu oncelik, neden bu termin */}
                    <p className="text-xs text-muted-foreground">
                      <strong>Gerekçe:</strong> {t.gerekce}
                    </p>

                    <p className="line-clamp-2 text-sm text-muted-foreground">{t.aciklama}</p>

                    <div className="flex flex-wrap gap-1.5">
                      {t.kriterler.map((k, j) => (
                        <Badge key={j} variant={k.zorunlu ? "uyari" : "outline"}>
                          {k.zorunlu ? "Zorunlu · " : ""}
                          {k.metin}
                        </Badge>
                      ))}
                    </div>

                    <p className="text-xs text-muted-foreground">
                      İller: {t.iller.slice(0, 8).join(", ")}
                      {t.iller.length > 8 ? ` … (+${t.iller.length - 8})` : ""}
                    </p>
                  </div>
                </div>
              </div>
            ))}

            {kaydet.isError && <Hata hata={kaydet.error} />}

            {taslaklar.length > 0 && (
              <div className="flex flex-wrap items-center gap-3 border-t pt-3">
                <Button disabled={seciliSayisi === 0 || !baglamId || kaydet.isPending} onClick={() => kaydet.mutate()}>
                  <CheckCircle2 className="mr-1.5 h-3.5 w-3.5" />
                  {kaydet.isPending ? "Kaydediliyor…" : `${seciliSayisi} taslağı onayla ve kaydet`}
                </Button>
                <span className="text-sm text-muted-foreground">
                  {uretilecekGorev} görev satırı oluşacak — il başına bir satır.
                </span>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
