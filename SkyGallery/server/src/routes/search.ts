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
          {
            tags: {
              some: { tag: { name: { contains: q } } },
            },
          },
        ],
      },
      include: { aircraft: true, tags: { include: { tag: true } } },
      take: 50,
      orderBy: { createdAt: "desc" },
    });
    return photos;
  });
}
