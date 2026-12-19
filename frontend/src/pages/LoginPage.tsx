import { useState, type FormEvent } from "react";
import { Navigate } from "react-router-dom";

import {
  ShieldCheck,
  Eye,
  EyeOff,
  LoaderCircle,
} from "lucide-react";

import { useAuth } from "@/auth/AuthContext";
import { getErrorMessage } from "@/api/errors";


export function LoginPage() {
  const { user, loading, error, signIn } = useAuth();

  // Login form state.
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  // Authentication feedback.
  const [failure, setFailure] = useState("");
  const [busy, setBusy] = useState(false);


  // Submit login credentials.
  async function submit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (busy) return;

    setBusy(true);
    setFailure("");

    try {
      await signIn(email, password);
    } catch (error) {
      setFailure(getErrorMessage(error));
    } finally {
      setPassword("");
      setShowPassword(false);
      setBusy(false);
    }
  }


  // Check the existing authentication session.
  if (loading) {
    return (
      <main className="login-page">
        <div
          role="status"
          className="loading-state"
        >
          <LoaderCircle className="section-icon animate-spin" />

          Checking session...
        </div>
      </main>
    );
  }


  // Redirect authenticated users.
  if (user) {
    return <Navigate to="/" replace />;
  }


  return (
    <main className="login-page">

      <form
        onSubmit={submit}
        className="login-card"
      >

        {/* Login header */}
        <header className="login-header">
          <ShieldCheck className="login-icon" />

          <h1 className="login-title">
            DataDoc
          </h1>

          <p className="login-description">
            Sign in to your scientific research workspace.
          </p>
        </header>

        <div className="section-divider" />


        {/* Login credentials */}
        <div className="form-layout">

          {/* Email address */}
          <div className="form-field">
            <label
              htmlFor="login-email"
              className="form-label"
            >
              Email address
            </label>

            <input
              id="login-email"
              className="form-input"
              type="email"
              autoComplete="username"
              placeholder="Enter your email"
              required
              maxLength={320}
              value={email}
              disabled={busy}
              onChange={(event) =>
                setEmail(event.target.value)
              }
            />
          </div>


          {/* Password */}
          <div className="form-field">
            <label
              htmlFor="login-password"
              className="form-label"
            >
              Password
            </label>

            <div className="relative">
              <input
                id="login-password"
                className="form-input pr-12"
                type={
                  showPassword ? "text" : "password"
                }
                autoComplete="current-password"
                placeholder="Enter your password"
                required
                maxLength={128}
                value={password}
                disabled={busy}
                onChange={(event) =>
                  setPassword(event.target.value)
                }
              />

              {/* Password visibility */}
              <button
                type="button"
                className="password-toggle"
                aria-label={
                  showPassword
                    ? "Hide password"
                    : "Show password"
                }
                title={
                  showPassword
                    ? "Hide password"
                    : "Show password"
                }
                disabled={busy}
                onClick={() =>
                  setShowPassword((value) => !value)
                }
              >
                {showPassword ? (
                  <EyeOff
                    className="size-4"
                    aria-hidden="true"
                  />
                ) : (
                  <Eye
                    className="size-4"
                    aria-hidden="true"
                  />
                )}
              </button>
            </div>
          </div>
        </div>


        {/* Authentication error */}
        {(failure || error) && (
          <p
            role="alert"
            className="alert-error"
          >
            {failure || error}
          </p>
        )}


        {/* Sign-in button */}
        <button
          type="submit"
          disabled={busy}
          className="login-submit"
        >
          {busy ? (
            <>
              <LoaderCircle className="size-4 animate-spin" />
              Signing in...
            </>
          ) : (
            "Sign in"
          )}
        </button>


        {/* Account access information */}
        <p className="login-footer">
          Contact your administrator for account access.
        </p>

      </form>
    </main>
  );
}