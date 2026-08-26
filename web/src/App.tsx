/** Uygulama kabuğu ve rol bazlı yönlendirme — madde 1.
 *  Giriş ayrı ekran değildir: oturum yoksa Giriş, varsa rolün açılış ekranı. */
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Yukleniyor } from "@/components/Durumlar";
import { Kabuk } from "@/components/Kabuk";
import { ROL_ANA_SAYFA, OturumSaglayici, useOturum } from "@/oturum";
import BugunNeYapmaliyim from "@/screens/BugunNeYapmaliyim";
import Giris from "@/screens/Giris";
import GorevDetayi from "@/screens/GorevDetayi";
import GorevOlusturma from "@/screens/GorevOlusturma";
import OperasyonPanosu from "@/screens/OperasyonPanosu";

const kuyruk = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
});

/** Yetki YALNIZCA burada yapılmaz — backend her isteği ayrıca reddeder.
 *  Bu sadece kullanıcıya boşuna 403 göstermemek için. */
function Yonlendirici() {
  const { ben, yukleniyor } = useOturum();
  if (yukleniyor) return <Yukleniyor metin="Oturum kontrol ediliyor…" />;
  if (!ben) return <Giris />;

  const anaSayfa = ROL_ANA_SAYFA[ben.rol];
  return (
    <Kabuk>
      <Routes>
        <Route path="/" element={<Navigate to={anaSayfa} replace />} />
        <Route path="/pano" element={<OperasyonPanosu />} />
        <Route path="/bugun" element={<BugunNeYapmaliyim />} />
        <Route path="/gorev-olustur" element={<GorevOlusturma />} />
        <Route path="/gorev/:id" element={<GorevDetayi />} />
        <Route path="/kaynaklar" element={<HenuzYok ad="Kaynak kütüphanesi" />} />
        <Route path="*" element={<Navigate to={anaSayfa} replace />} />
      </Routes>
    </Kabuk>
  );
}

function HenuzYok({ ad }: { ad: string }) {
  return (
    <div className="py-16 text-center">
      <p className="font-medium">{ad}</p>
      <p className="text-sm text-muted-foreground">Bu ekran V1 kapsamında; henüz yapılmadı.</p>
    </div>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={kuyruk}>
      <BrowserRouter>
        <OturumSaglayici>
          <Yonlendirici />
        </OturumSaglayici>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
