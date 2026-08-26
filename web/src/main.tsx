import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

// VITE_MOCK=1 iken mock sunucu devreye girer: arayuz API'yi beklemeden calisir.
// Gun 1 sabahi K3'un ilerleyebilmesinin sebebi budur (.env icinde ayarlanir).
async function baslat(): Promise<void> {
  if (import.meta.env.VITE_MOCK === "1") {
    const { worker } = await import("./api/mock/browser");
    await worker.start({ onUnhandledRequest: "bypass" });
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
