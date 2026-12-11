import { createApiError } from "@/api/errors";
export interface User {
  id: number;
  email: string;
  role: "user" | "admin";
  is_active: boolean;
  created_at: string;
  last_login_at: string | null;
}
const base = (import.meta.env.VITE_API_BASE_URL?.trim() || "http://127.0.0.1:8000").replace(/\/+$/, "");
async function request<T>(path: string, method = "GET", body?: object): Promise<T> {
  const response = await fetch(`${base}/api/v1/auth/${path}`, {
    method, credentials: "include", cache: "no-store",
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json().catch(() => undefined);
  if (!response.ok) throw createApiError(response, data);
  return data as T;
}
export const getMe = () => request<User>("me");
export const login = (email: string, password: string) => request<{user: User; expires_at: string}>("login", "POST", {email, password});
export const logout = () => request<{message: string}>("logout", "POST");
