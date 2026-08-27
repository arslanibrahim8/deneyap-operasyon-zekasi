/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    container: { center: true, padding: "1.5rem", screens: { "2xl": "1400px" } },
    extend: {
      fontFamily: {
        // Inter yuklenemezse (cevrimdisi demo) sistem yiginina duser
        sans: ["Inter var", "Inter", "system-ui", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
      colors: {
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        primary: { DEFAULT: "hsl(var(--primary))", foreground: "hsl(var(--primary-foreground))" },
        secondary: {
          DEFAULT: "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },
        destructive: {
          DEFAULT: "hsl(var(--destructive))",
          foreground: "hsl(var(--destructive-foreground))",
        },
        muted: { DEFAULT: "hsl(var(--muted))", foreground: "hsl(var(--muted-foreground))" },
        accent: { DEFAULT: "hsl(var(--accent))", foreground: "hsl(var(--accent-foreground))" },
        card: { DEFAULT: "hsl(var(--card))", foreground: "hsl(var(--card-foreground))" },

        // Durum renkleri — dogrudan adiyla kullanilir: text-uyari, bg-basari/10
        uyari: "hsl(var(--uyari))",
        basari: "hsl(var(--basari))",
        bilgi: "hsl(var(--bilgi))",

        yuzey: {
          batik: "hsl(var(--yuzey-batik))",
          yukselti: "hsl(var(--yuzey-yukselti))",
        },
        kenarcubugu: {
          DEFAULT: "hsl(var(--kenar-cubugu))",
          metin: "hsl(var(--kenar-cubugu-metin))",
          aktif: "hsl(var(--kenar-cubugu-aktif))",
        },
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 3px)",
        sm: "calc(var(--radius) - 6px)",
      },
      boxShadow: {
        // Koyu temada golge is gormez; yukseklik ince bir ust kenarla verilir
        kart: "0 1px 2px 0 rgb(0 0 0 / 0.04), 0 1px 3px 0 rgb(0 0 0 / 0.06)",
        yukselti: "0 10px 30px -12px rgb(0 0 0 / 0.25)",
      },
      keyframes: {
        "belir-yukari": {
          from: { opacity: "0", transform: "translateY(6px)" },
          to: { opacity: "1", transform: "none" },
        },
        "ac-asagi": {
          from: { opacity: "0", transform: "translateY(-4px) scale(0.98)" },
          to: { opacity: "1", transform: "none" },
        },
        parilti: {
          "100%": { transform: "translateX(100%)" },
        },
        nabiz: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.35" },
        },
      },
      animation: {
        "belir-yukari": "belir-yukari 0.28s cubic-bezier(0.22, 1, 0.36, 1) both",
        "ac-asagi": "ac-asagi 0.16s ease-out both",
        parilti: "parilti 1.6s infinite",
        nabiz: "nabiz 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
};
