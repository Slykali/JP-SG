import { createContext, useCallback, useContext, useState, useEffect } from "react";
import { Search } from "lucide-react";
import { useNavigate } from "react-router-dom";

interface CommandAction {
  id: string;
  label: string;
  shortcut?: string;
  action: () => void;
}

const CommandPaletteContext = createContext<{
  isOpen: boolean;
  open: () => void;
  close: () => void;
  toggle: () => void;
} | null>(null);

export function CommandPaletteProvider({ children }: { children: React.ReactNode }) {
  const [isOpen, setIsOpen] = useState(false);
  const open = useCallback(() => setIsOpen(true), []);
  const close = useCallback(() => setIsOpen(false), []);
  const toggle = useCallback(() => setIsOpen((s) => !s), []);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        toggle();
      }
      if (e.key === "Escape") close();
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [toggle, close]);

  return (
    <CommandPaletteContext.Provider value={{ isOpen, open, close, toggle }}>
      {children}
      {isOpen && <CommandPalette onClose={close} />}
    </CommandPaletteContext.Provider>
  );
}

export function useCommandPalette() {
  const ctx = useContext(CommandPaletteContext);
  if (!ctx) throw new Error("useCommandPalette must be used within CommandPaletteProvider");
  return ctx.open;
}

function CommandPalette({ onClose }: { onClose: () => void }) {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");

  const actions: CommandAction[] = [
    { id: "gallery", label: "Go to Gallery", shortcut: "⌘1", action: () => { navigate("/"); onClose(); } },
    { id: "upload", label: "Import photos", shortcut: "⌘2", action: () => { navigate("/upload"); onClose(); } },
    { id: "search", label: "Search", shortcut: "⌘K", action: () => { navigate("/search"); onClose(); } },
    { id: "moderation", label: "Go to Moderation", shortcut: "⌘3", action: () => { navigate("/moderation"); onClose(); } },
    { id: "admin", label: "Go to Admin", shortcut: "⌘4", action: () => { navigate("/admin"); onClose(); } },
    { id: "settings", label: "Settings", shortcut: "⌘,", action: () => { navigate("/settings"); onClose(); } },
  ];

  const filtered = query
    ? actions.filter((a) =>
        a.label.toLowerCase().includes(query.toLowerCase())
      )
    : actions;

  return (
    <div
      className="fixed inset-0 z-[200] flex items-start justify-center pt-[15vh] bg-black/50 backdrop-blur-sm animate-[fadeIn_0.15s_ease-out]"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Command palette"
    >
      <div
        className="w-full max-w-xl rounded-xl border border-border bg-card shadow-2xl overflow-hidden animate-[zoomIn_0.2s_ease-out]"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2 border-b border-border px-4">
          <Search className="h-4 w-4 text-muted-foreground shrink-0" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type a command or search..."
            className="flex-1 h-12 bg-transparent outline-none text-body placeholder:text-muted-foreground"
            autoFocus
          />
          <kbd className="rounded border border-border px-2 py-1 text-caption text-muted-foreground">ESC</kbd>
        </div>
        <div className="max-h-[60vh] overflow-auto py-2">
          {filtered.length === 0 ? (
            <p className="px-4 py-8 text-center text-caption text-muted-foreground">
              No commands found
            </p>
          ) : (
            filtered.map((action) => (
              <button
                key={action.id}
                onClick={() => action.action()}
                className="w-full flex items-center justify-between gap-4 px-4 py-2.5 text-left text-body hover:bg-accent transition-colors focus:bg-accent focus:outline-none"
              >
                <span>{action.label}</span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
