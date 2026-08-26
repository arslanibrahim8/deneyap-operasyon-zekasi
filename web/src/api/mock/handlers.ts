/**
 * Mock sunucu — Kapi 1'de dondurulan API sozlesmesinin sahte karsiligi.
 *
 * Amac: arayuz Gun 1 sabahi API'yi beklemeden calissin. Uc kisilik ekipte en buyuk
 * risk kod degil, birbirini bekleme.
 *
 * KURAL: Alan adlari .claude/rules/20-api-sozlesmesi.md ile BIREBIR aynidir.
 * Burada "deadline" yazip sozlesmede "termin" demek, K3'u bosa calistirir.
 * /kapi-1 komutu bu hizayi denetler.
 */
import { HttpResponse, http } from "msw";

const TABAN = "*/api/v1";

/** Liste donduren her endpoint bu zarfi kullanir. Ciplak dizi donulmez. */
function sayfa<T>(veriler: T[], sayfaNo = 1, boyut = 25) {
  return { veriler, sayfa: sayfaNo, boyut, toplam: veriler.length };
}

function hata(kod: string, mesaj: string, ayrinti: Record<string, unknown> = {}) {
  return { hata: { kod, mesaj, ayrinti } };
}

const GOREVLER = [
  {
    id: 418,
    baslik: "2025 Güz dönemi atölye envanter bildirimi",
    aciklama: "İl atölyesindeki demirbaş listesi güncellenip merkeze iletilecek.",
    sorumlu_id: 12,
    sorumlu_ad: "Selin Aktaş",
    birim_id: 6,
    il: "Ankara",
    baglam_id: 1,
    oncelik: "yuksek",
    termin: "2026-09-15",
    durum: "devam_ediyor",
    kaynak: "genelge",
    gun_farki: -3,
    riskli: true,
  },
  {
    id: 419,
    baslik: "Yeni dönem başvuru duyurusunun il hesaplarından paylaşımı",
    aciklama: "Merkezden gönderilen görsel ve metin il sosyal medya hesaplarında yayımlanacak.",
    sorumlu_id: 27,
    sorumlu_ad: "Burak Özdemir",
    birim_id: 34,
    il: "İzmir",
    baglam_id: 1,
    oncelik: "orta",
    termin: "2026-09-02",
    durum: "gecikti",
    kaynak: "manuel",
    gun_farki: 5,
    riskli: false,
  },
];

