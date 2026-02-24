import { useEffect } from "react";
import { useSettings } from "@/hooks/useSettings";

const ACCENT_HSL: Record<string, string> = {
  blue: "211 100% 50%",
  green: "160 84% 39%",
  purple: "263 70% 50%",
  orange: "25 95% 53%",
  rose: "347 77% 50%",
};

export function SettingsApply() {
  const s = useSettings();

  useEffect(() => {
    const root = document.documentElement;
    root.setAttribute("data-font-size", s.fontSize);
    root.setAttribute("data-density", s.density);
    root.setAttribute("data-sidebar", s.sidebarCollapsed ? "collapsed" : "expanded");
    root.setAttribute("lang", s.language === "tr" ? "tr" : "en");
    const hsl = ACCENT_HSL[s.accentColor] ?? ACCENT_HSL.blue;
    root.style.setProperty("--primary", hsl);
    root.style.setProperty("--ring", hsl);
  }, [s.fontSize, s.density, s.sidebarCollapsed, s.accentColor, s.language]);

  return null;
}
