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
      select: { id: true, username: true, email: true, displayName: true, role: true, banned: true, createdAt: true, cameraModel: true, bio: true, instagramUsername: true, twitterUsername: true },
    });
    return users;
  });

  app.get<{ Params: { id: string } }>("/api/users/:id", async (req, reply) => {
    const current = await getCurrentUser();
    if (!current || current.role !== "admin") return reply.status(403).send({ error: "Admin only" });
    const user = await prisma.user.findUnique({ where: { id: req.params.id } });
    if (!user) return reply.status(404).send({ error: "Not found" });
    return sanitizeUser(user);
  });

  app.patch<{
    Params: { id: string };
    Body: { role?: string; banned?: boolean; password?: string };
  }>("/api/users/:id", async (req, reply) => {
    const current = await getCurrentUser();
    if (!current || current.role !== "admin") return reply.status(403).send({ error: "Admin only" });
    const user = await prisma.user.findUnique({ where: { id: req.params.id } });
    if (!user) return reply.status(404).send({ error: "Not found" });
    const body = (await req.body) as { role?: string; banned?: boolean; password?: string } | undefined;
    const data: { role?: string; banned?: boolean; passwordHash?: string } = {};
    if (body?.role != null && ["admin", "mod", "user"].includes(body.role)) data.role = body.role;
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
  });
}
