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
