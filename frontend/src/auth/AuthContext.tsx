import { createContext, useContext, useEffect, useState, useCallback, type ReactNode } from "react";
import { useQueryClient } from "@tanstack/react-query";
import * as api from "@/api/auth";
import { ApiError, getErrorMessage } from "@/api/errors";
interface Auth {
  user: api.User | null;
  loading: boolean;
  error: string | null;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
}
const Context = createContext<Auth | null>(null);
export function AuthProvider({children}: {children: ReactNode}) {
  const [user, setUser] = useState<api.User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const cache = useQueryClient();
  const clear = useCallback(() => { setUser(null); cache.clear(); }, [cache]);
  useEffect(() => {
    let active = true;
    getSession();
    async function getSession() {
      try { const result = await api.getMe(); if (active) setUser(result); }
      catch (e) { if (active && !(e instanceof ApiError && e.status === 401)) setError(getErrorMessage(e)); }
      finally { if (active) setLoading(false); }
    }
    window.addEventListener("datadoc:unauthorized", clear);
    return () => { active = false; window.removeEventListener("datadoc:unauthorized", clear); };
  }, [clear]);
  async function signIn(email: string, password: string) {
    await api.login(email, password);
    const verified = await api.getMe();
    cache.clear(); setError(null); setUser(verified);
  }
  async function signOut() { await api.logout(); clear(); }
  return <Context.Provider value={{user, loading, error, signIn, signOut}}>{children}</Context.Provider>;
}
export function useAuth() {
  const auth = useContext(Context);
  if (!auth) throw new Error("AuthProvider is missing");
  return auth;
}
