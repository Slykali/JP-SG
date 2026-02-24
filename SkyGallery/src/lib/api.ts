const API_BASE = "http://127.0.0.1:3847";
const AUTH_TOKEN_KEY = "skygallery_token";

export function getAuthToken(): string | null {
  try {
    return localStorage.getItem(AUTH_TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setAuthToken(token: string): void {
  try {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
  } catch {}
}

export function clearAuthToken(): void {
  try {
    localStorage.removeItem(AUTH_TOKEN_KEY);
  } catch {}
}

export function getFileUrl(path: string): string {
  if (!path) return "";
  const p = path.startsWith("originals/") || path.startsWith("thumbnails/") ? path : `originals/${path}`;
  return `${API_BASE}/files/${p}`;
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getAuthToken();
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(token && { Authorization: `Bearer ${token}` }),
    ...init?.headers,
  };
  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error((err as { error?: string }).error || `API error: ${res.status}`);
  }
  return res.json();
}

export interface UploadMetadata {
  registration?: string;
  aircraftType?: string;
  airline?: string;
  airport?: string;
  cameraMake?: string;
  cameraModel?: string;
  lensModel?: string;
  focalLength?: string;
  shutterSpeed?: string;
  iso?: string;
  dateTaken?: string;
}

export interface PhotoRecord {
  id: string;
  filename: string;
  originalPath?: string;
  thumbnailPath?: string | null;
  status?: string;
  [key: string]: unknown;
}

export async function apiPatchPhoto(photoId: string, metadata: UploadMetadata) {
  const body: Record<string, string | number | null> = {};
  if (metadata.registration != null) body.registration = metadata.registration;
  if (metadata.aircraftType != null) body.aircraftType = metadata.aircraftType;
  if (metadata.airline != null) body.airline = metadata.airline;
  if (metadata.airport != null) body.airport = metadata.airport;
  if (metadata.cameraMake != null) body.cameraMake = metadata.cameraMake;
  if (metadata.cameraModel != null) body.cameraModel = metadata.cameraModel;
  if (metadata.lensModel != null) body.lensModel = metadata.lensModel;
  if (metadata.focalLength != null) body.focalLength = metadata.focalLength;
  if (metadata.shutterSpeed != null) body.shutterSpeed = metadata.shutterSpeed;
  if (metadata.iso != null) body.iso = metadata.iso;
  if (metadata.dateTaken != null) body.dateTaken = metadata.dateTaken;
  return api<PhotoRecord>(`/api/photos/${photoId}`, {
    method: "PATCH",
    body: JSON.stringify(body),
  });
}

export async function apiUpload(file: File, metadata?: UploadMetadata) {
  const fd = new FormData();
  fd.append("file", file);
  if (metadata?.registration) fd.append("registration", metadata.registration);
  if (metadata?.aircraftType) fd.append("aircraftType", metadata.aircraftType);
  if (metadata?.airline) fd.append("airline", metadata.airline);
  if (metadata?.airport) fd.append("airport", metadata.airport);
  if (metadata?.cameraMake) fd.append("cameraMake", metadata.cameraMake);
  if (metadata?.cameraModel) fd.append("cameraModel", metadata.cameraModel);
  if (metadata?.lensModel) fd.append("lensModel", metadata.lensModel);
  if (metadata?.focalLength) fd.append("focalLength", metadata.focalLength);
  if (metadata?.shutterSpeed) fd.append("shutterSpeed", metadata.shutterSpeed);
  if (metadata?.iso) fd.append("iso", metadata.iso);
  if (metadata?.dateTaken) fd.append("dateTaken", metadata.dateTaken);

  const token = getAuthToken();
  const res = await fetch(`${API_BASE}/api/photos/upload`, {
    method: "POST",
    headers: token ? { Authorization: `Bearer ${token}` } : undefined,
    body: fd,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error((err as { error?: string }).error || `Upload failed: ${res.status}`);
  }
  return res.json();
}
