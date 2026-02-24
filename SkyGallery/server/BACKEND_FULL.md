# SkyGallery – Full Backend Code Reference

Run: `npm install` then `npm run dev`. Requires `DATABASE_URL` in `.env` (e.g. `file:./dev.db`).

---

## `package.json`

```json
{
  "name": "skygallery-server",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "tsx watch src/index.ts",
    "build": "tsc",
    "start": "node dist/index.js",
    "db:generate": "prisma generate",
    "db:push": "prisma db push",
    "db:migrate": "prisma migrate dev"
  },
  "dependencies": {
    "@fastify/cors": "^10.0.0",
    "@fastify/multipart": "^9.0.0",
    "@fastify/static": "^9.0.0",
    "@prisma/client": "^6.0.0",
    "bcrypt": "^6.0.0",
    "dotenv": "^16.4.5",
    "exifr": "^7.1.3",
    "fastify": "^5.1.0",
    "sharp": "^0.33.0"
  },
  "devDependencies": {
    "@types/bcrypt": "^6.0.0",
    "@types/node": "^25.3.0",
    "prisma": "^6.0.0",
    "tsx": "^4.19.0",
    "typescript": "^5.6.0"
  }
}
```

---

## `prisma/schema.prisma`

```prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "sqlite"
  url      = env("DATABASE_URL")
}

model User {
  id           String   @id @default(cuid())
  username     String   @unique
  email        String?  @unique
  passwordHash String?
  displayName  String?
  role         String   @default("user")
  banned       Boolean  @default(false)
  cameraModel  String?
  bio          String?
  instagramUsername String?
  twitterUsername   String?
  createdAt    DateTime @default(now())
  updatedAt    DateTime @updatedAt
  photos   Photo[]
  comments Comment[]
  likes    Like[]
}

model Aircraft {
  id         String  @id @default(cuid())
  registration String @unique
  type       String?
  airline    String?
  createdAt  DateTime @default(now())
  photos Photo[]
}

model Car {
  id        String  @id @default(cuid())
  make      String?
  model     String?
  year      Int?
  createdAt DateTime @default(now())
  photos Photo[]
}

model Tag {
  id   String @id @default(cuid())
  name String @unique
  photos PhotoTag[]
}

model PhotoTag {
  photoId String
  tagId   String
  photo   Photo @relation(fields: [photoId], references: [id], onDelete: Cascade)
  tag     Tag   @relation(fields: [tagId], references: [id], onDelete: Cascade)
  @@id([photoId, tagId])
}

model Photo {
  id             String   @id @default(cuid())
  filename       String
  originalPath   String
  thumbnailPath  String?
  status         String   @default("PENDING")
  cameraMake     String?
  cameraModel    String?
  lensModel      String?
  focalLength    Float?
  shutterSpeed   String?
  iso            Int?
  dateTaken      DateTime?
  aircraftId     String?
  aircraft       Aircraft? @relation(fields: [aircraftId], references: [id])
  carId          String?
  car            Car?     @relation(fields: [carId], references: [id])
  airport        String?
  userId         String?
  user           User?    @relation(fields: [userId], references: [id])
  createdAt      DateTime @default(now())
  updatedAt      DateTime @updatedAt
  tags        PhotoTag[]
  comments    Comment[]
  likes       Like[]
  moderation  ModerationDecision[]
}

model Comment {
  id        String   @id @default(cuid())
  content   String
  photoId   String
  photo     Photo    @relation(fields: [photoId], references: [id], onDelete: Cascade)
  userId    String
  user      User     @relation(fields: [userId], references: [id])
  createdAt DateTime @default(now())
}

model Like {
  id        String   @id @default(cuid())
  photoId   String
  photo     Photo    @relation(fields: [photoId], references: [id], onDelete: Cascade)
  userId    String
  user      User     @relation(fields: [userId], references: [id])
  createdAt DateTime @default(now())
  @@unique([photoId, userId])
}

model ModerationDecision {
  id          String   @id @default(cuid())
  photoId     String
  photo       Photo    @relation(fields: [photoId], references: [id], onDelete: Cascade)
  decision    String
  reason      String?
  moderatorId String?
  createdAt   DateTime @default(now())
}

model Report {
  id         String   @id @default(cuid())
  photoId    String
  reason     String
  reporterId String
  status     String   @default("OPEN")
  createdAt  DateTime @default(now())
}
```

