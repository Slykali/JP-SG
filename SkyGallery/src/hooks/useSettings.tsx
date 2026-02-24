import { createContext, useCallback, useContext, useEffect, useState } from "react";

export type FontSize = "sm" | "base" | "lg";
export type Density = "compact" | "comfortable" | "spacious";
export type AccentColor = "blue" | "green" | "purple" | "orange" | "rose";
export type Language = "en" | "tr";

export const DOCK_PATHS = ["/", "/upload", "/search", "/moderation", "/admin", "/settings"] as const;

export interface AppSettings {
  fontSize: FontSize;
  density: Density;
  accentColor: AccentColor;
  language: Language;
  sidebarCollapsed: boolean;
  dockOrder: string[];
  dockHidden: string[];
  screensaverEnabled: boolean;
  screensaverMinutes: number;
  animationsEnabled: boolean;
  reducedMotion: boolean;
}

const DEFAULT: AppSettings = {
  fontSize: "base",
  density: "comfortable",
  accentColor: "blue",
  language: "en",
  sidebarCollapsed: false,
  dockOrder: [...DOCK_PATHS],
  dockHidden: [],
  screensaverEnabled: true,
  screensaverMinutes: 5,
  animationsEnabled: true,
  reducedMotion: false,
};

const STORAGE_KEY = "skygallery_settings";

function load(): AppSettings {
  try {
    const s = localStorage.getItem(STORAGE_KEY);
    if (s) {
      const parsed = JSON.parse(s) as Partial<AppSettings>;
      return { ...DEFAULT, ...parsed };
    }
  } catch {}
  return { ...DEFAULT };
}

function save(s: AppSettings) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(s));
  } catch {}
}

interface SettingsContextValue extends AppSettings {
  setSettings: (s: Partial<AppSettings>) => void;
}

const SettingsContext = createContext<SettingsContextValue | null>(null);

export function SettingsProvider({ children }: { children: React.ReactNode }) {
  const [settings, setSettingsState] = useState<AppSettings>(load);

  useEffect(() => {
    save(settings);
  }, [settings]);

  const setSettings = useCallback((partial: Partial<AppSettings>) => {
    setSettingsState((prev) => {
      const next = { ...prev, ...partial };
      return next;
    });
  }, []);

  return (
    <SettingsContext.Provider value={{ ...settings, setSettings }}>
      {children}
    </SettingsContext.Provider>
  );
}

export function useSettings() {
  const ctx = useContext(SettingsContext);
  if (!ctx) throw new Error("useSettings must be used within SettingsProvider");
  return ctx;
}
