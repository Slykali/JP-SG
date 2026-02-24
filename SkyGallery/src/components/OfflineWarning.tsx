import { useState, useEffect } from "react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/ui/Dialog";
import { useTranslation } from "@/hooks/useTranslation";
import { WifiOff } from "lucide-react";

export function OfflineWarning() {
  const { t } = useTranslation();
  const [isOffline, setIsOffline] = useState(
    typeof navigator !== "undefined" ? !navigator.onLine : false
  );

  useEffect(() => {
    const handleOffline = () => setIsOffline(true);
    const handleOnline = () => setIsOffline(false);
    window.addEventListener("offline", handleOffline);
    window.addEventListener("online", handleOnline);
    return () => {
      window.removeEventListener("offline", handleOffline);
      window.removeEventListener("online", handleOnline);
    };
  }, []);

  return (
    <Dialog open={isOffline} onOpenChange={() => {}}>
      <DialogContent showClose={false} className="gap-4">
        <DialogHeader>
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-destructive/10">
              <WifiOff className="h-5 w-5 text-destructive" aria-hidden />
            </div>
            <DialogTitle className="text-lg">{t("noConnection")}</DialogTitle>
          </div>
        </DialogHeader>
        <p className="text-subtitle text-muted-foreground">
          {t("noConnectionDesc")}
        </p>
      </DialogContent>
    </Dialog>
  );
}
