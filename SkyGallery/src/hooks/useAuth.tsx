import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, setAuthToken, clearAuthToken } from "@/lib/api";

export interface User {
  id: string;
  username: string;
  email?: string | null;
  displayName?: string | null;
  role: string;
  banned: boolean;
  cameraModel?: string | null;
  bio?: string | null;
  instagramUsername?: string | null;
  twitterUsername?: string | null;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface RegisterData {
  username: string;
  password: string;
  email?: string;
  firstName: string;
  lastName: string;
  cameraModel?: string;
  bio?: string;
  instagramUsername?: string;
  twitterUsername?: string;
}

export interface UpdateProfileData {
  displayName?: string | null;
  cameraModel?: string | null;
  bio?: string | null;
  instagramUsername?: string | null;
  twitterUsername?: string | null;
}

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
  updateProfile: (data: UpdateProfileData) => Promise<void>;
  changePassword: (currentPassword: string, newPassword: string) => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const loadUser = useCallback(async () => {
    try {
      const u = await api<User>("/api/auth/me");
      setUser(u);
    } catch {
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  const login = useCallback(async (credentials: LoginCredentials) => {
    const res = await api<User & { token?: string }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(credentials),
    });
    if (res.token) setAuthToken(res.token);
    const { token: _, ...u } = res;
    setUser(u);
  }, []);

  const register = useCallback(async (data: RegisterData) => {
    const res = await api<User & { token?: string }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({
        username: data.username,
        password: data.password,
        email: data.email?.trim() || undefined,
        firstName: data.firstName,
        lastName: data.lastName,
        cameraModel: data.cameraModel || undefined,
        bio: data.bio || undefined,
        instagramUsername: data.instagramUsername || undefined,
        twitterUsername: data.twitterUsername || undefined,
      }),
    });
    if (res.token) setAuthToken(res.token);
    const { token: _, ...u } = res;
    setUser(u);
  }, []);

  const updateProfile = useCallback(async (data: UpdateProfileData) => {
    const u = await api<User>("/api/auth/me", {
      method: "PATCH",
      body: JSON.stringify(data),
    });
    setUser(u);
  }, []);

  const logout = useCallback(async () => {
    try {
      await api("/api/auth/logout", { method: "POST" });
    } finally {
      clearAuthToken();
      setUser(null);
    }
  }, []);

  const changePassword = useCallback(async (currentPassword: string, newPassword: string) => {
    await api("/api/auth/change-password", {
      method: "PATCH",
      body: JSON.stringify({ currentPassword, newPassword }),
    });
  }, []);

  return (
    <AuthContext.Provider value={{ user, isLoading, login, register, logout, updateProfile, changePassword }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
