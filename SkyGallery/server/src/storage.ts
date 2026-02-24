import fs from "fs/promises";
import path from "path";

const DATA_DIR = path.resolve(process.env.SKYGALLERY_DATA_DIR ?? "./data");
const ORIGINALS = path.join(DATA_DIR, "originals");
const THUMBNAILS = path.join(DATA_DIR, "thumbnails");

export async function ensureDirs() {
  await fs.mkdir(ORIGINALS, { recursive: true });
  await fs.mkdir(THUMBNAILS, { recursive: true });
}

export function getDataDir() {
  return DATA_DIR;
}

export function getOriginalsDir() {
  return ORIGINALS;
}

export function getThumbnailsDir() {
  return THUMBNAILS;
}

export async function saveOriginal(photoId: string, ext: string, buffer: Buffer): Promise<string> {
  await ensureDirs();
  const filename = `${photoId}${ext}`;
  const filepath = path.join(ORIGINALS, filename);
  await fs.writeFile(filepath, buffer);
  return `originals/${filename}`;
}

export async function saveThumbnail(photoId: string, buffer: Buffer): Promise<string> {
  await ensureDirs();
  const filename = `${photoId}.jpg`;
  const filepath = path.join(THUMBNAILS, filename);
  await fs.writeFile(filepath, buffer);
  return `thumbnails/${filename}`;
}
