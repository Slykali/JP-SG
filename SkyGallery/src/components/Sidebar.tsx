type PageId = "gallery" | "upload" | "search" | "moderation" | "admin" | "settings";
import "./Sidebar.css";

const NAV_ITEMS: { id: PageId; label: string; icon: string }[] = [
  { id: "gallery", label: "Gallery", icon: "🖼️" },
  { id: "upload", label: "Upload", icon: "📷" },
  { id: "search", label: "Search", icon: "🔍" },
  { id: "moderation", label: "Moderation", icon: "✅" },
  { id: "admin", label: "Admin", icon: "⚙️" },
  { id: "settings", label: "Settings", icon: "🔧" },
];

interface SidebarProps {
  currentPage: PageId;
  onNavigate: (page: PageId) => void;
}

export function Sidebar({ currentPage, onNavigate }: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h1 className="logo">✈️ Sky Gallery</h1>
        <p className="tagline">Light up the sky</p>
      </div>

      <nav className="nav-menu">
        {NAV_ITEMS.map((item) => (
          <button
            key={item.id}
            className={`nav-btn ${currentPage === item.id ? "active" : ""}`}
            onClick={() => onNavigate(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span className="status-badge offline">● Offline-first</span>
      </div>
    </aside>
  );
}