---

## `src/db.ts`

```ts
import { PrismaClient } from "@prisma/client";
export const prisma = new PrismaClient();
```

---

## `src/storage.ts`

```ts
import fs from "fs/promises";
import path from "path";

const DATA_DIR = path.resolve(process.env.SKYGALLERY_DATA_DIR ?? "./data");
const ORIGINALS = path.join(DATA_DIR, "originals");
const THUMBNAILS = path.join(DATA_DIR, "thumbnails");

export async function ensureDirs() {
  await fs.mkdir(ORIGINALS, { recursive: true });
  await fs.mkdir(THUMBNAILS, { recursive: true });
}

export function getDataDir() {
  return DATA_DIR;
}

export function getOriginalsDir() {
  return ORIGINALS;
}

export function getThumbnailsDir() {
  return THUMBNAILS;
}

export async function saveOriginal(photoId: string, ext: string, buffer: Buffer): Promise<string> {
  await ensureDirs();
  const filename = `${photoId}${ext}`;
  const filepath = path.join(ORIGINALS, filename);
  await fs.writeFile(filepath, buffer);
  return `originals/${filename}`;
}

export async function saveThumbnail(photoId: string, buffer: Buffer): Promise<string> {
  await ensureDirs();
  const filename = `${photoId}.jpg`;
  const filepath = path.join(THUMBNAILS, filename);
  await fs.writeFile(filepath, buffer);
  return `thumbnails/${filename}`;
}
```

---

## `src/session.ts`

```ts
import crypto from "crypto";

const tokenToUserId = new Map<string, string>();

export function createToken(userId: string): string {
  const token = crypto.randomBytes(32).toString("hex");
  tokenToUserId.set(token, userId);
  return token;
}

export function getUserIdFromToken(token: string | undefined): string | null {
  if (!token?.startsWith("Bearer ")) return null;
  const t = token.slice(7).trim();
  return tokenToUserId.get(t) ?? null;
}

export function revokeToken(token: string): void {
  if (token.startsWith("Bearer ")) tokenToUserId.delete(token.slice(7).trim());
}
```

---

## `src/seed.ts`

```ts
import bcrypt from "bcrypt";
import { prisma } from "./db.js";

const SALT_ROUNDS = 10;
const ADMIN_EMAIL = "ejesulosuloeje@gmail.com";
const ADMIN_USERNAME = "admin";
const ADMIN_DEFAULT_PASSWORD = "SkyGallery_Admin2025!";

export const SCREENER_USERNAME = "screener";
export const SCREENER_PASSWORD = "SkyGallery_Screener23!";

export async function seed() {
  const adminEmailUser = await prisma.user.findUnique({ where: { email: ADMIN_EMAIL } });
  if (!adminEmailUser) {
    const hash = await bcrypt.hash(ADMIN_DEFAULT_PASSWORD, SALT_ROUNDS);
    await prisma.user.create({
      data: {
        username: ADMIN_USERNAME,
        email: ADMIN_EMAIL,
        passwordHash: hash,
        role: "admin",
        displayName: "Admin",
      },
    });
    console.log(`Created admin (email: ${ADMIN_EMAIL}, username: ${ADMIN_USERNAME}, default password: ${ADMIN_DEFAULT_PASSWORD})`);
  }

  let screener = await prisma.user.findUnique({ where: { username: SCREENER_USERNAME } });
  if (!screener) {
    const hash = await bcrypt.hash(SCREENER_PASSWORD, SALT_ROUNDS);
    await prisma.user.create({
      data: {
        username: SCREENER_USERNAME,
        role: "mod",
        displayName: "Screener",
        passwordHash: hash,
      },
    });
    console.log(`Created screener (username: ${SCREENER_USERNAME}, password: ${SCREENER_PASSWORD})`);
  } else if (!screener.passwordHash) {
    const hash = await bcrypt.hash(SCREENER_PASSWORD, SALT_ROUNDS);
    await prisma.user.update({
      where: { id: screener.id },
      data: { passwordHash: hash },
    });
    console.log(`Set screener password (username: ${SCREENER_USERNAME}, password: ${SCREENER_PASSWORD})`);
  }
}
```