export const handlers = [
  http.get(`${TABAN}/saglik`, () => HttpResponse.json({ durum: "ayakta", surum: "0.1.0" })),

  http.post(`${TABAN}/oturum/giris`, () =>
    HttpResponse.json({ erisim_jetonu: "sahte.jwt.jetonu", rol: "il_sorumlusu", birim_id: 6 }),
  ),

  http.get(`${TABAN}/oturum/ben`, () =>
    HttpResponse.json({
      id: 12,
      ad: "Selin Aktaş",
      rol: "il_sorumlusu",
      birim_id: 6,
      birim_tur: "il",
      il: "Ankara",
    }),
  ),

  http.get(`${TABAN}/gorevler`, ({ request }) => {
    const url = new URL(request.url);
    // Kapsam genisletme denemesi: jeton Ankara (6), istek baska birim istiyor -> 403.
    const istenen = url.searchParams.get("birim_id");
    if (istenen && istenen !== "6") {
      return HttpResponse.json(
        hata("kapsam_disi", "Bu birim sizin sorumluluk alanınızda değil.", { birim_id: istenen }),
        { status: 403 },
      );
    }
    const riskli = url.searchParams.get("riskli") === "true";
    return HttpResponse.json(sayfa(riskli ? GOREVLER.filter((g) => g.riskli) : GOREVLER));
  }),

  http.get(`${TABAN}/gorevler/:id`, ({ params }) => {
    const gorev = GOREVLER.find((g) => g.id === Number(params.id));
    return gorev
      ? HttpResponse.json(gorev)
      : HttpResponse.json(hata("bulunamadi", "Görev bulunamadı."), { status: 404 });
  }),

  http.post(`${TABAN}/gorevler/:id/durum`, async ({ request }) => {
    const govde = (await request.json()) as { yeni_durum?: string; aciklama?: string };
    // Aciklama zorunlulugu (kriter 5.3)
    if (["devam_ediyor", "tamamlandi"].includes(govde.yeni_durum ?? "") && !govde.aciklama?.trim()) {
      return HttpResponse.json(
        hata("dogrulama_hatasi", "Bu geçiş için açıklama zorunludur.", { alan: "aciklama" }),
        { status: 422 },
      );
    }
    // Gecersiz gecis (kriter 5.2)
    if (govde.yeni_durum === "gecikti") {
      return HttpResponse.json(
        hata("gecersiz_gecis", "Gecikti durumu yalnızca zamanlanmış iş tarafından yazılır."),
        { status: 409 },
      );
    }
    return HttpResponse.json({ id: 418, durum: govde.yeni_durum });
  }),

  http.get(`${TABAN}/gorevler/:id/olaylar`, () =>
    HttpResponse.json(
      sayfa([
        {
          id: 901,
          tip: "durum_degisikligi",
          eski_durum: "bekliyor",
          yeni_durum: "devam_ediyor",
          aciklama: "Envanter sayımına başlandı.",
          aktor_id: 12,
          aktor_ad: "Selin Aktaş",
          zaman: "2026-08-24T09:12:00Z",
        },
      ]),
    ),
  ),

  http.get(`${TABAN}/gorevler/:id/risk`, () =>
    HttpResponse.json({
      skor: 62,
      gerekce_metni:
        "Bu görev riskli çünkü bu ilin son altı aydaki görevlerinin %60'ı geç tamamlandı, " +
        "sorumlunun 14 açık görevi var ve termine 3 gün kala hâlâ başlanmadı.",
      hesap_zamani: "2026-08-26T06:00:00Z",
    }),
  ),

  // Dondurulmus sema: {metin, guven, atiflar[], durum}
  http.post(`${TABAN}/gorevler/:id/sorular`, async ({ request }) => {
    const govde = (await request.json()) as { metin?: string };
    // Tuzak soru -> yanit vermeme politikasi. Kaynaksiz metin URETILMEZ.
    if ((govde.metin ?? "").toLowerCase().includes("bütçe")) {
      return HttpResponse.json({ metin: "", guven: 0.21, atiflar: [], durum: "devredildi" });
    }
    return HttpResponse.json({
      metin:
        "Envanter bildirimi dönem sonundan en geç 15 gün önce, il koordinatörlüğü üzerinden " +
        "merkeze iletilir. Form EK-3 kullanılır.",
      guven: 0.84,
      atiflar: [{ belge: "DENEYAP Uygulama Kılavuzu 2025", madde: "4.2", sayfa: 17 }],
      durum: "yanitlandi",
    });
  }),

  // Dondurulmus sema: {baslik, aciklama, iller[], oncelik, onerilen_termin, kriterler[]}
  // Bu endpoint HICBIR SEY KAYDETMEZ (kriter 3.4). Insan onay kapisi burada.
  http.post(`${TABAN}/taslaklar/genelgeden`, () =>
    HttpResponse.json(
      sayfa([
        {
          baslik: "Atölye envanter bildirimi",
          aciklama: "Genelge 2025/14 uyarınca demirbaş listesi güncellenecek.",
          iller: ["Ankara", "İzmir", "Trabzon"],
          oncelik: "yuksek",
          onerilen_termin: "2026-09-15",
          kriterler: [
            { metin: "EK-3 formu doldurulmuş", zorunlu: true },
            { metin: "Fotoğraflı envanter eklenmiş", zorunlu: false },
          ],
        },
      ]),
    ),
  ),

  http.get(`${TABAN}/bildirimler`, () =>
    HttpResponse.json(
      sayfa([
        {
          id: 77,
          gorev_id: 418,
          metin: "Termine 3 gün kaldı: 2025 Güz dönemi atölye envanter bildirimi",
          okundu: false,
          zaman: "2026-08-26T06:00:00Z",
        },
      ]),
    ),
  ),

  http.get(`${TABAN}/devirler`, () =>
    HttpResponse.json(
      sayfa([
        {
          id: 5,
          soru_id: 140,
          soru_metni: "Atölye bütçe kalemleri hangi kalemden karşılanıyor?",
          atanan_id: 3,
          cevap: null,
          sss_adayi_mi: false,
        },
      ]),
    ),
  ),
];
