/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_TABANI?: string;
  /** "1" = MSW mock sunucu devrede (arayuz API'yi beklemez), "0" = gercek API */
  readonly VITE_MOCK?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
