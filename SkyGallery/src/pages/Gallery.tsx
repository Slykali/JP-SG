import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { LayoutGrid, ImageIcon } from "lucide-react";
import { PageContainer } from "@/layout/PageContainer";
import { Badge } from "@/ui/Badge";
import { Skeleton } from "@/ui/Skeleton";
import { Tabs, TabsList, TabsTrigger } from "@/ui/Tabs";
import { EmptyState } from "@/components/EmptyState";
import { useState } from "react";
import { api, getFileUrl } from "@/lib/api";
import { useTranslation } from "@/hooks/useTranslation";

interface Photo {
  id: string;
  filename: string;
  status: string;
  thumbnailPath?: string | null;
  originalPath?: string | null;
}

function PhotoCard({
  photo,
  t,
}: {
  photo: Photo;
  t: (key: "approved" | "pending" | "all") => string;
}) {
  const statusVariant =
    photo.status === "APPROVED"
      ? "success"
      : photo.status === "REJECTED"
        ? "destructive"
        : "warning";
  const statusLabel =
    photo.status === "APPROVED" ? t("approved") : photo.status === "PENDING" ? t("pending") : photo.status;

  return (
    <Link to={`/photo/${photo.id}`} className="block group">
      <div
        className="rounded-2xl overflow-hidden border border-border/40 bg-card shadow-sm hover:shadow-card transition-all duration-300 group-hover:-translate-y-0.5 dark:border-border/50"
      >
        <div className="aspect-[4/3] bg-muted/80 relative overflow-hidden">
          {(photo.thumbnailPath || photo.originalPath) ? (
            <img
              src={getFileUrl(photo.thumbnailPath || photo.originalPath || "")}
              alt={photo.filename}
              className="w-full h-full object-cover group-hover:scale-[1.03] transition-transform duration-500 ease-out"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <ImageIcon className="h-12 w-12 text-muted-foreground" />
            </div>
          )}
          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/20 transition-colors flex items-end p-3">
            <Badge variant={statusVariant} className="capitalize">
              {statusLabel}
            </Badge>
          </div>
        </div>
        <div className="p-3.5">
          <p className="text-caption text-muted-foreground truncate tracking-tight">
            {photo.filename}
          </p>
        </div>
      </div>
    </Link>
  );
}

function PhotoGridSkeleton() {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
      {Array.from({ length: 10 }).map((_, i) => (
        <Skeleton key={i} className="aspect-[4/3] rounded-xl" />
      ))}
    </div>
  );
}

export function Gallery() {
  const navigate = useNavigate();
  const { t } = useTranslation();
  const [filter, setFilter] = useState<"all" | "approved" | "pending">("approved");

  const { data: photos = [], isLoading } = useQuery({
    queryKey: ["photos", filter],
    queryFn: () => api<Photo[]>(`/api/photos?status=${filter}`),
  });

  const filtered =
    filter === "all"
      ? photos
      : photos.filter((p) => p.status.toLowerCase() === filter);

  return (
    <PageContainer>
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
        <Tabs value={filter} onValueChange={(v) => setFilter(v as typeof filter)}>
          <TabsList>
            <TabsTrigger value="approved">{t("approved")}</TabsTrigger>
            <TabsTrigger value="pending">{t("pending")}</TabsTrigger>
            <TabsTrigger value="all">{t("all")}</TabsTrigger>
          </TabsList>
        </Tabs>
      </div>

      {isLoading ? (
        <PhotoGridSkeleton />
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={LayoutGrid}
          title={t("noPhotosYet")}
          description={t("noPhotosDesc")}
          action={{
            label: t("importPhotos"),
            onClick: () => navigate("/upload"),
          }}
        />
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {filtered.map((photo) => (
            <PhotoCard key={photo.id} photo={photo} t={t} />
          ))}
        </div>
      )}
    </PageContainer>
  );
}

