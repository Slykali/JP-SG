import bcrypt from "bcrypt";
import { prisma } from "./db.js";

const SALT_ROUNDS = 10;
const ADMIN_EMAIL = "ejesulosuloeje@gmail.com";
const ADMIN_USERNAME = "admin";
const ADMIN_DEFAULT_PASSWORD = "SkyGallery_Admin2025!";

export const SCREENER_USERNAME = "screener";
export const SCREENER_PASSWORD = "SkyGallery_Screener23!";

// Seed artık kullanıcı oluşturmuyor; hiç user olmasın. İlk kullanıcı kayıt ile oluşturulur.
export async function seed() {
  // Boş seed; admin/screener eklenmiyor.
}
