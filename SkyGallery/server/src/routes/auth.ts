import type { FastifyInstance } from "fastify";
import bcrypt from "bcrypt";
import crypto from "crypto";
import { prisma } from "../db.js";
import { createToken } from "../session.js";
import { SCREENER_USERNAME } from "../seed.js";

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

    let passwordOk = false;
    if (user.passwordHash && password) {
      passwordOk = await bcrypt.compare(password, user.passwordHash);
    }
    // Screener: also allow login via ScreenerPassword table (one-time, 7-day, unlimited)
    if (!passwordOk && username === SCREENER_USERNAME && password) {
      const now = new Date();
      const tokens = await prisma.screenerPassword.findMany({
        where: {
          usedAt: null,
          OR: [
            { type: "unlimited" },
            { type: "7_day", expiresAt: { gt: now } },
            { type: "one_time" },
          ],
        },
      });
      for (const row of tokens) {
        if (await bcrypt.compare(password, row.passwordHash)) {
          passwordOk = true;
          if (row.type === "one_time") {
            await prisma.screenerPassword.update({
              where: { id: row.id },
              data: { usedAt: now },
            });
          }
          break;
        }
      }
    }

    if (!passwordOk) return reply.status(401).send({ error: "Invalid password" });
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
    const data: {
      displayName?: string | null;
      cameraModel?: string | null;
      bio?: string | null;
      instagramUsername?: string | null;
      twitterUsername?: string | null;
    } = {};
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

  // Giriş yapmış kullanıcı: mevcut şifre + yeni şifre ile değiştir
  app.patch("/api/auth/change-password", async (req, reply) => {
    if (!currentUserId) return reply.status(401).send({ error: "Not logged in" });
    const body = (await req.body) as { currentPassword?: string; newPassword?: string } | undefined;
    const currentPassword = body?.currentPassword;
    const newPassword = body?.newPassword;
    if (!currentPassword || !newPassword || newPassword.length < 6)
      return reply.status(400).send({ error: "Current password and new password (min 6) required" });
    const user = await prisma.user.findUnique({ where: { id: currentUserId } });
    if (!user?.passwordHash) return reply.status(400).send({ error: "No password set" });
    const ok = await bcrypt.compare(currentPassword, user.passwordHash);
    if (!ok) return reply.status(401).send({ error: "Current password is wrong" });
    const passwordHash = await bcrypt.hash(newPassword, SALT_ROUNDS);
    await prisma.user.update({ where: { id: currentUserId }, data: { passwordHash } });
    return { ok: true };
  });

  // Şifremi unuttum: email veya username ile token oluştur, link döndür (email gönderilmiyor)
  app.post("/api/auth/forgot-password", async (req, reply) => {
    const body = (await req.body) as { email?: string; username?: string } | undefined;
    const email = body?.email?.trim()?.toLowerCase();
    const username = body?.username?.trim();
    if (!email && !username)
      return reply.status(400).send({ error: "Email or username required" });
    const user = email
      ? await prisma.user.findUnique({ where: { email } })
      : await prisma.user.findUnique({ where: { username: username! } });
    if (!user) return reply.status(404).send({ error: "User not found" });
    const token = crypto.randomBytes(32).toString("hex");
    const expiresAt = new Date(Date.now() + 60 * 60 * 1000); // 1 saat
    await prisma.passwordResetToken.create({
      data: { userId: user.id, token, expiresAt },
    });
    const baseUrl = (req.headers.origin || `http://127.0.0.1:1420`).replace(/\/$/, "");
    const resetLink = `${baseUrl}/reset-password?token=${token}`;
    return { resetLink, expiresAt };
  });

  // Token + yeni şifre ile sıfırla (giriş gerekmez)
  app.post("/api/auth/reset-password", async (req, reply) => {
    const body = (await req.body) as { token?: string; newPassword?: string } | undefined;
    const token = body?.token?.trim();
    const newPassword = body?.newPassword;
    if (!token || !newPassword || newPassword.length < 6)
      return reply.status(400).send({ error: "Token and new password (min 6) required" });
    const row = await prisma.passwordResetToken.findUnique({
      where: { token },
      include: { user: true },
    });
    if (!row || row.expiresAt < new Date())
      return reply.status(400).send({ error: "Invalid or expired token" });
    const passwordHash = await bcrypt.hash(newPassword, SALT_ROUNDS);
    await prisma.user.update({ where: { id: row.userId }, data: { passwordHash } });
    await prisma.passwordResetToken.deleteMany({ where: { token } });
    return { ok: true };
  });
}
