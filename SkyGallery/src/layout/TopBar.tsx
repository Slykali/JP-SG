import { useLocation, useNavigate } from "react-router-dom";
import { Search, Upload, Settings, Moon, Sun, LogOut, LogIn } from "lucide-react";
import { useState } from "react";
import { Input } from "@/ui/Input";
import { Button } from "@/ui/Button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/ui/DropdownMenu";
import { useTheme } from "@/hooks/useTheme";
import { useCommandPalette } from "@/hooks/useCommandPalette";
import { useTranslation } from "@/hooks/useTranslation";
import { useAuth } from "@/hooks/useAuth";
import { cn } from "@/lib/utils";
import { NAV_LABEL_KEYS, type TranslationKey } from "@/lib/i18n";
import { APP } from "@/lib/constants";

function getPageTitleKey(pathname: string): TranslationKey | null {
  if (pathname === "/") return "navGallery";
  for (const path of ["/upload", "/search", "/moderation", "/admin", "/settings"]) {
    if (pathname.startsWith(path)) return NAV_LABEL_KEYS[path] ?? "navSettings";
  }
  return null;
}

export function TopBar() {
  const location = useLocation();
  const navigate = useNavigate();
  const { t } = useTranslation();
  const { user, logout } = useAuth();
  const { setTheme, resolved } = useTheme();
  const openCommandPalette = useCommandPalette();
  const [searchQuery, setSearchQuery] = useState("");
  const pageTitleKey = getPageTitleKey(location.pathname);
  const pageTitle = pageTitleKey ? t(pageTitleKey) : APP.name;

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
    } else {
      openCommandPalette();
    }
  };

  return (
    <header
      className={cn(
        "sticky top-0 z-40 flex h-topbar shrink-0 items-center gap-5",
        "bg-background/70 dark:bg-background/50 backdrop-blur-2xl border-b border-border/40",
        "px-6"
      )}
    >
      <h1 className="text-title font-semibold text-foreground min-w-0 truncate tracking-tight">
        {pageTitle}
      </h1>

      <form
        onSubmit={handleSearchSubmit}
        className="flex-1 max-w-md flex items-center"
      >
        <div className="relative w-full group">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground pointer-events-none" />
          <Input
            type="search"
            placeholder="Search..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onFocus={(e) => {
              const target = e.target as HTMLInputElement;
              target.addEventListener("keydown", ((ev: KeyboardEvent) => {
                if (ev.key === "k" && (ev.metaKey || ev.ctrlKey)) {
                  ev.preventDefault();
                  openCommandPalette();
                }
              }) as EventListener, { once: true });
            }}
            className="pl-9 h-9 bg-muted/50 border-0 focus-visible:ring-2"
            aria-label="Search"
          />
        </div>
      </form>

      <div className="flex items-center gap-1">
        {user ? (
          <Button
            variant="ghost"
            size="icon"
            onClick={() => logout()}
            className="rounded-full h-8 w-8"
            aria-label="Sign out"
          >
            <LogOut className="h-4 w-4" />
          </Button>
        ) : (
          <Button
            variant="ghost"
            size="icon"
            onClick={() => navigate("/login")}
            className="rounded-full h-8 w-8"
            aria-label="Sign in"
          >
            <LogIn className="h-4 w-4" />
          </Button>
        )}
        <Button
          variant="ghost"
          size="icon"
          onClick={() => navigate("/upload")}
          aria-label="Import photos"
        >
          <Upload className="h-5 w-5" />
        </Button>
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setTheme(resolved === "dark" ? "light" : "dark")}
          aria-label={`Switch to ${resolved === "dark" ? "light" : "dark"} mode`}
        >
          {resolved === "dark" ? (
            <Sun className="h-5 w-5" />
          ) : (
            <Moon className="h-5 w-5" />
          )}
        </Button>
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" aria-label="Settings and profile">
              <Settings className="h-5 w-5" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-48">
            <DropdownMenuItem onClick={() => navigate("/settings")}>
              {t("navSettings")}
            </DropdownMenuItem>
            <DropdownMenuItem>
              {t("profile")}
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
