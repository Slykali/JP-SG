import { useCallback, useState, useEffect, useRef } from "react";
import { useDropzone } from "react-dropzone";
import { useQueryClient } from "@tanstack/react-query";
import {
  Upload as UploadIcon,
  FileImage,
  Loader2,
  X,
  ZoomIn,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import { PageContainer } from "@/layout/PageContainer";
import { Button } from "@/ui/Button";
import { Card } from "@/ui/Card";
import { Input } from "@/ui/Input";
import { useToast } from "@/ui/Toast";
import { apiUpload, getFileUrl } from "@/lib/api";
import type { PhotoRecord, UploadMetadata } from "@/lib/api";
import { cn } from "@/lib/utils";
import { PhotoRulesModal } from "@/components/PhotoRulesModal";
import { useTranslation } from "@/hooks/useTranslation";
import {
  Dialog,
  DialogContent,
  DialogTitle,
} from "@/ui/Dialog";

const RULES_HIDDEN_SESSION_KEY = "skygallery_upload_rules_hidden_session";

const defaultMetadata: UploadMetadata = {
  registration: "",
  aircraftType: "",
  airline: "",
  airport: "",
  cameraMake: "",
  cameraModel: "",
  lensModel: "",
  focalLength: "",
  shutterSpeed: "",
  iso: "",
  dateTaken: "",
};

interface DraftItem {
  id: string;
  file: File;
  metadata: UploadMetadata;
  status: "draft" | "uploading" | "done" | "error";
  photo?: PhotoRecord;
  error?: string;
  objectUrl?: string;
}

export function Upload() {
  const { addToast } = useToast();
  const { t } = useTranslation();
  const queryClient = useQueryClient();
  const [items, setItems] = useState<DraftItem[]>([]);
  const [rulesOpen, setRulesOpen] = useState(false);
  const [dontShowRulesAgain, setDontShowRulesAgain] = useState(false);
  const [previewIndex, setPreviewIndex] = useState<number | null>(null);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const objectUrlsRef = useRef<Set<string>>(new Set());

  useEffect(() => {
    if (sessionStorage.getItem(RULES_HIDDEN_SESSION_KEY) === "1") return;
    setRulesOpen(true);
  }, []);

  useEffect(() => {
    return () => {
      objectUrlsRef.current.forEach((url) => URL.revokeObjectURL(url));
      objectUrlsRef.current.clear();
    };
  }, []);

  useEffect(() => {
    if (items.length === 0 && previewIndex !== null) setPreviewIndex(null);
  }, [items.length, previewIndex]);

  const handleRulesClose = (open: boolean) => {
    setRulesOpen(open);
    if (!open && dontShowRulesAgain) {
      sessionStorage.setItem(RULES_HIDDEN_SESSION_KEY, "1");
    }
  };

  const addItem = useCallback((file: File) => {
    const id = crypto.randomUUID();
    const objectUrl = URL.createObjectURL(file);
    objectUrlsRef.current.add(objectUrl);
    setItems((prev) => [
      ...prev,
      {
        id,
        file,
        metadata: { ...defaultMetadata },
        status: "draft" as const,
        objectUrl,
      },
    ]);
  }, []);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      acceptedFiles.forEach((file) => addItem(file));
      addToast({ title: `${acceptedFiles.length} ${t("filesAdded")}`, type: "default" });
    },
    [addItem, addToast, t]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [".jpg", ".jpeg", ".png", ".heic", ".webp"] },
    multiple: true,
    noClick: false,
  });

  const updateItemMetadata = (itemId: string, meta: Partial<UploadMetadata>) => {
    setItems((prev) =>
      prev.map((it) =>
        it.id === itemId ? { ...it, metadata: { ...it.metadata, ...meta } } : it
      )
    );
  };

  const draftCount = items.filter((it) => it.status === "draft").length;
  const uploadingCount = items.filter((it) => it.status === "uploading").length;
  const canUpload = draftCount > 0 && uploadingCount === 0;

  const startUpload = useCallback(() => {
    if (items.some((it) => it.status === "draft")) setConfirmOpen(true);
  }, [items]);

  const uploadAll = useCallback(async () => {
    setConfirmOpen(false);
    const drafts = items.filter((it) => it.status === "draft");
    if (drafts.length === 0) return;
    for (const item of drafts) {
      setItems((prev) =>
        prev.map((it) =>
          it.id === item.id ? { ...it, status: "uploading" as const } : it
        )
      );
      try {
        const photo = await apiUpload(item.file, item.metadata);
        setItems((prev) =>
          prev.map((it) =>
            it.id === item.id
              ? { ...it, status: "done" as const, photo: photo as PhotoRecord }
              : it
          )
        );
      } catch (e) {
        setItems((prev) =>
          prev.map((it) =>
            it.id === item.id
              ? { ...it, status: "error" as const, error: String(e) }
              : it
          )
        );
        addToast({ title: t("uploadFailed"), description: String(e), type: "error" });
      }
    }
    queryClient.invalidateQueries({ queryKey: ["photos"] });
    queryClient.invalidateQueries({ queryKey: ["pending-photos"] });
  }, [items, queryClient, addToast, t]);

  const removeItem = (itemId: string) => {
    const item = items.find((it) => it.id === itemId);
    if (item?.objectUrl) {
      URL.revokeObjectURL(item.objectUrl);
      objectUrlsRef.current.delete(item.objectUrl);
    }
    setItems((prev) => prev.filter((it) => it.id !== itemId));
    if (previewIndex !== null) {
      const idx = items.findIndex((it) => it.id === itemId);
      if (idx === previewIndex) setPreviewIndex(null);
      else if (idx < previewIndex) setPreviewIndex(previewIndex - 1);
    }
  };

  const getPreviewSrc = (item: DraftItem) => {
    if (item.status === "done" && item.photo?.originalPath) {
      return getFileUrl(item.photo.thumbnailPath || item.photo.originalPath || "");
    }
    return item.objectUrl || "";
  };

  const previewItem = previewIndex !== null ? items[previewIndex] : null;
  const previewSrc = previewItem ? getPreviewSrc(previewItem) : "";

  return (
    <PageContainer>
      <PhotoRulesModal
        open={rulesOpen}
        onOpenChange={handleRulesClose}
        dontShowAgain={dontShowRulesAgain}
        onDontShowAgainChange={setDontShowRulesAgain}
      />

      {/* Confirm upload */}
      <Dialog open={confirmOpen} onOpenChange={setConfirmOpen}>
        <DialogContent className="gap-4" showClose={true}>
          <DialogTitle>{t("uploadConfirmTitle")}</DialogTitle>
          <p className="text-subtitle text-muted-foreground">
            {t("uploadConfirmMessage")} <strong>{draftCount}</strong>
          </p>
          <div className="flex gap-2 justify-end">
            <Button variant="outline" onClick={() => setConfirmOpen(false)}>
              {t("cancel")}
            </Button>
            <Button
              onClick={() => {
                uploadAll();
              }}
            >
              {t("confirmUpload")}
            </Button>
          </div>
        </DialogContent>
      </Dialog>

      {/* Full-screen loading overlay during upload */}
      {uploadingCount > 0 && (
        <div className="fixed inset-0 z-40 flex flex-col items-center justify-center gap-4 bg-background/90 backdrop-blur-sm">
          <Loader2 className="h-12 w-12 animate-spin text-primary" aria-hidden />
          <p className="text-title font-medium">{t("uploadingProgress")}</p>
          <p className="text-caption text-muted-foreground">
            {items.filter((i) => i.status === "uploading" || i.status === "done").length} / {items.length}
          </p>
        </div>
      )}

      <div
        {...getRootProps()}
        className={cn(
          "rounded-2xl border-2 border-dashed border-border/60 p-12 text-center transition-colors cursor-pointer",
          "hover:border-foreground/25 hover:bg-muted/40",
          isDragActive && "border-primary/50 bg-muted/40"
        )}
      >
        <input {...getInputProps()} aria-label="Drop photos" />
        <UploadIcon className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
        <p className="text-title font-medium mb-1">{t("dropPhotos")}</p>
        <p className="text-caption text-muted-foreground mb-4">
          {t("uploadHint")}{" "}
          <button
            type="button"
            onClick={(e) => { e.stopPropagation(); setRulesOpen(true); }}
            className="text-primary hover:underline font-medium"
          >
            {t("generalRules")}
          </button>
        </p>
        <p className="text-caption text-muted-foreground">
          {t("uploadStep1Hint")}
        </p>
      </div>

      {items.length > 0 && (
        <div className="mt-8 space-y-4 animate-fade-in">
          <div className="flex flex-wrap gap-2 items-center justify-between">
            <p className="text-subtitle text-muted-foreground">
              {t("addMetadata")} ({items.length})
            </p>
            <Button onClick={startUpload} disabled={!canUpload}>
              <UploadIcon className="h-4 w-4 mr-2" />
              {t("navUpload")} ({draftCount})
            </Button>
          </div>

          <div className="space-y-2 max-h-[60vh] overflow-auto">
            {items.map((item, index) => (
              <Card key={item.id} className="flex flex-col sm:flex-row gap-4 p-4">
                <div className="flex items-start gap-3 shrink-0">
                  <button
                    type="button"
                    className="relative rounded-lg overflow-hidden bg-muted w-28 h-28 shrink-0 focus:outline-none focus:ring-2 focus:ring-ring"
                    onClick={() => setPreviewIndex(index)}
                  >
                    {getPreviewSrc(item) ? (
                      <img
                        src={getPreviewSrc(item)}
                        alt={item.file.name}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <FileImage className="h-10 w-10 text-muted-foreground" />
                      </div>
                    )}
                    {item.status === "uploading" && (
                      <div className="absolute inset-0 bg-black/50 flex items-center justify-center">
                        <Loader2 className="h-8 w-8 animate-spin text-white" />
                      </div>
                    )}
                    <div className="absolute bottom-1 right-1 rounded bg-black/60 p-1">
                      <ZoomIn className="h-4 w-4 text-white" />
                    </div>
                  </button>
                  <div className="min-w-0 flex-1">
                    <p className="text-body font-medium truncate">{item.file.name}</p>
                    <p className="text-caption text-muted-foreground">
                      {item.status === "draft" && t("addMetadataOptional")}
                      {item.status === "uploading" && t("processing")}
                      {item.status === "done" && t("done")}
                      {item.status === "error" && (item.error || t("failed"))}
                    </p>
                  </div>
                  <div className="flex items-center gap-1">
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      onClick={() => setPreviewIndex(index)}
                      aria-label={t("preview")}
                    >
                      <ZoomIn className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      onClick={() => removeItem(item.id)}
                      aria-label={t("removeFile")}
                    >
                      <X className="h-4 w-4" />
                    </Button>
                  </div>
                </div>

                <div className="flex-1 grid grid-cols-2 sm:grid-cols-3 gap-2 text-left">
                  <Input
                    placeholder={t("registration")}
                    value={item.metadata.registration}
                    onChange={(e) => updateItemMetadata(item.id, { registration: e.target.value })}
                    className="h-9"
                    disabled={item.status === "uploading"}
                  />
                  <Input
                    placeholder={t("aircraftType")}
                    value={item.metadata.aircraftType}
                    onChange={(e) => updateItemMetadata(item.id, { aircraftType: e.target.value })}
                    className="h-9"
                    disabled={item.status === "uploading"}
                  />
                  <Input
                    placeholder={t("airport")}
                    value={item.metadata.airport}
                    onChange={(e) => updateItemMetadata(item.id, { airport: e.target.value })}
                    className="h-9"
                    disabled={item.status === "uploading"}
                  />
                  <Input
                    placeholder={t("cameraModelPlaceholder")}
                    value={item.metadata.cameraModel}
                    onChange={(e) => updateItemMetadata(item.id, { cameraModel: e.target.value })}
                    className="h-9"
                    disabled={item.status === "uploading"}
                  />
                  <Input
                    placeholder={t("focalLengthPlaceholder")}
                    value={item.metadata.focalLength}
                    onChange={(e) => updateItemMetadata(item.id, { focalLength: e.target.value })}
                    className="h-9"
                    disabled={item.status === "uploading"}
                  />
                  <Input
                    placeholder={t("dateTakenPlaceholder")}
                    value={item.metadata.dateTaken}
                    onChange={(e) => updateItemMetadata(item.id, { dateTaken: e.target.value })}
                    className="h-9"
                    disabled={item.status === "uploading"}
                  />
                </div>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Preview modal */}
      <Dialog open={previewIndex !== null} onOpenChange={(open) => !open && setPreviewIndex(null)}>
        <DialogContent
          className="max-w-[95vw] max-h-[95vh] w-full p-0 gap-0 overflow-hidden bg-black/95"
          showClose={true}
        >
          <DialogTitle className="sr-only">{t("preview")}</DialogTitle>
          {previewItem && previewSrc && (
            <div className="relative flex items-center justify-center min-h-[70vh]">
              <button
                type="button"
                className="absolute left-2 top-1/2 -translate-y-1/2 z-10 rounded-full p-2 bg-white/10 hover:bg-white/20 text-white"
                onClick={(e) => {
                  e.stopPropagation();
                  setPreviewIndex((i) => (i === null ? null : Math.max(0, i - 1)));
                }}
                aria-label="Previous"
              >
                <ChevronLeft className="h-8 w-8" />
              </button>
              <img
                src={previewSrc}
                alt={previewItem.file.name}
                className="max-w-full max-h-[85vh] object-contain"
                onClick={(e) => e.stopPropagation()}
              />
              <button
                type="button"
                className="absolute right-2 top-1/2 -translate-y-1/2 z-10 rounded-full p-2 bg-white/10 hover:bg-white/20 text-white"
                onClick={(e) => {
                  e.stopPropagation();
                  setPreviewIndex((i) =>
                    i === null ? null : Math.min(items.length - 1, i + 1)
                  );
                }}
                aria-label="Next"
              >
                <ChevronRight className="h-8 w-8" />
              </button>
            </div>
          )}
          {previewItem && (
            <p className="text-caption text-white/80 px-4 py-2 truncate text-center border-t border-white/10">
              {previewItem.file.name}
              {previewIndex !== null && items.length > 1 && (
                <span className="ml-2">({previewIndex + 1} / {items.length})</span>
              )}
            </p>
          )}
        </DialogContent>
      </Dialog>
    </PageContainer>
  );
}
