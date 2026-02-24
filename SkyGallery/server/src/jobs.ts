import sharp from "sharp";
import exifr from "exifr";
import path from "path";
import { PrismaClient } from "@prisma/client";
import { saveThumbnail, getOriginalsDir } from "./storage.js";

const prisma = new PrismaClient();

export async function generateThumbnail(photoId: string, originalPath: string) {
  try {
    const absPath = path.isAbsolute(originalPath)
      ? originalPath
      : path.join(getOriginalsDir(), path.basename(originalPath));
    const buf = await sharp(absPath)
      .resize(800, 600, { fit: "inside", withoutEnlargement: true })
      .jpeg({ quality: 80 })
      .toBuffer();
    const thumbPath = await saveThumbnail(photoId, buf);
    await prisma.photo.update({
      where: { id: photoId },
      data: { thumbnailPath: thumbPath },
    });
  } catch (e) {
    console.error("Thumbnail gen error:", e);
  }
}

export async function extractExif(photoId: string, originalPath: string) {
  try {
    const current = await prisma.photo.findUnique({ where: { id: photoId } });
    if (!current) return;
    const absPath = path.isAbsolute(originalPath)
      ? originalPath
      : path.join(getOriginalsDir(), path.basename(originalPath));
    const exif = await exifr.parse(absPath, {
      pick: ["Make", "Model", "LensModel", "FocalLength", "ExposureTime", "ISO", "DateTimeOriginal"],
    });
    if (!exif) return;
    const focal = exif.FocalLength != null ? Number(exif.FocalLength) : null;
    const shutter =
      exif.ExposureTime != null
        ? exif.ExposureTime < 1
          ? `1/${Math.round(1 / exif.ExposureTime)}`
          : `${exif.ExposureTime}s`
        : null;
    const data: {
      cameraMake?: string | null;
      cameraModel?: string | null;
      lensModel?: string | null;
      focalLength?: number | null;
      shutterSpeed?: string | null;
      iso?: number | null;
      dateTaken?: Date | null;
    } = {};
    if (current.cameraMake == null && exif.Make != null) data.cameraMake = exif.Make;
    if (current.cameraModel == null && exif.Model != null) data.cameraModel = exif.Model;
    if (current.lensModel == null && exif.LensModel != null) data.lensModel = exif.LensModel;
    if (current.focalLength == null && focal != null) data.focalLength = focal;
    if (current.shutterSpeed == null && shutter != null) data.shutterSpeed = shutter;
    if (current.iso == null && exif.ISO != null) data.iso = exif.ISO;
    if (current.dateTaken == null && exif.DateTimeOriginal != null)
      data.dateTaken = new Date(exif.DateTimeOriginal);
    if (Object.keys(data).length === 0) return;
    await prisma.photo.update({
      where: { id: photoId },
      data,
    });
  } catch (e) {
    console.error("EXIF error:", e);
  }
}

export async function processPhoto(photoId: string, originalPath: string) {
  await Promise.all([
    generateThumbnail(photoId, originalPath),
    extractExif(photoId, originalPath),
  ]);
}
