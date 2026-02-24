import { NavLink, useLocation } from "react-router-dom";
import { motion } from "framer-motion";
import {
  LayoutGrid,
  Upload,
  Search,
  CheckSquare,
  Settings,
  Shield,
  LogIn,
  UserPlus,
} from "lucide-react";
import { APP } from "@/lib/constants";
import { SocialFooter } from "@/components/SocialFooter";
import { cn } from "@/lib/utils";
import { useSettings } from "@/hooks/useSettings";
import { useAuth } from "@/hooks/useAuth";
import { useTranslation } from "@/hooks/useTranslation";
import { Tooltip, TooltipContent, TooltipTrigger, TooltipProvider } from "@/ui/Tooltip";
import type { TranslationKey } from "@/lib/i18n";
import logoSrc from "@/assets/logo.png";

const NAV_ITEMS: { path: string; icon: React.ComponentType<{ className?: string }>; labelKey: TranslationKey; shortcut: string }[] = [
  { path: "/", icon: LayoutGrid, labelKey: "navGallery", shortcut: "⌘1" },
  { path: "/upload", icon: Upload, labelKey: "navUpload", shortcut: "⌘2" },
  { path: "/search", icon: Search, labelKey: "navSearch", shortcut: "⌘K" },
  { path: "/moderation", icon: CheckSquare, labelKey: "navModeration", shortcut: "⌘3" },
  { path: "/admin", icon: Shield, labelKey: "navAdmin", shortcut: "⌘4" },
  { path: "/settings", icon: Settings, labelKey: "navSettings", shortcut: "⌘," },
];

const ITEM_MAP = Object.fromEntries(NAV_ITEMS.map((item) => [item.path, item]));