---

## `src/jobs.ts`

```ts
import sharp from "sharp";
import exifr from "exifr";
import path from "path";
import { PrismaClient } from "@prisma/client";
import { saveThumbnail, getOriginalsDir } from "./storage.js";

const prisma = new PrismaClient();

export async function generateThumbnail(photoId: string, originalPath: string) {
  try {
    const absPath = path.isAbsolute(originalPath)
      ? originalPath
      : path.join(getOriginalsDir(), path.basename(originalPath));
    const buf = await sharp(absPath)
      .resize(800, 600, { fit: "inside", withoutEnlargement: true })
      .jpeg({ quality: 80 })
      .toBuffer();
    const thumbPath = await saveThumbnail(photoId, buf);
    await prisma.photo.update({
      where: { id: photoId },
      data: { thumbnailPath: thumbPath },
    });
  } catch (e) {
    console.error("Thumbnail gen error:", e);
  }
}

export async function extractExif(photoId: string, originalPath: string) {
  try {
    const current = await prisma.photo.findUnique({ where: { id: photoId } });
    if (!current) return;
    const absPath = path.isAbsolute(originalPath)
      ? originalPath
      : path.join(getOriginalsDir(), path.basename(originalPath));
    const exif = await exifr.parse(absPath, {
      pick: ["Make", "Model", "LensModel", "FocalLength", "ExposureTime", "ISO", "DateTimeOriginal"],
    });
    if (!exif) return;
    const focal = exif.FocalLength != null ? Number(exif.FocalLength) : null;
    const shutter =
      exif.ExposureTime != null
        ? exif.ExposureTime < 1
          ? `1/${Math.round(1 / exif.ExposureTime)}`
          : `${exif.ExposureTime}s`
        : null;
    const data: Record<string, unknown> = {};
    if (current.cameraMake == null && exif.Make != null) data.cameraMake = exif.Make;
    if (current.cameraModel == null && exif.Model != null) data.cameraModel = exif.Model;
    if (current.lensModel == null && exif.LensModel != null) data.lensModel = exif.LensModel;
    if (current.focalLength == null && focal != null) data.focalLength = focal;
    if (current.shutterSpeed == null && shutter != null) data.shutterSpeed = shutter;
    if (current.iso == null && exif.ISO != null) data.iso = exif.ISO;
    if (current.dateTaken == null && exif.DateTimeOriginal != null)
      data.dateTaken = new Date(exif.DateTimeOriginal);
    if (Object.keys(data).length === 0) return;
    await prisma.photo.update({
      where: { id: photoId },
      data,
    });
  } catch (e) {
    console.error("EXIF error:", e);
  }
}

export async function processPhoto(photoId: string, originalPath: string) {
  await Promise.all([
    generateThumbnail(photoId, originalPath),
    extractExif(photoId, originalPath),
  ]);
}
```

---

## `src/index.ts`

