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

  app.post<{ Body: { photoId: string; reason: string } }>(
    "/api/reports",
    async (req, reply) => {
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
    }
  );

  app.patch<{ Params: { id: string }; Body: { status?: string } }>(
    "/api/reports/:id",
    async (req, reply) => {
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
    }
  );
}
