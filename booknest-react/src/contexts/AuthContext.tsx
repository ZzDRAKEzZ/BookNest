import { useEffect, useState, type ReactNode } from "react";
import { api, renew, signIn, signOut, type User } from "../api/client";
import { AuthContext } from "./useAuth";
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    let active = true;
    renew()
      .then((ok) => (ok ? api<User>("/auth/me") : null))
      .then((u) => {
        if (active) setUser(u);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);
  async function login(email: string, password: string) {
    setUser(await signIn(email, password));
  }
  async function logout() {
    await signOut();
    setUser(null);
    location.replace("/login");
  }
  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}
