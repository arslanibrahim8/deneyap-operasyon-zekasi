/** Uygulama kabuğu ve rol bazlı yönlendirme — madde 1.
 *  Giriş ayrı ekran değildir: oturum yoksa Giriş, varsa rolün açılış ekranı. */
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Yukleniyor } from "@/components/Durumlar";
import { Kabuk } from "@/components/Kabuk";
import { ROL_ANA_SAYFA, OturumSaglayici, useOturum } from "@/oturum";
import BugunNeYapmaliyim from "@/screens/BugunNeYapmaliyim";
import DevirKuyrugu from "@/screens/DevirKuyrugu";
import GenelgedenUretim from "@/screens/GenelgedenUretim";
import Giris from "@/screens/Giris";
import GorevDetayi from "@/screens/GorevDetayi";
import GorevOlusturma from "@/screens/GorevOlusturma";
import KaynakKutuphanesi from "@/screens/KaynakKutuphanesi";
import OperasyonPanosu from "@/screens/OperasyonPanosu";
import Raporlar from "@/screens/Raporlar";
import RiskListesi from "@/screens/RiskListesi";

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
        <Route path="/genelgeden" element={<GenelgedenUretim />} />
        <Route path="/risk" element={<RiskListesi />} />
        <Route path="/devirler" element={<DevirKuyrugu />} />
        <Route path="/kaynaklar" element={<KaynakKutuphanesi />} />
        <Route path="/raporlar" element={<Raporlar />} />
        <Route path="*" element={<Navigate to={anaSayfa} replace />} />
      </Routes>
    </Kabuk>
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
