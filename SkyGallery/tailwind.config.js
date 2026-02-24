/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        primary: { DEFAULT: "hsl(var(--primary))", foreground: "hsl(var(--primary-foreground))" },
        muted: { DEFAULT: "hsl(var(--muted))", foreground: "hsl(var(--muted-foreground))" },
        accent: { DEFAULT: "hsl(var(--accent))", foreground: "hsl(var(--accent-foreground))" },
        card: { DEFAULT: "hsl(var(--card))", foreground: "hsl(var(--card-foreground))" },
        sidebar: { DEFAULT: "hsl(var(--sidebar))", foreground: "hsl(var(--sidebar-foreground))" },
      },
      fontFamily: {
        sans: [
          '"Plus Jakarta Sans"',
          "-apple-system",
          "BlinkMacSystemFont",
          "Helvetica Neue",
          "sans-serif",
        ],
      },
      fontSize: {
        "display-lg": ["2.5rem", { lineHeight: "1.2", letterSpacing: "-0.02em" }],
        "display": ["2rem", { lineHeight: "1.25", letterSpacing: "-0.02em" }],
        "title-lg": ["1.5rem", { lineHeight: "1.3", letterSpacing: "-0.015em" }],
        "title": ["1.25rem", { lineHeight: "1.35", letterSpacing: "-0.01em" }],
        "subtitle": ["1rem", { lineHeight: "1.4" }],
        "body": ["0.9375rem", { lineHeight: "1.5" }],
        "caption": ["0.8125rem", { lineHeight: "1.4" }],
      },
      spacing: {
        "4.5": "1.125rem",
        "18": "4.5rem",
        "sidebar": "15rem",
        "topbar": "3.25rem",
      },
      borderRadius: {
        "xl": "1rem",
        "2xl": "1.25rem",
        "3xl": "1.5rem",
        "pill": "9999px",
      },
      boxShadow: {
        "sm": "0 1px 2px 0 rgb(0 0 0 / 0.04)",
        "card": "0 2px 8px -2px rgb(0 0 0 / 0.06), 0 4px 16px -4px rgb(0 0 0 / 0.04)",
        "card-hover": "0 8px 24px -4px rgb(0 0 0 / 0.08), 0 12px 40px -8px rgb(0 0 0 / 0.06)",
        "glass": "0 0 0 1px rgb(255 255 255 / 0.08) inset",
        "apple": "0 4px 24px -4px rgb(0 0 0 / 0.12), 0 8px 48px -8px rgb(0 0 0 / 0.08)",
        "apple-dark": "0 4px 24px -4px rgb(0 0 0 / 0.4), 0 8px 48px -8px rgb(0 0 0 / 0.3)",
      },
      backdropBlur: {
        "glass": "20px",
        "apple": "24px",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        fadeOut: {
          "0%": { opacity: "1" },
          "100%": { opacity: "0" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(4px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        zoomIn: {
          "0%": { opacity: "0", transform: "scale(0.95)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
        zoomOut: {
          "0%": { opacity: "1", transform: "scale(1)" },
          "100%": { opacity: "0", transform: "scale(0.95)" },
        },
      },
      animation: {
        "fade-in": "fadeIn 0.2s ease-out",
        "fade-out": "fadeOut 0.2s ease-out",
        "zoom-in": "zoomIn 0.2s ease-out",
        "zoom-out": "zoomOut 0.2s ease-out",
      },
    },
  },
  plugins: [],
};
