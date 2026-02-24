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