export function SidebarNav() {
  const location = useLocation();
  const { t } = useTranslation();
  const { user } = useAuth();
  const { sidebarCollapsed, dockOrder, dockHidden } = useSettings();

  const guestPaths = ["/", "/search"];
  const visibleOrder = user
    ? dockOrder.filter((path) =>
        path === "/admin" ? user.role === "admin" : !dockHidden.includes(path)
      )
    : dockOrder.filter((path) => guestPaths.includes(path));
  const items = visibleOrder
    .map((path) => ITEM_MAP[path])
    .filter(Boolean) as typeof NAV_ITEMS;

  return (
    <TooltipProvider delayDuration={0}>
      <aside
        className={cn(
          "flex flex-col py-3 pl-3 pr-0 shrink-0 transition-[width] duration-200",
          sidebarCollapsed ? "w-[4.5rem] min-w-[4.5rem]" : "w-[4.5rem] min-w-[4.5rem] sm:w-[13rem] sm:min-w-[13rem]"
        )}
        aria-label="Main navigation"
      >
        {/* Dock strip — Apple-style: rounded right, glass, floating */}
        <div
          className={cn(
            "flex flex-1 flex-col rounded-r-2xl rounded-l-xl overflow-hidden w-full",
            "bg-white/70 dark:bg-sidebar/95 backdrop-blur-2xl",
            "border border-l-0 border-border/30 dark:border-border/40",
            "shadow-[0_4px_24px_-4px_rgba(0,0,0,0.08)] dark:shadow-[0_4px_24px_-4px_rgba(0,0,0,0.3)]"
          )}
        >
          <div className="flex h-14 shrink-0 items-center justify-center gap-2 border-b border-border/30 dark:border-border/40 px-2">
            {/* #region agent log */}
            <img
              src={logoSrc}
              alt="Sky Gallery"
              className="h-8 w-8 object-contain shrink-0"
              onLoad={() => { fetch('http://127.0.0.1:7275/ingest/79ac455b-20d2-4a5a-bb6a-86719c2405ee',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'81ba77'},body:JSON.stringify({sessionId:'81ba77',location:'SidebarNav.tsx:logo',message:'Sidebar logo loaded',data:{src:logoSrc,ok:true},timestamp:Date.now(),hypothesisId:'H1',runId:'post-fix'})}).catch(()=>{}); }}
              onError={() => { fetch('http://127.0.0.1:7275/ingest/79ac455b-20d2-4a5a-bb6a-86719c2405ee',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'81ba77'},body:JSON.stringify({sessionId:'81ba77',location:'SidebarNav.tsx:logo',message:'Sidebar logo failed',data:{src:logoSrc,ok:false},timestamp:Date.now(),hypothesisId:'H1',runId:'post-fix'})}).catch(()=>{}); }}
            />
            {/* #endregion */}
            <span
              data-sidebar-label
              className="text-title font-semibold text-sidebar-foreground truncate tracking-tight hidden sm:block"
            >
              Sky Gallery
            </span>
            <span className="text-lg font-semibold text-sidebar-foreground sm:hidden">S</span>
          </div>

          <nav className="flex flex-1 flex-col gap-0.5 p-2 pt-4" aria-label="Sidebar">
            {items.map((item) => {
              const isActive =
                item.path === "/"
                  ? location.pathname === "/"
                  : location.pathname.startsWith(item.path);
              return (
                <Tooltip key={item.path}>
                  <TooltipTrigger asChild>
                    <NavLink
                      to={item.path}
                      className={cn(
                        "relative flex items-center justify-center sm:justify-start gap-3 rounded-xl px-2 sm:px-3 py-2.5 text-subtitle text-muted-foreground transition-all duration-200",
                        "hover:text-accent-foreground hover:bg-white/50 dark:hover:bg-accent",
                        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-transparent",
                        "group/dock"
                      )}
                    >
                      {isActive && (
                        <motion.div
                          layoutId="sidebar-pill"
                          className="absolute inset-0 rounded-xl bg-accent"
                          initial={false}
                          transition={{ type: "spring", stiffness: 400, damping: 30 }}
                          style={{ zIndex: 0 }}
                          aria-hidden
                        />
                      )}
                      <span
                        className={cn(
                          "relative z-10 flex items-center justify-center shrink-0 transition-transform duration-200 group-hover/dock:scale-110",
                          isActive && "text-accent-foreground"
                        )}
                      >
                        <item.icon
                          className={cn("h-6 w-6 sm:h-5 sm:w-5", isActive && "text-accent-foreground")}
                          aria-hidden
                        />
                      </span>
                      <span
                        data-sidebar-label
                        className={cn(
                          "relative z-10 truncate hidden sm:block",
                          isActive && "font-medium text-accent-foreground"
                        )}
                      >
                        {t(item.labelKey)}
                      </span>
                    </NavLink>
                  </TooltipTrigger>
                  <TooltipContent side="right">
                    {t(item.labelKey)}
                  </TooltipContent>
                </Tooltip>
              );
            })}
            {!user && (
              <>
                <Tooltip>
                  <TooltipTrigger asChild>
                    <NavLink
                      to="/login"
                      className={cn(
                        "relative flex items-center justify-center sm:justify-start gap-3 rounded-xl px-2 sm:px-3 py-2.5 text-subtitle text-muted-foreground transition-all duration-200",
                        "hover:text-accent-foreground hover:bg-white/50 dark:hover:bg-accent",
                        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-transparent",
                        "group/dock",
                        location.pathname === "/login" && "text-accent-foreground"
                      )}
                    >
                      {location.pathname === "/login" && (
                        <motion.div
                          layoutId="sidebar-pill-guest"
                          className="absolute inset-0 rounded-xl bg-accent"
                          initial={false}
                          transition={{ type: "spring", stiffness: 400, damping: 30 }}
                          style={{ zIndex: 0 }}
                          aria-hidden
                        />
                      )}
                      <span className="relative z-10 flex items-center justify-center shrink-0">
                        <LogIn className="h-6 w-6 sm:h-5 sm:w-5" aria-hidden />
                      </span>
                      <span data-sidebar-label className="relative z-10 truncate hidden sm:block">
                        {t("login")}
                      </span>
                    </NavLink>
                  </TooltipTrigger>
                  <TooltipContent side="right">{t("login")}</TooltipContent>
                </Tooltip>
                <Tooltip>
                  <TooltipTrigger asChild>
                    <NavLink
                      to="/login?mode=register"
                      className={cn(
                        "relative flex items-center justify-center sm:justify-start gap-3 rounded-xl px-2 sm:px-3 py-2.5 text-subtitle text-muted-foreground transition-all duration-200",
                        "hover:text-accent-foreground hover:bg-white/50 dark:hover:bg-accent",
                        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-transparent",
                        "group/dock"
                      )}
                    >
                      <span className="relative z-10 flex items-center justify-center shrink-0">
                        <UserPlus className="h-6 w-6 sm:h-5 sm:w-5" aria-hidden />
                      </span>
                      <span data-sidebar-label className="relative z-10 truncate hidden sm:block">
                        {t("register")}
                      </span>
                    </NavLink>
                  </TooltipTrigger>
                  <TooltipContent side="right">{t("register")}</TooltipContent>
                </Tooltip>
              </>
            )}
          </nav>

          <div className="border-t border-border/30 dark:border-border/40 p-2 space-y-1">
            <p
              data-sidebar-label
              className="text-caption text-muted-foreground px-2 hidden sm:block tracking-tight"
            >
              {APP.slogan}
            </p>
            <SocialFooter compact />
          </div>
        </div>
      </aside>
    </TooltipProvider>
  );
}
