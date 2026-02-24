import type { FastifyInstance } from "fastify";
import path from "path";
import { prisma } from "../db.js";
import { getCurrentUserId } from "./auth.js";
import { saveOriginal } from "../storage.js";
import { processPhoto } from "../jobs.js";

export async function registerPhotoRoutes(app: FastifyInstance) {
  app.get("/api/photos", async (req, reply) => {
    const { status } = req.query as { status?: string };
    const where =
      status && status.toLowerCase() === "all"
        ? {}
        : { status: (status?.toUpperCase() ?? "APPROVED") as "PENDING" | "APPROVED" | "REJECTED" };
    const photos = await prisma.photo.findMany({
      where,
      include: { aircraft: true, tags: { include: { tag: true } } },
      take: 100,
      orderBy: { createdAt: "desc" },
    });
    return photos;
  });

  app.get<{ Params: { id: string } }>("/api/photos/:id", async (req, reply) => {
    const photo = await prisma.photo.findUnique({
      where: { id: req.params.id },
      include: {
        aircraft: true,
        car: true,
        user: true,
        tags: { include: { tag: true } },
        comments: { include: { user: true }, orderBy: { createdAt: "desc" } },
      },
    });
    if (!photo) return reply.status(404).send({ error: "Not found" });
    const likeCount = await prisma.like.count({ where: { photoId: photo.id } });
    const currentUser = getCurrentUserId();
    let liked = false;
    if (currentUser) {
      const like = await prisma.like.findUnique({
        where: { photoId_userId: { photoId: photo.id, userId: currentUser } },
      });
      liked = !!like;
    }
    return { ...photo, likeCount, liked };
  });

  app.post("/api/photos/upload", async (req, reply) => {
    const userId = getCurrentUserId();
    const parts = req.parts();
    let file: Awaited<ReturnType<typeof req.file>> | null = null;
    const fields: Record<string, string> = {};
    for await (const part of parts) {
      if (part.type === "file" && part.fieldname === "file") {
        file = part;
      } else if (part.type === "field") {
        fields[part.fieldname] = (await part.value)?.toString?.() ?? "";
      }
    }
    if (!file) return reply.status(400).send({ error: "No file" });

    const ext = path.extname(file.filename) || ".jpg";
    const buf = await file.toBuffer();

    const aircraftReg = fields.registration?.trim();
    const aircraftType = fields.aircraftType?.trim();
    const airline = fields.airline?.trim();
    const airport = fields.airport?.trim();
    const cameraMake = fields.cameraMake?.trim() || null;
    const cameraModel = fields.cameraModel?.trim() || null;
    const lensModel = fields.lensModel?.trim() || null;
    const focalLength = fields.focalLength ? parseFloat(fields.focalLength) : null;
    const shutterSpeed = fields.shutterSpeed?.trim() || null;
    const iso = fields.iso ? parseInt(fields.iso, 10) : null;
    const dateTaken = fields.dateTaken ? new Date(fields.dateTaken) : null;

    let aircraftId: string | null = null;
    if (aircraftReg) {
      const ac = await prisma.aircraft.upsert({
        where: { registration: aircraftReg },
        create: { registration: aircraftReg, type: aircraftType || null, airline: airline || null },
        update: { type: aircraftType || undefined, airline: airline || undefined },
      });
      aircraftId = ac.id;
    }

    const photo = await prisma.photo.create({
      data: {
        filename: file.filename,
        originalPath: "",
        status: "PENDING",
        aircraftId,
        airport: airport || null,
        userId: userId || null,
        cameraMake: cameraMake ?? null,
        cameraModel: cameraModel ?? null,
        lensModel: lensModel ?? null,
        focalLength: Number.isFinite(focalLength) ? focalLength : null,
        shutterSpeed: shutterSpeed ?? null,
        iso: Number.isInteger(iso) ? iso : null,
        dateTaken: dateTaken && !Number.isNaN(dateTaken.getTime()) ? dateTaken : null,
      },
    });

    const originalPath = await saveOriginal(photo.id, ext, buf);
    await prisma.photo.update({
      where: { id: photo.id },
      data: { originalPath },
    });

    processPhoto(photo.id, originalPath).catch(console.error);

    return { ...photo, originalPath };
  });

  app.patch<{
    Params: { id: string };
    Body: {
      status?: string;
      airport?: string;
      aircraftId?: string | null;
      registration?: string;
      aircraftType?: string;
      airline?: string;
      cameraMake?: string;
      cameraModel?: string;
      lensModel?: string;
      focalLength?: number;
      shutterSpeed?: string;
      iso?: number;
      dateTaken?: string;
    };
  }>("/api/photos/:id", async (req, reply) => {
    const photo = await prisma.photo.findUnique({ where: { id: req.params.id } });
    if (!photo) return reply.status(404).send({ error: "Not found" });
    const body = (await req.body) as Record<string, unknown>;
    const data: Record<string, unknown> = {};
    if (body.status != null) data.status = body.status;
    if (body.airport != null) data.airport = body.airport;
    if (body.aircraftId != null) data.aircraftId = body.aircraftId;
    if (body.cameraMake != null) data.cameraMake = body.cameraMake;
    if (body.cameraModel != null) data.cameraModel = body.cameraModel;
    if (body.lensModel != null) data.lensModel = body.lensModel;
    if (body.focalLength != null) data.focalLength = body.focalLength;
    if (body.shutterSpeed != null) data.shutterSpeed = body.shutterSpeed;
    if (body.iso != null) data.iso = body.iso;
    if (body.dateTaken != null) {
      const d = new Date(body.dateTaken as string);
      data.dateTaken = !Number.isNaN(d.getTime()) ? d : null;
    }
    const registration = typeof body.registration === "string" ? body.registration.trim() : null;
    if (registration) {
      const aircraftType = typeof body.aircraftType === "string" ? body.aircraftType.trim() || null : null;
      const airline = typeof body.airline === "string" ? body.airline.trim() || null : null;
      const ac = await prisma.aircraft.upsert({
        where: { registration },
        create: { registration, type: aircraftType, airline },
        update: { type: aircraftType ?? undefined, airline: airline ?? undefined },
      });
      data.aircraftId = ac.id;
    }
    await prisma.photo.update({
      where: { id: req.params.id },
      data,
    });
    return prisma.photo.findUnique({ where: { id: req.params.id }, include: { aircraft: true, tags: { include: { tag: true } } } });
  });

  app.get<{ Params: { id: string } }>("/api/photos/:id/moderation", async (req, reply) => {
    const photo = await prisma.photo.findUnique({ where: { id: req.params.id } });
    if (!photo) return reply.status(404).send({ error: "Not found" });
    const decisions = await prisma.moderationDecision.findMany({
      where: { photoId: req.params.id },
      orderBy: { createdAt: "desc" },
    });
    return decisions;
  });

  app.post<{ Params: { id: string } }>("/api/photos/:id/approve", async (req, reply) => {
    const modId = getCurrentUserId();
    const photo = await prisma.photo.findUnique({ where: { id: req.params.id } });
    if (!photo) return reply.status(404).send({ error: "Not found" });
    await prisma.$transaction([
      prisma.photo.update({
        where: { id: req.params.id },
        data: { status: "APPROVED" },
      }),
      prisma.moderationDecision.create({
        data: {
          photoId: req.params.id,
          decision: "APPROVED",
          moderatorId: modId || undefined,
        },
      }),
    ]);
    return { ok: true };
  });

  app.post<{ Params: { id: string }; Body: { reason?: string } }>(
    "/api/photos/:id/reject",
    async (req, reply) => {
      const modId = getCurrentUserId();
      const photo = await prisma.photo.findUnique({ where: { id: req.params.id } });
      if (!photo) return reply.status(404).send({ error: "Not found" });
      const body = (await req.body) as { reason?: string } | undefined;
      await prisma.$transaction([
        prisma.photo.update({
          where: { id: req.params.id },
          data: { status: "REJECTED" },
        }),
        prisma.moderationDecision.create({
          data: {
            photoId: req.params.id,
            decision: "REJECTED",
            reason: body?.reason || "",
            moderatorId: modId || undefined,
          },
        }),
      ]);
      return { ok: true };
    }
  );

  app.delete<{ Params: { id: string } }>("/api/photos/:id", async (req, reply) => {
    const photo = await prisma.photo.findUnique({ where: { id: req.params.id } });
    if (!photo) return reply.status(404).send({ error: "Not found" });
    await prisma.photo.delete({ where: { id: req.params.id } });
    return { ok: true };
  });

  app.get<{ Params: { id: string } }>("/api/photos/:id/comments", async (req, reply) => {
    const comments = await prisma.comment.findMany({
      where: { photoId: req.params.id },
      include: { user: true },
      orderBy: { createdAt: "desc" },
    });
    return comments;
  });

  app.post<{ Params: { id: string }; Body: { content: string } }>(
    "/api/photos/:id/comments",
    async (req, reply) => {
      const userId = getCurrentUserId();
      if (!userId) return reply.status(401).send({ error: "Login required" });
      const body = (await req.body) as { content?: string } | undefined;
      const content = body?.content?.trim();
      if (!content) return reply.status(400).send({ error: "Content required" });
      const comment = await prisma.comment.create({
        data: { photoId: req.params.id, userId, content },
        include: { user: true },
      });
      return comment;
    }
  );

  app.delete<{ Params: { commentId: string } }>(
    "/api/comments/:commentId",
    async (req, reply) => {
      const currentUserId = getCurrentUserId();
      const currentUser = currentUserId ? await prisma.user.findUnique({ where: { id: currentUserId }, select: { role: true } }) : null;
      const isAdmin = currentUser?.role === "admin";
      const comment = await prisma.comment.findUnique({
        where: { id: req.params.commentId },
      });
      if (!comment) return reply.status(404).send({ error: "Not found" });
      if (!isAdmin && comment.userId !== currentUserId) return reply.status(403).send({ error: "Admin or comment author only" });
      await prisma.comment.delete({ where: { id: req.params.commentId } });
      return { ok: true };
    }
  );

  app.post<{ Params: { id: string } }>("/api/photos/:id/like", async (req, reply) => {
    const userId = getCurrentUserId();
    if (!userId) return reply.status(401).send({ error: "Login required" });
    await prisma.like.upsert({
      where: { photoId_userId: { photoId: req.params.id, userId } },
      create: { photoId: req.params.id, userId },
      update: {},
    });
    return { ok: true };
  });

  app.delete<{ Params: { id: string } }>("/api/photos/:id/like", async (req, reply) => {
    const userId = getCurrentUserId();
    if (!userId) return reply.status(401).send({ error: "Login required" });
    await prisma.like.deleteMany({
      where: { photoId: req.params.id, userId },
    });
    return { ok: true };
  });

  app.post<{ Params: { id: string }; Body: { name: string } }>(
    "/api/photos/:id/tags",
    async (req, reply) => {
      const body = (await req.body) as { name?: string } | undefined;
      const name = body?.name?.trim();
      if (!name) return reply.status(400).send({ error: "Tag name required" });
      const tag = await prisma.tag.upsert({
        where: { name },
        create: { name },
        update: {},
      });
      await prisma.photoTag.upsert({
        where: { photoId_tagId: { photoId: req.params.id, tagId: tag.id } },
        create: { photoId: req.params.id, tagId: tag.id },
        update: {},
      });
      return tag;
    }
  );

  app.delete<{ Params: { id: string; tagId: string } }>(
    "/api/photos/:id/tags/:tagId",
    async (req, reply) => {
      await prisma.photoTag.deleteMany({
        where: { photoId: req.params.id, tagId: req.params.tagId },
      });
      return { ok: true };
    }
  );
}

