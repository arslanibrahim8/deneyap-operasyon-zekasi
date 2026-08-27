/** Görev oluşturma — madde 3. Tek formda: başlık, açıklama, sorumlu, il, öncelik, termin.
 *  Bir görev birden çok ile aynı anda atanabilir (81 il senaryosu). */
import { useMutation, useQuery } from "@tanstack/react-query";
import { Check, LayoutTemplate, PlusCircle } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useBaglamlar, varsayilanBaglam } from "@/api/baglam";
import { IstekHatasi, api } from "@/api/istemci";
import type { GorevOzeti, Oncelik, Sablon, Sayfa } from "@/api/tipler";
import { SayfaBasligi } from "@/components/SayfaBasligi";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label, Textarea } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

const ONCELIKLER: { deger: Oncelik; ad: string }[] = [
  { deger: "dusuk", ad: "Düşük" },
  { deger: "orta", ad: "Orta" },
  { deger: "yuksek", ad: "Yüksek" },
  { deger: "kritik", ad: "Kritik" },
];

const HIZLI_ILLER = ["Ankara", "İstanbul", "İzmir", "Bursa", "Trabzon", "Konya", "Erzurum", "Gaziantep"];

export default function GorevOlusturma() {
  const gezin = useNavigate();
  const [baslik, setBaslik] = useState("");
  const [aciklama, setAciklama] = useState("");
  const [oncelik, setOncelik] = useState<Oncelik>("orta");
  const [termin, setTermin] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() + 14);
    return d.toISOString().slice(0, 10);
  });
  const [iller, setIller] = useState<string[]>(["Ankara"]);
  const [kriterler, setKriterler] = useState([{ metin: "", zorunlu: true }]);
  const [hata, setHata] = useState<IstekHatasi | null>(null);

  // baglam_id sunucudan okunur; sabit 1 her seed sonrasi kiriliyordu.
  const baglamlar = useBaglamlar();
  const baglamId = varsayilanBaglam(baglamlar.data?.veriler);

  // Sablon YONETIM ekrani yok; uc hazir sablon veritabanindan gelir (kriter 3.3).
  const sablonlar = useQuery({
    queryKey: ["sablonlar"],
    queryFn: () => api.get<Sayfa<Sablon>>("/sablonlar"),
    retry: false,
  });

  /** Sablonu forma DOLDURUR, dogrudan kaydetmez: merkez operasyon il ve termini
   *  gorup onaylamadan gorev olusmaz. */
  const sablonuUygula = (s: Sablon) => {
    const t = new Date();
    t.setDate(t.getDate() + s.varsayilan_sure);
    setBaslik(s.ad);
    setAciklama(`“${s.ad}” şablonundan üretildi. Varsayılan süre ${s.varsayilan_sure} gün.`);
    setTermin(t.toISOString().slice(0, 10));
    setKriterler(s.varsayilan_kriterler.map((k) => ({ metin: k.metin, zorunlu: k.zorunlu })));
  };

  const olustur = useMutation({
    mutationFn: () =>
      api.post<Sayfa<GorevOzeti>>("/gorevler", {
        baslik,
        aciklama,
        baglam_id: baglamId,
        oncelik,
        termin,
        iller,
        kaynak: "manuel",
        kriterler: kriterler.filter((k) => k.metin.trim()),
      }),
    onSuccess: (y) => gezin(`/gorev/${y.veriler[0].id}`),
    onError: (h) => setHata(h instanceof IstekHatasi ? h : null),
  });

  const ilAcKapa = (il: string) =>
    setIller((v) => (v.includes(il) ? v.filter((x) => x !== il) : [...v, il]));

  return (
    <div className="mx-auto max-w-3xl">
      <SayfaBasligi
        ikon={PlusCircle}
        baslik="Görev oluştur"
        aciklama="Seçtiğiniz her il için ayrı bir görev satırı üretilir; durum, termin ve risk skoru il bazında bağımsız işler."
      />

      {(sablonlar.data?.veriler.length ?? 0) > 0 && (
        <Card className="mb-4">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-base">
              <LayoutTemplate className="h-4 w-4" /> Şablondan başla
            </CardTitle>
            <p className="text-sm text-muted-foreground">
              Şablon, kabul kriterlerini ve varsayılan süreyi aşağıdaki forma doldurur. İl ve
              termini onaylamadan görev oluşmaz.
            </p>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {sablonlar.data!.veriler.map((s) => (
              <Button key={s.id} type="button" size="sm" variant="outline" onClick={() => sablonuUygula(s)}>
                {s.ad}
                <Badge variant="notr" className="ms-2">
                  {s.varsayilan_sure} gün · {s.varsayilan_kriterler.length} kriter
                </Badge>
              </Button>
            ))}
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader className="pb-3"><CardTitle className="text-base">Görev bilgileri</CardTitle></CardHeader>
        <CardContent className="flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="baslik">Başlık <span className="text-destructive">*</span></Label>
            <Input id="baslik" value={baslik} onChange={(e) => setBaslik(e.target.value)}
              placeholder="2026 Güz dönemi atölye envanter bildirimi" />
          </div>

          <div className="flex flex-col gap-1.5">
            <Label htmlFor="aciklama">Açıklama</Label>
            <Textarea id="aciklama" value={aciklama} onChange={(e) => setAciklama(e.target.value)}
              placeholder="Görevin nasıl yapılacağını kısaca yazın." />
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="flex flex-col gap-1.5">
              <Label>Öncelik</Label>
              <div className="flex gap-1.5">
                {ONCELIKLER.map((o) => (
                  <Button key={o.deger} type="button" size="sm"
                    variant={oncelik === o.deger ? "default" : "outline"}
                    onClick={() => setOncelik(o.deger)}>
                    {o.ad}
                  </Button>
                ))}
              </div>
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="termin">Termin <span className="text-destructive">*</span></Label>
              <Input id="termin" type="date" value={termin} onChange={(e) => setTermin(e.target.value)} />
            </div>
          </div>

          <div className="flex flex-col gap-1.5">
            <Label>İller <span className="text-destructive">*</span> <span className="font-normal text-muted-foreground">({iller.length} seçili)</span></Label>
            <div className="flex flex-wrap gap-1.5">
              {HIZLI_ILLER.map((il) => (
                <Button key={il} type="button" size="sm"
                  variant={iller.includes(il) ? "default" : "outline"} onClick={() => ilAcKapa(il)}>
                  {iller.includes(il) && <Check className="h-3 w-3" />} {il}
                </Button>
              ))}
            </div>
            <p className="text-xs text-muted-foreground">
              Sorumlu, seçilen ilin il sorumlusu olarak otomatik atanır.
            </p>
          </div>

          <div className="flex flex-col gap-1.5">
            <Label>Kabul kriterleri</Label>
            {kriterler.map((k, i) => (
              <div key={i} className="flex items-center gap-2">
                <Input value={k.metin} placeholder="EK-3 formu eksiksiz dolduruldu"
                  onChange={(e) => setKriterler((v) => v.map((x, j) => (j === i ? { ...x, metin: e.target.value } : x)))} />
                <Button type="button" size="sm" variant={k.zorunlu ? "default" : "outline"}
                  onClick={() => setKriterler((v) => v.map((x, j) => (j === i ? { ...x, zorunlu: !x.zorunlu } : x)))}>
                  {k.zorunlu ? "Zorunlu" : "İsteğe bağlı"}
                </Button>
              </div>
            ))}
            <Button type="button" size="sm" variant="ghost" className="self-start"
              onClick={() => setKriterler((v) => [...v, { metin: "", zorunlu: false }])}>
              + Kriter ekle
            </Button>
            <p className="text-xs text-muted-foreground">
              Zorunlu kriterler işaretlenmeden görev Tamamlandı'ya geçirilemez.
            </p>
          </div>

          {hata && (
            <div className="rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm">
              <p className="font-medium text-destructive">{hata.hata.mesaj}</p>
              {Object.entries(hata.hata.ayrinti ?? {}).map(([alan, m]) => (
                <p key={alan} className="text-muted-foreground">{alan}: {String(m)}</p>
              ))}
            </div>
          )}

          <div className="flex items-center gap-3 border-t pt-4">
            <Button disabled={!baslik.trim() || iller.length === 0 || !baglamId || olustur.isPending}
              onClick={() => { setHata(null); olustur.mutate(); }}>
              {olustur.isPending ? "Oluşturuluyor…" : `${iller.length} il için görev oluştur`}
            </Button>
            {iller.length > 1 && <Badge variant="bilgi">{iller.length} ayrı görev satırı üretilecek</Badge>}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
