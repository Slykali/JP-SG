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

  app.post<{ Body: { registration: string; type?: string; airline?: string } }>(
    "/api/aircraft",
    async (req, reply) => {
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
    }
  );
}
