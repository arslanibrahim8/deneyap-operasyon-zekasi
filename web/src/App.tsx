/**
 * Uygulama kabugu.
 *
 * Bes ekran src/screens/ altina gelir; rol bazli yonlendirme burada kurulur:
 *   merkez_operasyon  -> operasyon panosu
 *   il_sorumlusu      -> "bugun ne yapmaliyim"
 *   koordinator       -> risk sirali liste + devir kuyrugu
 *   bilgi_yoneticisi  -> kaynak kutuphanesi
 *   yetkili_yonetici  -> yonetici sekmesi
 *
 * Giris ayri ekran degildir (rol yonlendirmesi). Ozel CSS yazilmaz; shadcn/ui kullanilir.
 */
export default function App() {
  return (
    <main>
      <h1>DENEYAP Operasyon Zekâsı</h1>
      <p>Görevi takip etmez, görevin yapılmasını sağlar.</p>
    </main>
  );
}
