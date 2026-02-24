import { useCallback } from "react";
import { useSettings } from "@/hooks/useSettings";
import { translations, type Language, type TranslationKey } from "@/lib/i18n";

export function useTranslation() {
  const { language } = useSettings();

  const t = useCallback(
    (key: TranslationKey): string => {
      const lang = language in translations ? language : "en";
      const dict = translations[lang as Language] as Record<TranslationKey, string>;
      return dict[key] ?? (translations.en as Record<TranslationKey, string>)[key] ?? key;
    },
    [language]
  );

  return { t, language };
}
