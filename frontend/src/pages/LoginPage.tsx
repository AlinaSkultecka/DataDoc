import { useState, type FormEvent } from "react";
import { Navigate } from "react-router-dom";
import { ShieldCheck, Eye, EyeOff } from "lucide-react";
import { useAuth } from "@/auth/AuthContext";
import { getErrorMessage } from "@/api/errors";
export function LoginPage() {
  const {user, loading, error, signIn} = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [failure, setFailure] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setFailure("");
    try { await signIn(email, password); }
    catch (e) { setFailure(getErrorMessage(e)); }
    finally { setPassword(""); setShowPassword(false); setBusy(false); }
  }
  if (loading) return <p className="p-8" role="status">Checking session...</p>;
  if (user) return <Navigate to="/" replace />;
  return <main className="min-h-screen bg-background flex items-center justify-center p-6">
    <form onSubmit={submit} className="w-full max-w-md space-y-5 rounded-xl border bg-card p-8 shadow-xl">
      <ShieldCheck className="size-10 text-primary" />
      <h1 className="text-3xl font-semibold">DataDoc</h1>
      <p className="text-muted-foreground">Sign in to your scientific research workspace.</p>
      <label className="block">Email address<input className="mt-2 w-full rounded-md border bg-background p-3" type="email" autoComplete="username" required maxLength={320} value={email} onChange={e => setEmail(e.target.value)} /></label>
      <div>
        <label htmlFor="login-password" className="block">Password</label>
        <div className="relative mt-2">
          <input
            id="login-password"
            className={"w-full rounded-md border bg-background p-3 pr-12"}
            type={showPassword ? "text" : "password"}
            autoComplete="current-password"
            required maxLength={128}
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
      {(failure || error) && <p role="alert" className="text-sm text-destructive">{failure || error}</p>}
      <button disabled={busy} className="w-full rounded-md bg-primary p-3 font-medium text-primary-foreground disabled:opacity-50">{busy ? "Signing in..." : "Sign in"}</button>
      <p className="text-xs text-muted-foreground">Contact your administrator for account access.</p>
    </form>
  </main>;
}
