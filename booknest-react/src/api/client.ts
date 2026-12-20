export type User = { id: number; email: string; role: "member" | "librarian" };
const base = import.meta.env.VITE_API_URL ?? `http://${location.hostname}:8829`;
let token = "";
let refreshing: Promise<boolean> | undefined;

async function request(path: string, init: RequestInit = {}, access = "") {
  const headers = new Headers(init.headers);
  if (access) headers.set("Authorization", "Bearer " + access);
  if (typeof init.body === "string")
    headers.set("Content-Type", "application/json");
  return fetch(base + path, { ...init, headers, credentials: "include" });
}

export function renew() {
  refreshing ??= request("/auth/refresh", { method: "POST" })
    .then(async (r) => {
      token = r.ok ? (await r.json()).access_token : "";
      return !!token;
    })
    .catch(() => false)
    .finally(() => {
      refreshing = undefined;
    });
  return refreshing;
}
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const authForm = path.startsWith("/auth/token") || path === "/auth/register";
  let res = await request(path, init, authForm ? "" : token);
  if (res.status === 401 && !authForm) {
    if (await renew()) res = await request(path, init, token);
    if (res.status === 401) {
      token = "";
      if (location.pathname !== "/login") location.replace("/login");
    }
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json();
  if (!res.ok)
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : (data.detail?.[0]?.msg ?? "Проверьте введённые данные"),
    );
  return data;
}
export async function signIn(email: string, password: string) {
  const data = await api<{ access_token: string }>("/auth/token?browser=true", {
    method: "POST",
    body: new URLSearchParams({ username: email, password }),
  });
  token = data.access_token;
  return api<User>("/auth/me");
}
export async function signOut() {
  const res = await request("/auth/logout", { method: "POST" });
  if (!res.ok) throw new Error("Не удалось завершить сеанс");
  token = "";
}
