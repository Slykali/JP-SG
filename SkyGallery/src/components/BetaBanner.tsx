import { useTranslation } from "@/hooks/useTranslation";

export function BetaBanner() {
  const { t } = useTranslation();
  return (
    <div
      className="bg-amber-500/8 dark:bg-amber-500/12 border-b border-amber-500/15 text-amber-800 dark:text-amber-200/90"
      role="status"
      aria-label="Beta notice"
    >
      <div className="flex items-center justify-center gap-2.5 py-2.5 px-5 text-caption font-medium tracking-tight">
        <span className="rounded-md bg-amber-500/15 dark:bg-amber-500/20 px-2 py-0.5 font-semibold uppercase tracking-wider text-[11px]">
          Beta
        </span>
        <span>{t("betaBannerText")}</span>
      </div>
    </div>
  );
}
