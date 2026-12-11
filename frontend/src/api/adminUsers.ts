import type { User } from "@/api/auth";
import { createApiError } from "@/api/errors";
const base = (import.meta.env.VITE_API_BASE_URL?.trim() || "http://127.0.0.1:8000").replace(/\/+$/, "");
async function request<T>(path = "", method = "GET", body?: object): Promise<T> {
  const response = await fetch(`${base}/api/v1/admin/users${path}`, { method, credentials: "include", cache: "no-store", headers: body ? {"Content-Type": "application/json"} : undefined, body: body ? JSON.stringify(body) : undefined });
  const data = await response.json().catch(() => undefined);
  if (response.status === 401) window.dispatchEvent(new Event("datadoc:unauthorized"));
  if (!response.ok) throw createApiError(response, data);
  return data as T;
}
export const listUsers = (offset: number) => request<User[]>(`?offset=${offset}&limit=50`);
export const createUser = (email: string, password: string, role: User["role"]) => request<User>("", "POST", {email, password, role});
export const setUserActive = (id: number, is_active: boolean) => request<User>(`/${id}`, "PATCH", {is_active});
