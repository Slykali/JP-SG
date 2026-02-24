import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState, useCallback, useEffect } from "react";
import { CheckSquare, Check, X, ImageIcon } from "lucide-react";
import { PageContainer } from "@/layout/PageContainer";
import { Button } from "@/ui/Button";
import { Badge } from "@/ui/Badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from "@/ui/Dialog";
import { Input } from "@/ui/Input";
import { Skeleton } from "@/ui/Skeleton";
import { EmptyState } from "@/components/EmptyState";
import { useToast } from "@/ui/Toast";
import { api, getFileUrl } from "@/lib/api";
import { cn } from "@/lib/utils";

interface PendingPhoto {
  id: string;
  filename: string;
  status: string;
  thumbnailPath?: string | null;
  originalPath?: string | null;
}

export function Moderation() {
  const { addToast } = useToast();
  const queryClient = useQueryClient();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [rejectReason, setRejectReason] = useState("");
  const [rejectDialogOpen, setRejectDialogOpen] = useState(false);
  const [photoToReject, setPhotoToReject] = useState<string | null>(null);

  const { data: pending = [], isLoading } = useQuery({
    queryKey: ["pending-photos"],
    queryFn: () => api<PendingPhoto[]>("/api/photos?status=pending"),
  });

  const selected = pending.find((p) => p.id === selectedId) ?? pending[0];

  useEffect(() => {
    if (pending.length > 0 && !selectedId) setSelectedId(pending[0].id);
  }, [pending, selectedId]);

  const updateStatus = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) =>
      api(`/api/photos/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["pending-photos"] });
      queryClient.invalidateQueries({ queryKey: ["photos"] });
    },
  });

  const handleApprove = useCallback(
    async (id: string) => {
      try {
        await updateStatus.mutateAsync({ id, status: "APPROVED" });
        addToast({ title: "Photo approved", type: "success" });
        setSelectedId((prev) => (prev === id ? pending.filter((p) => p.id !== id)[0]?.id ?? null : prev));
      } catch (e) {
        addToast({ title: "Failed", description: String(e), type: "error" });
      }
    },
    [addToast, pending, updateStatus]
  );

  const handleRejectClick = (id: string) => {
    setPhotoToReject(id);
    setRejectReason("");
    setRejectDialogOpen(true);
  };

  const handleRejectConfirm = useCallback(async () => {
    if (!photoToReject) return;
    try {
      await updateStatus.mutateAsync({ id: photoToReject, status: "REJECTED" });
      addToast({
        title: "Photo rejected",
        description: rejectReason || "No reason provided",
        type: "default",
      });
      setRejectDialogOpen(false);
      setPhotoToReject(null);
      setRejectReason("");
      setSelectedId((prev) =>
        prev === photoToReject ? pending.filter((p) => p.id !== photoToReject)[0]?.id ?? null : prev
      );
    } catch (e) {
      addToast({ title: "Failed", description: String(e), type: "error" });
    }
  }, [photoToReject, rejectReason, addToast, pending, updateStatus]);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (!selected) return;
      if (e.key === "j" && !e.metaKey) {
        e.preventDefault();
        const idx = pending.findIndex((p) => p.id === selected.id);
        if (idx < pending.length - 1) setSelectedId(pending[idx + 1].id);
      }
      if (e.key === "k" && !e.metaKey) {
        e.preventDefault();
        const idx = pending.findIndex((p) => p.id === selected.id);
        if (idx > 0) setSelectedId(pending[idx - 1].id);
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [selected, pending]);

  if (isLoading) {
    return (
      <PageContainer>
        <div className="flex gap-6">
          <Skeleton className="w-64 h-96" />
          <Skeleton className="flex-1 h-96" />
        </div>
      </PageContainer>
    );
  }

  if (pending.length === 0) {
    return (
      <PageContainer>
        <EmptyState
          icon={CheckSquare}
          title="No photos to moderate"
          description="All photos have been reviewed."
        />
      </PageContainer>
    );
  }

  return (
    <PageContainer maxWidth="full">
      <div className="flex gap-6 h-[calc(100vh-12rem)]">
        <aside className="w-72 shrink-0 flex flex-col border-r border-border/50 pr-4">
          <p className="text-caption text-muted-foreground mb-3">
            {pending.length} pending
          </p>
          <div className="flex-1 overflow-auto space-y-1">
            {pending.map((photo) => (
              <button
                key={photo.id}
                onClick={() => setSelectedId(photo.id)}
                className={cn(
                  "w-full text-left rounded-lg p-3 transition-colors",
                  "hover:bg-accent",
                  selectedId === photo.id && "bg-accent"
                )}
              >
                <p className="text-body truncate">{photo.filename}</p>
                <Badge variant="warning" className="mt-1 text-caption">
                  Pending
                </Badge>
              </button>
            ))}
          </div>
        </aside>

        <div className="flex-1 flex flex-col min-w-0">
          <div className="flex-1 rounded-2xl border border-border/50 bg-muted overflow-hidden flex items-center justify-center">
            {selected && (selected.thumbnailPath || selected.originalPath) ? (
              <img
                src={getFileUrl(selected.thumbnailPath || selected.originalPath || "")}
                alt={selected.filename}
                className="w-full h-full object-contain"
              />
            ) : (
              <ImageIcon className="h-24 w-24 text-muted-foreground" />
            )}
          </div>
          <div className="flex items-center gap-4 mt-4">
            <Button
              onClick={() => selected && handleApprove(selected.id)}
              className="bg-emerald-600 hover:bg-emerald-700"
            >
              <Check className="h-4 w-4 mr-2" />
              Approve
            </Button>
            <Button
              variant="destructive"
              onClick={() => selected && handleRejectClick(selected.id)}
            >
              <X className="h-4 w-4 mr-2" />
              Reject
            </Button>
          </div>
        </div>
      </div>

      <Dialog open={rejectDialogOpen} onOpenChange={setRejectDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Reject photo</DialogTitle>
          </DialogHeader>
          <div className="py-4">
            <Input
              placeholder="Reason for rejection (optional)"
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
            />
          </div>
          <DialogFooter>
            <Button variant="secondary" onClick={() => setRejectDialogOpen(false)}>
              Cancel
            </Button>
            <Button variant="destructive" onClick={handleRejectConfirm}>
              Reject
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </PageContainer>
  );
}
