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
