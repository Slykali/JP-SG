import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/ui/Dialog";
import { Button } from "@/ui/Button";
import { useTranslation } from "@/hooks/useTranslation";

interface PhotoRulesModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  dontShowAgain?: boolean;
  onDontShowAgainChange?: (value: boolean) => void;
}

export function PhotoRulesModal({
  open,
  onOpenChange,
  dontShowAgain = false,
  onDontShowAgainChange,
}: PhotoRulesModalProps) {
  const { t } = useTranslation();

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-lg max-h-[85vh] overflow-y-auto" showClose>
        <DialogHeader>
          <DialogTitle>{t("generalRules")}</DialogTitle>
        </DialogHeader>

        <div className="space-y-4 text-body text-foreground">
          <section>
            <h3 className="text-subtitle font-semibold text-foreground mb-1">
              {t("imageQuality")}
            </h3>
            <p className="text-muted-foreground">{t("imageQualityText")}</p>
          </section>
          <section>
            <h3 className="text-subtitle font-semibold text-foreground mb-1">
              {t("composition")}
            </h3>
            <p className="text-muted-foreground">{t("compositionText")}</p>
          </section>
          <section>
            <h3 className="text-subtitle font-semibold text-foreground mb-1">
              {t("editing")}
            </h3>
            <p className="text-muted-foreground">{t("editingText")}</p>
          </section>
          <section>
            <h3 className="text-subtitle font-semibold text-foreground mb-1">
              {t("fileFormat")}
            </h3>
            <p className="text-muted-foreground">{t("fileFormatText")}</p>
          </section>
          <section>
            <h3 className="text-subtitle font-semibold text-foreground mb-1">
              {t("metadata")}
            </h3>
            <p className="text-muted-foreground">{t("metadataText")}</p>
          </section>

          <h3 className="text-subtitle font-semibold text-foreground pt-2">
            {t("notAccepted")}
          </h3>
          <section>
            <h4 className="text-caption font-semibold text-foreground mb-0.5">
              {t("watermarks")}
            </h4>
            <p className="text-muted-foreground text-caption">{t("watermarksText")}</p>
          </section>
          <section>
            <h4 className="text-caption font-semibold text-foreground mb-0.5">
              {t("duplicates")}
            </h4>
            <p className="text-muted-foreground text-caption">{t("duplicatesText")}</p>
          </section>
          <section>
            <h4 className="text-caption font-semibold text-foreground mb-0.5">
              {t("unsafeContent")}
            </h4>
            <p className="text-muted-foreground text-caption">{t("unsafeContentText")}</p>
          </section>
        </div>

        <DialogFooter className="flex-col sm:flex-row gap-3">
          {onDontShowAgainChange && (
            <label className="flex items-center gap-2 cursor-pointer order-first sm:order-none sm:mr-auto">
              <input
                type="checkbox"
                checked={dontShowAgain}
                onChange={(e) => onDontShowAgainChange(e.target.checked)}
                className="rounded border-border"
              />
              <span className="text-caption text-muted-foreground">
                {t("dontShowAgainSession")}
              </span>
            </label>
          )}
          <Button onClick={() => onOpenChange(false)}>{t("gotIt")}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