```ts
import "dotenv/config";
import path from "path";
import Fastify from "fastify";
import cors from "@fastify/cors";
import multipart from "@fastify/multipart";
import fastifyStatic from "@fastify/static";
import { fileURLToPath } from "url";
import { registerAuthRoutes } from "./routes/auth.js";
import { registerAdminRoutes } from "./routes/admin.js";
import { registerPhotoRoutes } from "./routes/photos.js";
import { registerUserRoutes } from "./routes/users.js";
import { registerSearchRoutes } from "./routes/search.js";
import { registerReportRoutes } from "./routes/reports.js";
import { registerAircraftRoutes } from "./routes/aircraft.js";
import { registerTagsRoutes } from "./routes/tags.js";
import { registerStatsRoutes } from "./routes/stats.js";
import { ensureDirs, getDataDir } from "./storage.js";
import { seed } from "./seed.js";
import { getUserIdFromToken } from "./session.js";
import { setCurrentUserId } from "./routes/auth.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const PORT = parseInt(process.env.PORT ?? "3847", 10);
const HOST = process.env.HOST ?? "127.0.0.1";

const app = Fastify({ logger: true });

async function main() {
  await ensureDirs();
  await seed();
  await app.register(cors, { origin: true });
  await app.register(multipart, { limits: { fileSize: 50 * 1024 * 1024 } });

  const dataDir = getDataDir();
  await app.register(fastifyStatic, {
    root: dataDir,
    prefix: "/files/",
  });

  app.addHook("preHandler", async (req) => {
    const userId = getUserIdFromToken(req.headers.authorization);
    setCurrentUserId(userId);
  });

  app.get("/health", async () => ({ ok: true }));

  registerAuthRoutes(app);
  registerAdminRoutes(app);
  registerPhotoRoutes(app);
  registerUserRoutes(app);
  registerSearchRoutes(app);
  registerReportRoutes(app);
  registerAircraftRoutes(app);
  registerTagsRoutes(app);
  registerStatsRoutes(app);

  await app.listen({ port: PORT, host: HOST });
  console.log(`SkyGallery API: http://${HOST}:${PORT}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
```

---

## `src/routes/auth.ts`

```ts
import type { FastifyInstance } from "fastify";
import bcrypt from "bcrypt";
import { prisma } from "../db.js";
import { createToken } from "../session.js";

const ADMIN_EMAIL = "ejesulosuloeje@gmail.com";
const SALT_ROUNDS = 10;

let currentUserId: string | null = null;

export function getCurrentUserId() {
  return currentUserId;
}

export async function getCurrentUser() {
  if (!currentUserId) return null;
  const user = await prisma.user.findUnique({ where: { id: currentUserId } });
  return user ? sanitizeUser(user) : null;
}

export function setCurrentUserId(id: string | null) {
  currentUserId = id;
}

function sanitizeUser<T extends { passwordHash?: string | null }>(u: T): Omit<T, "passwordHash"> {
  const { passwordHash: _, ...rest } = u;
  return rest as Omit<T, "passwordHash">;
}

