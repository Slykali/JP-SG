# SkyGallery

**Desktop-only** JetPhotos-like app for aircraft & automotive photography.  
macOS, Windows, Linux. No web, no mobile.

## Product Overview

- **Import/upload** photos from local files → stored in app-managed folder, thumbnails generated
- **EXIF extraction**: camera, lens, focal length, shutter, ISO, date taken
- **Entities**: Photo, User (local profiles), Aircraft, Car, Tag, Comment, Like, ModerationDecision
- **Moderation**: PENDING → APPROVED/REJECTED with reason; audit log
- **Search**: registration/tail, aircraft type, airline, airport, car make/model, tags, camera/lens (SQLite FTS5)
- **Admin panel**: moderation queue, user roles (admin/mod/user), ban user, delete photo, view reports
- **Offline-first**: everything works locally (sync planned for later)

## Architecture

- **Single repo** (no monorepo)
- **Tauri v2** frontend (React + TypeScript) for UI
- **Node.js + Fastify** sidecar API on `http://127.0.0.1:<port>`
- **SQLite** via Prisma
- **Background jobs** in sidecar: thumbnail generation, EXIF extraction

## Repo Structure

```
skygallery/
├── src/                    # React frontend
│   ├── components/         # EmptyState, etc.
│   ├── layout/             # AppShell, SidebarNav, TopBar, PageContainer
│   ├── pages/              # Gallery, Upload, Search, Moderation, Admin, Settings
│   ├── ui/                 # Button, Input, Dialog, Card, Badge, Tabs, etc.
│   ├── hooks/              # useTheme, useCommandPalette
│   ├── lib/                # utils, api
│   ├── App.tsx
│   └── main.tsx
├── src-tauri/              # Tauri Rust backend
│   ├── src/main.rs
│   └── tauri.conf.json
├── server/                 # Node.js Fastify API (sidecar)
│   ├── src/index.ts
│   └── prisma/
│       └── schema.prisma
├── package.json            # Root: dev, build scripts
├── .env.example
└── README.md
```

## Setup (Docker-free, local)

### Prerequisites

- Node.js 18+
- Rust (for Tauri)
- pnpm / npm / yarn

### 1. Install dependencies

```bash
cd skygallery
npm install
cd server && npm install && cd ..
```

### 2. Configure environment

```bash
cp .env.example .env
cp server/.env.example server/.env
# Edit server/.env if needed (PORT, DATABASE_URL, etc.)
```

### 3. Initialize database

```bash
cd server
npx prisma generate
npx prisma db push
cd ..
```

### 4. Run development

```bash
npm run dev
```

- Starts the Node.js API and Tauri app
- First Tauri build may take a few minutes (Rust compilation)
- API: `http://127.0.0.1:3847`
- Frontend: Vite dev server on port 1420

### Alternative: run separately

```bash
# Terminal 1: API
npm run server:dev

# Terminal 2: Tauri + frontend
npm run tauri:dev
```

## Scripts

| Script | Description |
|--------|-------------|
| `npm run dev` | Run API + Tauri app (concurrent) |
| `npm run dev:frontend` | Vite only |
| `npm run dev:server` | Node API only |
| `npm run tauri:dev` | Tauri dev (starts Vite) |
| `npm run build` | Build frontend (Vite) |
| `npm run tauri:build` | Build Tauri app |
| `npm run build:full` | Server + frontend + Tauri |
| `npm run server:dev` | Run API in watch mode |
| `npm run db:generate` | Prisma generate |
| `npm run db:push` | Prisma db push |

## UI Guidelines

- **Spacing**: Use Tailwind spacing scale (4, 6, 8, 12, 16, 24). Page padding: `p-6` or `px-6 py-6`. Card padding: `p-4`–`p-5`. Gaps: `gap-2`, `gap-4`, `gap-6`.
- **Typography**: `text-display` for hero, `text-title-lg` for page titles, `text-title` for section titles, `text-body` for body, `text-caption` for secondary. Use `font-medium` / `font-semibold` sparingly.
- **Hover rules**: Buttons: `hover:bg-*`, `active:scale-[0.98]`. Cards: `hover:shadow-card-hover`. Nav: `hover:bg-accent`. Transitions: `transition-colors` or `transition-all duration-150`.
- **Focus**: `focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2`. Avoid harsh outlines.
- **Borders**: Prefer `border-border` (subtle). Use `border-b` for separators instead of full borders where possible.

## Next Steps

- Photo upload + storage in app-managed folder
- Thumbnail generation (sharp) + EXIF (exifr)
- FTS5 search index
- Moderation queue UI
- Admin panel + user roles
