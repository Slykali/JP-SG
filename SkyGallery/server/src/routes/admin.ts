import type { FastifyInstance } from "fastify";
import bcrypt from "bcrypt";
import crypto from "crypto";
import { prisma } from "../db.js";
import { getCurrentUser, getCurrentUserId } from "./auth.js";
import { SCREENER_USERNAME } from "../seed.js";

const SALT_ROUNDS = 10;

function generateTemporaryPassword(length = 14): string {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789!@#$%";
  let s = "";
  const buf = crypto.randomBytes(length);
  for (let i = 0; i < length; i++) s += chars[buf[i]! % chars.length];
  return s;
}

export async function registerAdminRoutes(app: FastifyInstance) {
  // Main screener account password (optional; screener can also use one-time/7-day/unlimited passes)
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

  // Create a screener pass (one-time, 7-day, or unlimited)
  app.post("/api/admin/screener-passes", async (req, reply) => {
    const currentUser = await getCurrentUser();
    if (!currentUser) return reply.status(401).send({ error: "Not logged in" });
    if (currentUser.role !== "admin") return reply.status(403).send({ error: "Admin only" });

    const body = (await req.body) as { type?: string } | undefined;
    const type = body?.type === "one_time" || body?.type === "7_day" || body?.type === "unlimited"
      ? body.type
      : "unlimited";

    const plainPassword = generateTemporaryPassword(14);
    const passwordHash = await bcrypt.hash(plainPassword, SALT_ROUNDS);

    const now = new Date();
    const expiresAt = type === "7_day"
      ? new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000)
      : null;

    const row = await prisma.screenerPassword.create({
      data: {
        passwordHash,
        type,
        expiresAt,
        createdById: getCurrentUserId() ?? undefined,
      },
    });

    return {
      id: row.id,
      type,
      password: plainPassword,
      expiresAt: expiresAt?.toISOString() ?? null,
      createdAt: row.createdAt.toISOString(),
    };
  });

  // List screener passes (admin only)
  app.get("/api/admin/screener-passes", async (req, reply) => {
    const user = await getCurrentUser();
    if (!user) return reply.status(401).send({ error: "Not logged in" });
    if (user.role !== "admin") return reply.status(403).send({ error: "Admin only" });

    const list = await prisma.screenerPassword.findMany({
      orderBy: { createdAt: "desc" },
      select: {
        id: true,
        type: true,
        expiresAt: true,
        usedAt: true,
        createdAt: true,
      },
    });
    return list.map((r) => ({
      id: r.id,
      type: r.type,
      expiresAt: r.expiresAt?.toISOString() ?? null,
      usedAt: r.usedAt?.toISOString() ?? null,
      createdAt: r.createdAt.toISOString(),
      valid: !r.usedAt && (r.type === "unlimited" || (r.type === "7_day" && r.expiresAt && r.expiresAt > new Date())),
    }));
  });

  app.get("/api/admin/export-emails", async (req, reply) => {
    const user = await getCurrentUser();
    if (!user) return reply.status(401).send({ error: "Not logged in" });
    if (user.role !== "admin") return reply.status(403).send({ error: "Admin only" });
    const users = await prisma.user.findMany({
      where: { email: { not: null } },
      select: { email: true, username: true, displayName: true },
      orderBy: { createdAt: "asc" },
    });
    const list = users.map((u) => ({ email: u.email!, username: u.username, displayName: u.displayName }));
    return { emails: list };
  });
}