export async function registerAuthRoutes(app: FastifyInstance) {
  app.post("/api/auth/register", async (req, reply) => {
    const body = (await req.body) as {
      username?: string;
      password?: string;
      email?: string;
      firstName?: string;
      lastName?: string;
      cameraModel?: string;
      bio?: string;
      instagramUsername?: string;
      twitterUsername?: string;
    } | undefined;
    const username = body?.username?.trim();
    const password = body?.password;
    const email = body?.email?.trim()?.toLowerCase() || null;
    if (!username) return reply.status(400).send({ error: "Username required" });
    if (!password || password.length < 6)
      return reply.status(400).send({ error: "Password required (min 6 characters)" });
    const existing = await prisma.user.findUnique({ where: { username } });
    if (existing) return reply.status(400).send({ error: "Username taken" });
    if (email) {
      const existingEmail = await prisma.user.findUnique({ where: { email } });
      if (existingEmail) return reply.status(400).send({ error: "Email already registered" });
    }
    const firstName = body?.firstName?.trim() || "";
    const lastName = body?.lastName?.trim() || "";
    const displayName = [firstName, lastName].filter(Boolean).join(" ") || null;
    const cameraModel = body?.cameraModel?.trim() || null;
    const bio = body?.bio?.trim() || null;
    const instagramUsername = body?.instagramUsername?.trim() || null;
    const twitterUsername = body?.twitterUsername?.trim() || null;
    const passwordHash = await bcrypt.hash(password, SALT_ROUNDS);
    const isAdminEmail = email === ADMIN_EMAIL;
    const role = isAdminEmail ? "admin" : "user";
    const user = await prisma.user.create({
      data: {
        username,
        email,
        passwordHash,
        displayName,
        role,
        cameraModel,
        bio,
        instagramUsername,
        twitterUsername,
      },
    });
    setCurrentUserId(user.id);
    const token = createToken(user.id);
    return { ...sanitizeUser(user), token };
  });

  app.post("/api/auth/login", async (req, reply) => {
    const body = (await req.body) as { username?: string; password?: string } | undefined;
    const username = body?.username?.trim();
    const password = body?.password;
    if (!username) return reply.status(401).send({ error: "Username required" });
    const user = await prisma.user.findUnique({ where: { username } });
    if (!user) return reply.status(401).send({ error: "User not found" });
    if (user.banned) return reply.status(403).send({ error: "User banned" });
    if (user.passwordHash) {
      if (!password) return reply.status(401).send({ error: "Password required" });
      const ok = await bcrypt.compare(password, user.passwordHash);
      if (!ok) return reply.status(401).send({ error: "Invalid password" });
    }
    setCurrentUserId(user.id);
    const token = createToken(user.id);
    return { ...sanitizeUser(user), token };
  });

  app.post("/api/auth/logout", async (req) => {
    setCurrentUserId(null);
    return { ok: true };
  });

  app.get("/api/auth/me", async (req, reply) => {
    if (!currentUserId) return reply.status(401).send({ error: "Not logged in" });
    const user = await prisma.user.findUnique({ where: { id: currentUserId } });
    if (!user) {
      setCurrentUserId(null);
      return reply.status(401).send({ error: "User not found" });
    }
    return sanitizeUser(user);
  });

  app.patch("/api/auth/me", async (req, reply) => {
    if (!currentUserId) return reply.status(401).send({ error: "Not logged in" });
    const body = (await req.body) as {
      displayName?: string;
      cameraModel?: string;
      bio?: string;
      instagramUsername?: string;
      twitterUsername?: string;
    } | undefined;
    const data: Record<string, string | null> = {};
    if (body?.displayName !== undefined) data.displayName = body.displayName?.trim() || null;
    if (body?.cameraModel !== undefined) data.cameraModel = body.cameraModel?.trim() || null;
    if (body?.bio !== undefined) data.bio = body.bio?.trim() || null;
    if (body?.instagramUsername !== undefined) data.instagramUsername = body.instagramUsername?.trim() || null;
    if (body?.twitterUsername !== undefined) data.twitterUsername = body.twitterUsername?.trim() || null;
    const user = await prisma.user.update({
      where: { id: currentUserId },
      data,
    });
    return sanitizeUser(user);
  });
}
```

---

## `src/routes/admin.ts`

```ts
import type { FastifyInstance } from "fastify";
import bcrypt from "bcrypt";
import crypto from "crypto";
import { prisma } from "../db.js";
import { getCurrentUser } from "./auth.js";
import { SCREENER_USERNAME } from "../seed.js";

const SALT_ROUNDS = 10;

function generateTemporaryPassword(length = 12): string {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789!@#$%";
  let s = "";
  const buf = crypto.randomBytes(length);
  for (let i = 0; i < length; i++) s += chars[buf[i]! % chars.length];
  return s;
}

export async function registerAdminRoutes(app: FastifyInstance) {
  app.patch("/api/admin/screener-password", async (req, reply) => {
    const user = await getCurrentUser();
    if (!user) return reply.status(401).send({ error: "Not logged in" });
    if (user.role !== "admin") return reply.status(403).send({ error: "Admin only" });

    const body = (await req.body) as { password?: string; generateTemporary?: boolean } | undefined;
    let newPassword: string;

    if (body?.generateTemporary) {
      newPassword = generateTemporaryPassword(14);
    } else if (body?.password && body.password.length >= 6) {
      newPassword = body.password;
    } else {
      return reply.status(400).send({ error: "Provide password (min 6) or generateTemporary: true" });
    }

    const screener = await prisma.user.findUnique({ where: { username: SCREENER_USERNAME } });
    if (!screener) return reply.status(404).send({ error: "Screener user not found. Run seed." });

    const passwordHash = await bcrypt.hash(newPassword, SALT_ROUNDS);
    await prisma.user.update({
      where: { id: screener.id },
      data: { passwordHash },
    });

    return { ok: true, temporaryPassword: body?.generateTemporary ? newPassword : undefined };
  });
}
```

---

## `src/routes/users.ts`

```ts
import type { FastifyInstance } from "fastify";
import { prisma } from "../db.js";
import { getCurrentUser } from "./auth.js";

