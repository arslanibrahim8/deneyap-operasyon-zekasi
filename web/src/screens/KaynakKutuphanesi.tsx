/** Kaynak kütüphanesi — bilgi yöneticisinin açılış ekranı (kabul kriteri 1.1).
 *
 *  Belge SİLİNMEZ, sürümlenir. Bu ekranda silme düğmesi yoktur ve olmayacak:
 *  eski sürüm pasife alınır, kayıtta kalır. Çelişki uyarısı ("eski sürümde %25
 *  idi, yürürlükteki %20") ancak eski sürüm dururken üretilebilir.
 *
 *  Yazma yetkisi yalnızca bu roldedir; merkez operasyon bile kılavuz yükleyemez. */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, BookOpen, FileText, Upload } from "lucide-react";
import { useState } from "react";
import { useBaglamlar, varsayilanBaglam } from "@/api/baglam";
import { api } from "@/api/istemci";
import { SayfaBasligi } from "@/components/SayfaBasligi";
import type { Belge, Celiski, IcerikBoslugRaporu, Sayfa } from "@/api/tipler";
import { Bos, Hata, Yukleniyor } from "@/components/Durumlar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export default function KaynakKutuphanesi() {
  const kuyruk = useQueryClient();
  const [formAcik, setFormAcik] = useState(false);

  const belgeler = useQuery({
    queryKey: ["belgeler"],
    queryFn: () => api.get<Sayfa<Belge>>("/belgeler", { boyut: 50 }),
  });

  const celiskiler = useQuery({
    queryKey: ["celiskiler"],
    queryFn: () => api.get<Sayfa<Celiski>>("/belgeler/celiskiler"),
  });

  const bosluk = useQuery({
    queryKey: ["icerik-boslugu"],
    queryFn: () => api.get<IcerikBoslugRaporu>("/raporlar/icerik-boslugu"),
  });

  const pasifeAl = useMutation({
    mutationFn: (id: number) => api.patch<Belge>(`/belgeler/${id}`, { aktif: false }),
    onSuccess: () => {
      kuyruk.invalidateQueries({ queryKey: ["belgeler"] });
      kuyruk.invalidateQueries({ queryKey: ["celiskiler"] });
    },
  });

  return (
    <div className="flex flex-col gap-5">
      <SayfaBasligi
        ikon={BookOpen}
        baslik="Kaynak Kütüphanesi"
        aciklama="Asistan yalnızca aktif ve tarihi geçerli belgelerden yanıt üretir. Belge silinmez; eski sürüm pasife alınır ve kayıtta kalır — çelişki uyarısı onu hâlâ okuyabilmeli."
        eylem={
          <Button size="sm" onClick={() => setFormAcik((v) => !v)}>
            <Upload className="h-3.5 w-3.5" /> Belge yükle
          </Button>
        }
      />

      {formAcik && <YuklemeFormu onBitti={() => setFormAcik(false)} />}

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Havuzdaki belgeler</CardTitle>
        </CardHeader>
        <CardContent>
          {belgeler.isPending ? (
            <Yukleniyor />
          ) : belgeler.isError ? (
            <Hata hata={belgeler.error} tekrar={() => belgeler.refetch()} />
          ) : belgeler.data.veriler.length === 0 ? (
            <Bos
              baslik="Kaynak havuzu boş"
              oneri="Belge yüklenmeden asistan hiçbir soruya yanıt veremez; tüm sorular koordinatör kuyruğuna düşer."
            />
          ) : (
            <div className="flex flex-col divide-y">
              {belgeler.data.veriler.map((b) => (
                <div key={b.id} className="flex flex-wrap items-center gap-3 py-3">
                  <FileText className="h-4 w-4 shrink-0 text-muted-foreground" />
                  <div className="min-w-0 flex-1">
                    <p className="font-medium">
                      {b.ad} <span className="text-muted-foreground">v{b.surum}</span>
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {b.gecerli_baslangic} — {b.gecerli_bitis ?? "süresiz"} · {b.parca_sayisi} parça
                    </p>
                  </div>
                  <Badge variant={b.aktif ? "basari" : "notr"}>{b.aktif ? "Yürürlükte" : "Pasif"}</Badge>
                  {b.aktif && (
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={pasifeAl.isPending}
                      onClick={() => pasifeAl.mutate(b.id)}
                    >
                      Pasife al
                    </Button>
                  )}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Sürüm çelişkileri</CardTitle>
        </CardHeader>
        <CardContent>
          {celiskiler.isPending ? (
            <Yukleniyor />
          ) : celiskiler.isError ? (
            <Hata hata={celiskiler.error} />
          ) : celiskiler.data.veriler.length === 0 ? (
            <Bos baslik="Çelişki bulunamadı" oneri="Aynı konuda farklı sayısal değer veren iki madde yok." />
          ) : (
            <div className="flex flex-col divide-y">
              {celiskiler.data.veriler.map((c, i) => (
                <div key={i} className="flex items-start gap-2 py-2.5">
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-uyari" />
                  <div className="min-w-0">
                    <p className="text-sm">
                      <span className="font-medium">{c.kaynak_a}</span> → {c.deger_a} {c.birim}
                      <span className="mx-1.5 text-muted-foreground">·</span>
                      <span className="font-medium">{c.kaynak_b}</span> → {c.deger_b} {c.birim}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Geçerlilik tarihi güncel olan esas alınmalıdır.
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">
            İçerik boşluğu
            {bosluk.data && (
              <span className="font-normal text-muted-foreground">
                {" "}
                · {bosluk.data.devredilen}/{bosluk.data.toplam_soru} soru devredildi (%
                {Math.round(bosluk.data.devir_orani * 100)})
              </span>
            )}
          </CardTitle>
        </CardHeader>
        <CardContent>
          {bosluk.isPending ? (
            <Yukleniyor />
          ) : bosluk.isError ? (
            <Hata hata={bosluk.error} />
          ) : bosluk.data.bosluklar.length === 0 ? (
            <Bos
              baslik="Cevaplanamayan terim yok"
              oneri="Devredilen sorulardan havuzda karşılığı olmayan bir terim çıkmadı."
            />
          ) : (
            <>
              <p className="pb-3 text-sm text-muted-foreground">
                Gerçekten sorulmuş ve cevaplanamamış sorulardan çıkarıldı. Hangi kılavuzun eksik
                olduğunun somut cevabı budur.
              </p>
              <div className="flex flex-col divide-y">
                {bosluk.data.bosluklar.map((b) => (
                  <div key={b.terim} className="flex items-start gap-3 py-2.5">
                    <Badge variant="uyari" className="shrink-0">
                      {b.terim} · {b.kez}×
                    </Badge>
                    <p className="text-sm text-muted-foreground">“{b.ornek_soru}”</p>
                  </div>
                ))}
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function YuklemeFormu({ onBitti }: { onBitti: () => void }) {
  const kuyruk = useQueryClient();
  // baglam_id sunucudan okunur; sabit 1 her seed sonrasi kiriliyordu.
  const baglamlar = useBaglamlar();
  const baglamId = varsayilanBaglam(baglamlar.data?.veriler);
  const [ad, setAd] = useState("");
  const [surum, setSurum] = useState("1.0");
  const [baslangic, setBaslangic] = useState(new Date().toISOString().slice(0, 10));
  const [metin, setMetin] = useState("");

  const yukle = useMutation({
    mutationFn: () =>
      api.post<Belge>("/belgeler", {
        ad,
        baglam_id: baglamId,
        surum,
        gecerli_baslangic: baslangic,
        metin,
      }),
    onSuccess: () => {
      kuyruk.invalidateQueries({ queryKey: ["belgeler"] });
      kuyruk.invalidateQueries({ queryKey: ["celiskiler"] });
      onBitti();
    },
  });

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">Yeni belge</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-3">
        <div className="grid gap-3 sm:grid-cols-3">
          <label className="flex flex-col gap-1 text-sm">
            Belge adı
            <Input value={ad} onChange={(e) => setAd(e.target.value)} placeholder="DENEYAP Eğitmen Yönergesi" />
          </label>
          <label className="flex flex-col gap-1 text-sm">
            Sürüm
            <Input value={surum} onChange={(e) => setSurum(e.target.value)} placeholder="2.0" />
          </label>
          <label className="flex flex-col gap-1 text-sm">
            Geçerlilik başlangıcı
            <Input type="date" value={baslangic} onChange={(e) => setBaslangic(e.target.value)} />
          </label>
        </div>
        <label className="flex flex-col gap-1 text-sm">
          Belge metni
          <textarea
            className="min-h-40 rounded-md border bg-background px-3 py-2 text-sm"
            value={metin}
            onChange={(e) => setMetin(e.target.value)}
            placeholder={"[SAYFA 1]\nBÖLÜM 1: …\nMadde 1: …"}
          />
        </label>
        {/* Ayni addaki aktif surum otomatik pasife alinir; kullanici bunu onceden bilmeli */}
        <p className="text-xs text-muted-foreground">
          Aynı addaki yürürlükteki sürüm otomatik olarak pasife alınır. Metin, başlık ve madde
          numaralarına göre bölümlenir; atıf bu parçalara yapılır.
        </p>
        {yukle.isError && <Hata hata={yukle.error} />}
        <div className="flex gap-2">
          <Button size="sm" disabled={!ad || !metin || !baglamId || yukle.isPending} onClick={() => yukle.mutate()}>
            {yukle.isPending ? "Yükleniyor…" : "Yükle ve indeksle"}
          </Button>
          <Button size="sm" variant="outline" onClick={onBitti}>
            Vazgeç
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
