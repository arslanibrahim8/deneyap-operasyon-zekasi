import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";

// VITE_MOCK=1 iken mock sunucu devreye girer: arayuz API'yi beklemeden calisir.
// Gun 1 sabahi K3'un ilerleyebilmesinin sebebi budur (.env icinde ayarlanir).
async function baslat(): Promise<void> {
  if (import.meta.env.VITE_MOCK === "1") {  // gercek API varken kapali tutulur
    try {
      const { worker } = await import("./api/mock/browser");
      await worker.start({ onUnhandledRequest: "bypass" });
    } catch (e) {
      // Mock baslatilamadi (service worker dosyasi yok olabilir: npm run postinstall).
      // Uygulama yine de acilir; istekler gercek API'ye gider.
      console.warn("Mock sunucu baslatilamadi, gercek API kullanilacak:", e);
    }
  }

  const kok = document.getElementById("kok");
  if (!kok) throw new Error("#kok bulunamadi");

  ReactDOM.createRoot(kok).render(
    <React.StrictMode>
      <App />
    </React.StrictMode>,
  );
}

void baslat();
