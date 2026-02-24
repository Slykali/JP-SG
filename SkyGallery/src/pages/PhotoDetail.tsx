import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

import {
  ArrowLeft,
  Camera,
  ImageIcon,
  Loader2,
  Tag,
  MessageCircle,
  Heart,
} from "lucide-react";
import { PageContainer } from "@/layout/PageContainer";
import { Button } from "@/ui/Button";
import { getFileUrl } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/ui/Card";
import { Badge } from "@/ui/Badge";
import { Input } from "@/ui/Input";
import { Skeleton } from "@/ui/Skeleton";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";

interface Comment {
  id: string;
  content: string;
  photoId: string;
  userId: string;
  user: { id: string; username: string; displayName?: string | null };
  createdAt: string;
}

interface PhotoTag {
  id: string;
  name: string;
}

interface PhotoDetailData {
  id: string;
  filename: string;
  status: string;
  thumbnailPath?: string | null;
  originalPath?: string | null;
  likeCount?: number;
  liked?: boolean;
  tags?: PhotoTag[];
  cameraMake?: string | null;
  cameraModel?: string | null;
  lensModel?: string | null;
  focalLength?: number | null;
  shutterSpeed?: string | null;
  iso?: number | null;
  dateTaken?: string | null;
}

export function PhotoDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [commentInput, setCommentInput] = useState("");
  const [tagInput, setTagInput] = useState("");

  const { data: photo, isLoading, isError } = useQuery({
    queryKey: ["photo", id],
    queryFn: () => api<PhotoDetailData>(`/api/photos/${id}`),
    enabled: !!id,
    retry: false,
  });

  const { data: comments = [], isLoading: commentsLoading } = useQuery({
    queryKey: ["comments", id],
    queryFn: () => api<Comment[]>(`/api/photos/${id}/comments`),
    enabled: !!id,
  });

  const postComment = useMutation({
    mutationFn: (content: string) =>
      api<Comment>(`/api/photos/${id}/comments`, {
        method: "POST",
        body: JSON.stringify({ content }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["comments", id] });
      setCommentInput("");
    },
  });

  const likeMutation = useMutation({
    mutationFn: () =>
      photo?.liked
        ? api(`/api/photos/${id}/like`, { method: "DELETE" })
        : api(`/api/photos/${id}/like`, { method: "POST" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["photo", id] });
    },
  });

  const addTagMutation = useMutation({
    mutationFn: (name: string) =>
      api(`/api/photos/${id}/tags`, {
        method: "POST",
        body: JSON.stringify({ name }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["photo", id] });
    },
  });

  const handlePostComment = () => {
    const content = commentInput.trim();
    if (!content || postComment.isPending) return;
    postComment.mutate(content);
  };

  if (!id) return null;
  if (isLoading)
    return (
      <PageContainer>
        <Skeleton className="h-96 rounded-xl mb-6" />
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Skeleton className="h-48" />
          <Skeleton className="h-48" />
        </div>
      </PageContainer>
    );

  if (isError || !photo)
    return (
      <PageContainer>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => navigate(-1)}
          className="mb-4 -ml-2"
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back
        </Button>
        <p className="text-muted-foreground">Photo not found</p>
      </PageContainer>
    );

  const statusVariant =
    photo.status === "APPROVED"
      ? "success"
      : photo.status === "REJECTED"
        ? "destructive"
        : "warning";
  const isProcessing = false;
  const tags = photo.tags ?? [];
  const liked = photo.liked ?? false;
  const likeCount = photo.likeCount ?? 0;

  return (
    <PageContainer maxWidth="full">
      <Button
        variant="ghost"
        size="sm"
        onClick={() => navigate(-1)}
        className="mb-4 -ml-2"
        aria-label="Go back"
      >
        <ArrowLeft className="h-4 w-4 mr-2" />
        Back
      </Button>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-4">
          <div className="rounded-2xl overflow-hidden border border-border/50 bg-muted dark:bg-zinc-700 aspect-video flex items-center justify-center relative">
            {(photo.thumbnailPath || photo.originalPath) ? (
              <img
                src={getFileUrl(photo.thumbnailPath || photo.originalPath || "")}
                alt={photo.filename}
                className="w-full h-full object-contain"
              />
            ) : (
              <ImageIcon className="h-24 w-24 text-muted-foreground" />
            )}
            {isProcessing && (
              <div className="absolute inset-0 bg-background/80 flex items-center justify-center gap-2">
                <Loader2 className="h-6 w-6 animate-spin" />
                <span className="text-body">Processing…</span>
              </div>
            )}
          </div>
        </div>

        <div className="space-y-4">
          <Card>
            <CardHeader className="pb-2">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <div className="flex items-center gap-3">
                  <CardTitle className="text-subtitle">Status</CardTitle>
                  <Badge variant={statusVariant}>{photo.status}</Badge>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => likeMutation.mutate()}
                  disabled={!user || likeMutation.isPending}
                  className="gap-1.5"
                >
                  <Heart
                    className={`h-4 w-4 ${liked ? "fill-red-500 text-red-500" : ""}`}
                  />
                  <span>{likeCount}</span>
                </Button>
              </div>
            </CardHeader>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-subtitle flex items-center gap-2">
                <Camera className="h-4 w-4" />
                EXIF
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-caption">
              {photo.cameraMake && (
                <p>
                  <span className="text-muted-foreground">Camera:</span>{" "}
                  {photo.cameraMake} {photo.cameraModel}
                </p>
              )}
              {photo.lensModel && (
                <p>
                  <span className="text-muted-foreground">Lens:</span>{" "}
                  {photo.lensModel}
                </p>
              )}
              {photo.focalLength && (
                <p>
                  <span className="text-muted-foreground">Focal length:</span>{" "}
                  {photo.focalLength}mm
                </p>
              )}
              {photo.shutterSpeed && (
                <p>
                  <span className="text-muted-foreground">Shutter:</span>{" "}
                  {photo.shutterSpeed}
                </p>
              )}
              {photo.iso && (
                <p>
                  <span className="text-muted-foreground">ISO:</span>{" "}
                  {photo.iso}
                </p>
              )}
              {photo.dateTaken && (
                <p>
                  <span className="text-muted-foreground">Date:</span>{" "}
                  {new Date(photo.dateTaken).toLocaleDateString()}
                </p>
              )}
              {!photo.cameraMake && !photo.lensModel && (
                <p className="text-muted-foreground">No EXIF data</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-subtitle flex items-center gap-2">
                <Tag className="h-4 w-4" />
                Tags
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {tags.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {tags.map((t) => (
                    <Badge key={t.id} variant="secondary">
                      {t.name}
                    </Badge>
                  ))}
                </div>
              ) : (
                <p className="text-caption text-muted-foreground">No tags yet</p>
              )}
              <div className="flex gap-2 pt-2">
                <Input
                  placeholder={user ? "Add tag..." : "Log in to add tags"}
                  value={tagInput}
                  onChange={(e) => setTagInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && tagInput.trim()) {
                      addTagMutation.mutate(tagInput.trim());
                      setTagInput("");
                    }
                  }}
                  disabled={!user}
                  className="flex-1"
                />
                <Button
                  size="sm"
                  onClick={() => {
                    if (tagInput.trim()) {
                      addTagMutation.mutate(tagInput.trim());
                      setTagInput("");
                    }
                  }}
                  disabled={!user || !tagInput.trim() || addTagMutation.isPending}
                >
                  Add
                </Button>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-subtitle flex items-center gap-2">
                <MessageCircle className="h-4 w-4" />
                Comments
                {comments.length > 0 && (
                  <Badge variant="secondary" className="ml-1">
                    {comments.length}
                  </Badge>
                )}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {commentsLoading ? (
                <p className="text-caption text-muted-foreground">Loading…</p>
              ) : comments.length === 0 ? (
                <p className="text-caption text-muted-foreground">
                  No comments yet. Be the first to comment!
                </p>
              ) : (
                <div className="space-y-3">
                  {comments.map((c) => (
                    <div
                      key={c.id}
                      className="rounded-xl border border-border/50 bg-muted/30 px-3 py-2"
                    >
                      <div className="flex items-center gap-2 mb-1">
                        <span className="text-caption font-medium">
                          {c.user?.username ?? "Unknown"}
                        </span>
                        <span className="text-caption text-muted-foreground">
                          {new Date(c.createdAt).toLocaleDateString()}
                        </span>
                      </div>
                      <p className="text-body">{c.content}</p>
                    </div>
                  ))}
                </div>
              )}
              <div className="flex gap-2 pt-2">
                <Input
                  placeholder={
                    user ? "Add a comment..." : "Log in to comment"
                  }
                  value={commentInput}
                  onChange={(e) => setCommentInput(e.target.value)}
                  onKeyDown={(e) =>
                    e.key === "Enter" && !e.shiftKey && handlePostComment()
                  }
                  disabled={!user}
                  className="flex-1"
                />
                <Button
                  size="sm"
                  onClick={handlePostComment}
                  disabled={!user || !commentInput.trim() || postComment.isPending}
                >
                  {postComment.isPending ? "Posting…" : "Post"}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </PageContainer>
  );
}
