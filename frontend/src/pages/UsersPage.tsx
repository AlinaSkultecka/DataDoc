import { Eye, EyeOff } from "lucide-react";
import { useState, type FormEvent } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { createUser, listUsers, setUserActive } from "@/api/adminUsers";
import { getErrorMessage } from "@/api/errors";
import type { User } from "@/api/auth";
export function UsersPage() {
  const cache = useQueryClient();
  const [offset, setOffset] = useState(0);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [role, setRole] = useState<User["role"]>("user");
  const [search, setSearch] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const users = useQuery({queryKey: ["admin-users", offset], queryFn: () => listUsers(offset), retry: false});
  const field = "w-full rounded-md border border-border bg-background p-2";
  const button = "rounded-md bg-primary px-4 py-2 text-primary-foreground disabled:opacity-50";
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError(""); setMessage("");
    try { await createUser(email, password, role); setEmail(""); setPassword(""); setRole("user"); setMessage("Account created."); await cache.invalidateQueries({queryKey: ["admin-users"]}); }
    catch (e) { setError(getErrorMessage(e)); }
    finally { setPassword(""); setShowPassword(false); setBusy(false); }
  }
  async function toggle(user: User) {
    setBusy(true); setError(""); setMessage("");
    try { await setUserActive(user.id, !user.is_active); setMessage("Account updated."); await cache.invalidateQueries({queryKey: ["admin-users"]}); }
    catch (e) { setError(getErrorMessage(e)); }
    finally { setBusy(false); }
  }
  return <section className="space-y-6 p-4">
    <h1 className="text-2xl font-semibold">User management</h1>
    <form onSubmit={submit} className="space-y-3 rounded-xl border border-border p-4">
      <h2 className="text-lg font-semibold">Create account</h2>
      <label className="block">Email<input className={field} type="email" required maxLength={320} value={email} onChange={e => setEmail(e.target.value)} /></label>
      <div>
        <label htmlFor="new-user-password" className="block">Initial password (15–128 characters)</label>
        <div className="relative mt-2">
          <input
            id="new-user-password"
            className={`${field} pr-12`}
            type={showPassword ? "text" : "password"}
            autoComplete="new-password"
            required minLength={15} maxLength={128}
            value={password}
            onChange={e => setPassword(e.target.value)}
          />
          <button
            type="button"
            className="absolute inset-y-0 right-0 flex items-center px-3 text-muted-foreground hover:text-foreground focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary rounded-md"
            aria-label={showPassword ? "Hide password" : "Show password"}
            title={showPassword ? "Hide password" : "Show password"}
            onClick={() => setShowPassword(value => !value)}
          >
            {showPassword ? <EyeOff className="size-5" aria-hidden="true" /> : <Eye className="size-5" aria-hidden="true" />}
          </button>
        </div>
      </div>
      <label className="block">Role<select className={field} value={role} onChange={e => setRole(e.target.value as User["role"])}><option value="user">Researcher</option><option value="admin">Administrator</option></select></label>
      <button className={button} disabled={busy}>Create user</button>
    </form>
    {error && <p role="alert" className="text-red-400">{error}</p>}{message && <p role="status">{message}</p>}
    <h2 className="text-lg font-semibold">Registered users</h2>
    <input className={field} aria-label="Filter current page by email" placeholder="Filter current page by email" value={search} onChange={e => setSearch(e.target.value)} />
    {users.isPending && <p>Loading users…</p>}{users.isError && <p role="alert">{getErrorMessage(users.error)}</p>}
    <div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead><tr>{["Email", "Role", "Status", "Created (UTC)", "Last login (UTC)", "Action"].map(h => <th className="p-2" key={h}>{h}</th>)}</tr></thead><tbody>
      {users.data?.filter(u => u.email.toLowerCase().includes(search.toLowerCase())).map(u => <tr key={u.id} className="border-t border-border"><td className="p-2">{u.email}</td><td>{u.role}</td><td>{u.is_active ? "Active" : "Inactive"}</td><td>{u.created_at.slice(0,10)}</td><td>{u.last_login_at?.slice(0,10) ?? "Never"}</td><td><button type="button" className={button} disabled={busy || (u.role === "admin" && u.is_active)} onClick={() => void toggle(u)}>{u.is_active ? "Deactivate" : "Activate"}</button></td></tr>)}
    </tbody></table></div>
    <div className="flex gap-3"><button className={button} disabled={offset === 0 || users.isPending} onClick={() => setOffset(n => n-50)}>Previous</button><button className={button} disabled={users.data?.length !== 50 || users.isPending} onClick={() => setOffset(n => n+50)}>Next</button></div>
  </section>;
}