function sanitizeUser<T extends { passwordHash?: string | null }>(u: T): Omit<T, "passwordHash"> {
  const { passwordHash: _, ...rest } = u;
  return rest as Omit<T, "passwordHash">;
}

export async function registerUserRoutes(app: FastifyInstance) {
  app.get("/api/users", async (req, reply) => {
    const current = await getCurrentUser();
    if (!current || current.role !== "admin") return reply.status(403).send({ error: "Admin only" });
    const users = await prisma.user.findMany({
      orderBy: { createdAt: "desc" },
      select: { id: true, username: true, email: true, displayName: true, role: true, banned: true, createdAt: true },
    });
    return users;
  });

  app.patch<{ Params: { id: string }; Body: { role?: string; banned?: boolean; password?: string } }>(
    "/api/users/:id",
    async (req, reply) => {
      const current = await getCurrentUser();
      if (!current || current.role !== "admin") return reply.status(403).send({ error: "Admin only" });
      const user = await prisma.user.findUnique({ where: { id: req.params.id } });
      if (!user) return reply.status(404).send({ error: "Not found" });
      const body = (await req.body) as { role?: string; banned?: boolean; password?: string } | undefined;
      const data: { role?: string; banned?: boolean; passwordHash?: string } = {};
      if (body?.role != null) data.role = body.role;
      if (body?.banned != null) data.banned = body.banned;
      if (body?.password != null && body.password.length >= 6) {
        const bcrypt = await import("bcrypt");
        data.passwordHash = await bcrypt.hash(body.password, 10);
      }
      const updated = await prisma.user.update({
        where: { id: req.params.id },
        data,
      });
      return sanitizeUser(updated);
    }
  );
}
```

---

## `src/routes/photos.ts`

(Full file: list endpoints only here; full code is in repo.)

- `GET /api/photos` – list photos (query `status`: PENDING | APPROVED | REJECTED | all)
- `GET /api/photos/:id` – photo detail + likeCount, liked
- `POST /api/photos/upload` – multipart: file + fields (registration, aircraftType, airline, airport, cameraMake, cameraModel, lensModel, focalLength, shutterSpeed, iso, dateTaken)
- `PATCH /api/photos/:id` – update status, airport, aircraftId
- `GET /api/photos/:id/moderation` – moderation history
- `POST /api/photos/:id/approve` – approve
- `POST /api/photos/:id/reject` – reject (body: reason)
- `DELETE /api/photos/:id` – delete photo
- `GET /api/photos/:id/comments` – list comments
- `POST /api/photos/:id/comments` – add comment (body: content)
- `DELETE /api/comments/:commentId` – delete comment
- `POST /api/photos/:id/like` – like
- `DELETE /api/photos/:id/like` – unlike
- `POST /api/photos/:id/tags` – add tag (body: name)
- `DELETE /api/photos/:id/tags/:tagId` – remove tag

See `server/src/routes/photos.ts` in repo for full implementation.

---

## `src/routes/search.ts`

```ts
import type { FastifyInstance } from "fastify";
import { prisma } from "../db.js";

export async function registerSearchRoutes(app: FastifyInstance) {
  app.get("/api/search", async (req, reply) => {
    const { q } = req.query as { q?: string };
    if (!q || q.length < 2) return [];
    const photos = await prisma.photo.findMany({
      where: {
        OR: [
          { filename: { contains: q } },
          { airport: { contains: q } },
          { cameraMake: { contains: q } },
          { cameraModel: { contains: q } },
          { lensModel: { contains: q } },
          {
            aircraft: {
              OR: [
                { registration: { contains: q } },
                { type: { contains: q } },
                { airline: { contains: q } },
              ],
            },
          },
          { tags: { some: { tag: { name: { contains: q } } } } },
        ],
      },
      include: { aircraft: true, tags: { include: { tag: true } } },
      take: 50,
      orderBy: { createdAt: "desc" },
    });
    return photos;
  });
}
```

---

## `src/routes/reports.ts`

```ts
import type { FastifyInstance } from "fastify";
import { prisma } from "../db.js";
import { getCurrentUserId } from "./auth.js";

