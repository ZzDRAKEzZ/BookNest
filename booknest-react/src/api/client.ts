export type User = { id: number; email: string; role: "member" | "librarian" };
type Problem = {
  code: string;
  message: string;
  details: { field: string; message: string }[];
  request_id: string;
};
let token = "";
let refreshing: Promise<boolean> | undefined;
export const offline =
  "Сервер сейчас недоступен. Проверьте подключение и повторите запрос.";
export function destination(search: string) {
  const next = new URLSearchParams(search).get("next");
  return next &&
    /^\/(?:books|library|wishlist)(?:[/?#]|$)/.test(next) &&
    !next.includes("\\")
    ? next
    : "/library";
}
export function loginURL() {
  return (
    "/login?next=" +
    encodeURIComponent(location.pathname + location.search + location.hash)
  );
}
async function request(path: string, init: RequestInit = {}, access = "") {
  const headers = new Headers(init.headers);
  if (access) headers.set("Authorization", "Bearer " + access);
  if (typeof init.body === "string")
    headers.set("Content-Type", "application/json");
  try {
    return await fetch(path, { ...init, headers, credentials: "same-origin" });
  } catch (e) {
    if (init.signal?.aborted) throw e;
    throw new Error(offline);
  }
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
async function fail(res: Response): Promise<never> {
  const problem: Problem | null = await res.json().catch(() => null);
  if (!problem?.request_id) throw new Error(offline);
  const detail = problem.details
    .map((d) => [d.field, d.message].filter(Boolean).join(": "))
    .join("; ");
  throw new Error(
    [problem.message, detail, problem.code + " · ID " + problem.request_id]
      .filter(Boolean)
      .join(" — "),
  );
}
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const authForm = path.startsWith("/auth/token") || path === "/auth/register";
  const used = authForm ? "" : token;
  let res = await request(path, init, used);
  if (res.status === 401 && !authForm) {
    if ((token && token !== used) || (await renew()))
      res = await request(path, init, token);
    if (res.status === 401) {
      token = "";
      if (location.pathname !== "/login") location.replace(loginURL());
    }
  }
  if (!res.ok) return fail(res);
  if (res.status === 204) return undefined as T;
  return res.json();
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
  if (!res.ok) return fail(res);
  token = "";
}
