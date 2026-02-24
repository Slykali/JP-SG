import { useSearchParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { Search as SearchIcon, Filter, ImageIcon } from "lucide-react";
import { PageContainer } from "@/layout/PageContainer";
import { Input } from "@/ui/Input";
import { Skeleton } from "@/ui/Skeleton";
import { Card } from "@/ui/Card";
import { Badge } from "@/ui/Badge";
import { EmptyState } from "@/components/EmptyState";
import { api, getFileUrl } from "@/lib/api";
import { cn } from "@/lib/utils";

interface Photo {
  id: string;
  filename: string;
  status: string;
  thumbnailPath?: string | null;
  originalPath?: string | null;
}

function useDebounce<T>(value: T, delay: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(t);
  }, [value, delay]);
  return debounced;
}

export function Search() {
  const [searchParams, setSearchParams] = useSearchParams();
  const q = searchParams.get("q") ?? "";
  const [input, setInput] = useState(q);
  const debouncedQ = useDebounce(input, 300);

  const { data: photos = [], isLoading } = useQuery({
    queryKey: ["search", debouncedQ],
    queryFn: () =>
      api<Photo[]>(`/api/search?q=${encodeURIComponent(debouncedQ)}`),
    enabled: debouncedQ.length >= 2,
    retry: false,
  });

  const handleChange = (v: string) => {
    setInput(v);
    if (v) setSearchParams({ q: v });
    else setSearchParams({});
  };

  return (
    <PageContainer>
      <div className="flex gap-4 mb-8">
        <div className="relative flex-1 max-w-md">
          <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search by registration, aircraft, airline, airport, tags..."
            value={input}
            onChange={(e) => handleChange(e.target.value)}
            className="pl-10"
            aria-label="Search"
          />
        </div>
        <div className="flex items-center gap-2 text-caption text-muted-foreground">
          <Filter className="h-4 w-4" />
          Filters
        </div>
      </div>

      <div className="flex gap-6">
        <aside
          className={cn(
            "w-56 shrink-0 hidden lg:block",
            "rounded-2xl border border-border/50 bg-card/50 p-4"
          )}
        >
          <p className="text-caption font-medium text-muted-foreground mb-3">
            Filters
          </p>
          <p className="text-caption text-muted-foreground">
            Aircraft type, airport, camera…
          </p>
        </aside>

        <div className="flex-1 min-w-0">
          {debouncedQ.length < 2 ? (
            <EmptyState
              icon={SearchIcon}
              title="Start typing to search"
              description="Search by registration, aircraft type, airline, airport, tags, camera, or lens."
            />
          ) : isLoading ? (
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
              {Array.from({ length: 8 }).map((_, i) => (
                <Skeleton key={i} className="aspect-[4/3] rounded-xl" />
              ))}
            </div>
          ) : photos.length === 0 ? (
            <EmptyState
              icon={SearchIcon}
              title="No results"
              description={`No photos match "${debouncedQ}"`}
            />
          ) : (
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
              {photos.map((photo) => (
                <Link key={photo.id} to={`/photo/${photo.id}`}>
                  <Card className="overflow-hidden cursor-pointer transition-all duration-200 hover:-translate-y-0.5">
                    <div className="aspect-[4/3] bg-muted flex items-center justify-center overflow-hidden group">
                      {(photo.thumbnailPath || photo.originalPath) ? (
                        <img
                          src={getFileUrl(photo.thumbnailPath || photo.originalPath || "")}
                          alt={photo.filename}
                          className="w-full h-full object-cover group-hover:scale-[1.02] transition-transform duration-200"
                        />
                      ) : (
                        <ImageIcon className="h-12 w-12 text-muted-foreground" />
                      )}
                    </div>
                    <div className="p-3">
                      <p className="text-caption truncate">{photo.filename}</p>
                      <Badge variant="secondary" className="mt-2 capitalize">
                        {photo.status}
                      </Badge>
                    </div>
                  </Card>
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </PageContainer>
  );
}