export async function registerReportRoutes(app: FastifyInstance) {
  app.get("/api/reports", async () => {
    const reports = await prisma.report.findMany({
      orderBy: { createdAt: "desc" },
    });
    return reports;
  });

  app.post("/api/reports", async (req, reply) => {
    const userId = getCurrentUserId();
    if (!userId) return reply.status(401).send({ error: "Login required" });
    const body = (await req.body) as { photoId?: string; reason?: string } | undefined;
    const { photoId, reason } = body ?? {};
    if (!photoId || !reason?.trim())
      return reply.status(400).send({ error: "photoId and reason required" });
    const report = await prisma.report.create({
      data: { photoId, reason: reason.trim(), reporterId: userId },
    });
    return report;
  });

  app.patch("/api/reports/:id", async (req, reply) => {
    const body = (await req.body) as { status?: string } | undefined;
    const status = body?.status;
    if (!status || !["OPEN", "RESOLVED"].includes(status))
      return reply.status(400).send({ error: "Invalid status" });
    const report = await prisma.report.findUnique({ where: { id: req.params.id } });
    if (!report) return reply.status(404).send({ error: "Not found" });
    return prisma.report.update({
      where: { id: req.params.id },
      data: { status },
    });
  });
}
```

---

## `src/routes/aircraft.ts`

```ts
import type { FastifyInstance } from "fastify";
import { prisma } from "../db.js";

export async function registerAircraftRoutes(app: FastifyInstance) {
  app.get("/api/aircraft", async (req, reply) => {
    const { q } = (req.query as { q?: string }) ?? {};
    const where = q?.trim()
      ? {
          OR: [
            { registration: { contains: q } },
            { type: { contains: q } },
            { airline: { contains: q } },
          ],
        }
      : {};
    const aircraft = await prisma.aircraft.findMany({
      where,
      orderBy: { registration: "asc" },
      take: 50,
    });
    return aircraft;
  });

  app.post("/api/aircraft", async (req, reply) => {
    const body = (await req.body) as { registration?: string; type?: string; airline?: string };
    const reg = body.registration?.trim();
    if (!reg) return reply.status(400).send({ error: "Registration required" });
    const aircraft = await prisma.aircraft.upsert({
      where: { registration: reg },
      create: {
        registration: reg,
        type: body.type?.trim() || null,
        airline: body.airline?.trim() || null,
      },
      update: {
        type: body.type?.trim() ?? undefined,
        airline: body.airline?.trim() ?? undefined,
      },
    });
    return aircraft;
  });
}
```

---

## `src/routes/tags.ts`

```ts
import type { FastifyInstance } from "fastify";
import { prisma } from "../db.js";

export async function registerTagsRoutes(app: FastifyInstance) {
  app.get("/api/tags", async (req, reply) => {
    const { q } = (req.query as { q?: string }) ?? {};
    const where = q?.trim() ? { name: { contains: q } } : {};
    const tags = await prisma.tag.findMany({
      where,
      orderBy: { name: "asc" },
      take: 100,
    });
    return tags;
  });
}
```

---

## `src/routes/stats.ts`

```ts
import type { FastifyInstance } from "fastify";
import { prisma } from "../db.js";

export async function registerStatsRoutes(app: FastifyInstance) {
  app.get("/api/stats", async () => {
    const [total, pending, approved, rejected, users] = await Promise.all([
      prisma.photo.count(),
      prisma.photo.count({ where: { status: "PENDING" } }),
      prisma.photo.count({ where: { status: "APPROVED" } }),
      prisma.photo.count({ where: { status: "REJECTED" } }),
      prisma.user.count(),
    ]);
    return { total, pending, approved, rejected, users };
  });
}
```

---

## `tsconfig.json`

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "outDir": "dist",
    "rootDir": "src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true
  },
  "include": ["src/**/*"]
}
```

---

All backend source lives under `SkyGallery/server/src/`. Use this file as a reference; run and edit the actual `.ts` files in the repo.
