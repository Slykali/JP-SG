import crypto from "crypto";

const tokenToUserId = new Map<string, string>();

export function createToken(userId: string): string {
  const token = crypto.randomBytes(32).toString("hex");
  tokenToUserId.set(token, userId);
  return token;
}

export function getUserIdFromToken(token: string | undefined): string | null {
  if (!token?.startsWith("Bearer ")) return null;
  const t = token.slice(7).trim();
  return tokenToUserId.get(t) ?? null;
}

export function revokeToken(token: string): void {
  if (token.startsWith("Bearer ")) tokenToUserId.delete(token.slice(7).trim());
}
