// @vitest-environment jsdom
import { afterEach, expect, it, vi } from "vitest";
import { render, screen, cleanup } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import LoginPage from "./pages/LoginPage";
import BooksPage from "./pages/BooksPage";
import { api, destination } from "./api/client";

const login = vi.fn();
vi.mock("./contexts/useAuth", () => ({
  useAuth: () => ({ user: null, loading: false, login }),
}));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});
it("sends the labelled login form and shows the server message", async () => {
  const user = userEvent.setup();
  login.mockRejectedValueOnce(new Error("Неверные данные для входа"));
  render(
    <MemoryRouter>
      <LoginPage />
    </MemoryRouter>,
  );
  await user.type(
    screen.getByRole("textbox", { name: "Электронная почта" }),
    "reader@example.org",
  );
  await user.type(screen.getByLabelText("Пароль"), "example" + Date.now());
  await user.click(screen.getByRole("button", { name: "Войти" }));
  expect((await screen.findByRole("alert")).textContent).toContain(
    "Неверные данные",
  );
  expect(login).toHaveBeenCalledOnce();
});
it("searches the API by title and opens the book link", async () => {
  const user = userEvent.setup();
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string) =>
      Response.json(
        path.includes("/genres")
          ? ["Sci-Fi"]
          : path.includes("/authors")
            ? { items: [{ id: 2, name: "Lem" }], total: 1 }
            : path.includes("q=Solaris")
              ? {
                  items: [
                    {
                      id: 3,
                      title: "Solaris",
                      genre: "Sci-Fi",
                      year: 1961,
                      author_id: 2,
                      available: true,
                    },
                  ],
                  total: 1,
                }
              : { items: [], total: 0 },
      ),
    ),
  );
  render(
    <MemoryRouter>
      <BooksPage />
    </MemoryRouter>,
  );
  await user.type(
    screen.getByRole("searchbox", { name: "Поиск по названию" }),
    "Solaris",
  );
  const link = await screen.findByRole(
    "link",
    { name: "Solaris" },
    { timeout: 4000 },
  );
  expect(link.getAttribute("href")).toBe("/books/3");
  expect(screen.getByText("Lem")).toBeTruthy();
});
it("renews access once and replays a protected request", async () => {
  const send = vi
    .fn()
    .mockResolvedValueOnce(new Response(null, { status: 401 }))
    .mockResolvedValueOnce(Response.json({ access_token: crypto.randomUUID() }))
    .mockResolvedValueOnce(Response.json({ id: 7 }));
  vi.stubGlobal("fetch", send);
  expect(await api("/auth/me")).toEqual({ id: 7 });
  expect(send.mock.calls.map((c) => c[0])).toEqual([
    "/auth/me",
    "/auth/refresh",
    "/auth/me",
  ]);
});
it("keeps a local destination but refuses offsite redirects", () => {
  expect(destination("?next=%2Fbooks%3Fpage%3D2")).toBe("/books?page=2");
  expect(destination("?next=//outside")).toBe("/library");
});
it("explains a proxy outage to the reader", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => new Response("", { status: 502 })),
  );
  render(
    <MemoryRouter>
      <BooksPage />
    </MemoryRouter>,
  );
  expect(await screen.findByText(/Сервер сейчас недоступен/)).toBeTruthy();
  expect(screen.getByRole("button", { name: /Повторить/ })).toBeTruthy();
});
