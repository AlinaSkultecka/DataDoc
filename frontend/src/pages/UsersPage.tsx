import {
  Eye,
  EyeOff,
  UserPlus,
  Users,
  Search,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

import { useState, type FormEvent } from "react";

import {
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import {
  createUser,
  listUsers,
  setUserActive,
} from "@/api/adminUsers";

import { getErrorMessage } from "@/api/errors";
import type { User } from "@/api/auth";

import { Button } from "@/components/ui/button";


// Number of users displayed per page.
const PAGE_SIZE = 50;


export function UsersPage() {
  const cache = useQueryClient();

  // Account creation form.
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [role, setRole] = useState<User["role"]>("user");

  // User list and pagination.
  const [offset, setOffset] = useState(0);
  const [search, setSearch] = useState("");

  // Request state and feedback.
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");


  // Retrieve registered users.
  const users = useQuery({
    queryKey: ["admin-users", offset],
    queryFn: () => listUsers(offset),
    retry: false,
  });


  // Filter users on the current page by email.
  const filteredUsers = (users.data ?? []).filter(
    (user) =>
      user.email
        .toLowerCase()
        .includes(search.toLowerCase()),
  );

  const currentPage = Math.floor(offset / PAGE_SIZE) + 1;


  // Clear notification messages.
  function clearFeedback() {
    setError("");
    setMessage("");
  }


  // Create a new user account.
  async function handleCreateUser(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (busy) return;

    setBusy(true);
    clearFeedback();

    try {
      await createUser(email, password, role);

      // Reset the form after successful creation.
      setEmail("");
      setPassword("");
      setRole("user");

      setMessage("Account created successfully.");

      // Refresh the registered users list.
      await cache.invalidateQueries({
        queryKey: ["admin-users"],
      });
    } catch (error) {
      setError(getErrorMessage(error));
    } finally {
      // Do not retain passwords after submission.
      setPassword("");
      setShowPassword(false);
      setBusy(false);
    }
  }


  // Activate or deactivate an existing account.
  async function handleToggleUser(user: User) {
    if (busy) return;

    // Active administrator accounts are protected.
    if (user.role === "admin" && user.is_active) {
      return;
    }

    setBusy(true);
    clearFeedback();

    try {
      await setUserActive(
        user.id,
        !user.is_active,
      );

      setMessage(
        user.is_active
          ? "Account deactivated successfully."
          : "Account activated successfully.",
      );

      await cache.invalidateQueries({
        queryKey: ["admin-users"],
      });
    } catch (error) {
      setError(getErrorMessage(error));
    } finally {
      setBusy(false);
    }
  }


  return (
    <div className="page-container-wide">

      {/* Page header */}
      <header>
        <h1 className="page-title">
          User management
        </h1>

        <p className="page-description">
          Manage user accounts, roles and access permissions.
        </p>
      </header>


      {/* ==========================================
          CREATE ACCOUNT
      ========================================== */}

      <section className="panel space-y-4">

        {/* Section header */}
        <div className="section-header">
          <div className="icon-box-large">
            <UserPlus className="section-icon-large" />
          </div>

          <div>
            <h2 className="section-title">
              Create account
            </h2>

            <p className="section-description">
              Grant a new user access to DataDoc.
            </p>
          </div>
        </div>

        <div className="section-divider" />


        {/* Account creation form */}
        <form
          onSubmit={handleCreateUser}
          className="form-layout"
        >

          {/* Email and password */}
          <div className="grid-two">

            {/* Email address */}
            <div className="form-field">
              <label
                htmlFor="new-user-email"
                className="form-label"
              >
                Email address
              </label>

              <input
                id="new-user-email"
                className="form-input"
                type="email"
                placeholder="researcher@example.com"
                required
                maxLength={320}
                value={email}
                disabled={busy}
                onChange={(event) =>
                  setEmail(event.target.value)
                }
              />
            </div>


            {/* Initial password */}
            <div className="form-field">
              <label
                htmlFor="new-user-password"
                className="form-label"
              >
                Initial password
              </label>

              <div className="relative">
                <input
                  id="new-user-password"
                  className="form-input pr-12"
                  type={
                    showPassword ? "text" : "password"
                  }
                  placeholder="Enter initial password"
                  autoComplete="new-password"
                  required
                  minLength={15}
                  maxLength={128}
                  value={password}
                  disabled={busy}
                  onChange={(event) =>
                    setPassword(event.target.value)
                  }
                />

                {/* Password visibility button */}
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

              <p className="helper-text">
                Password must contain 15 to 128 characters.
              </p>
            </div>
          </div>


          {/* Account role and submit button */}
          <div className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">

            <div className="form-field w-full md:max-w-sm">
              <label
                htmlFor="new-user-role"
                className="form-label"
              >
                Account role
              </label>

              <select
                id="new-user-role"
                className="form-input"
                value={role}
                disabled={busy}
                onChange={(event) =>
                  setRole(
                    event.target.value as User["role"],
                  )
                }
              >
                <option value="user">
                  Researcher
                </option>

                <option value="admin">
                  Administrator
                </option>
              </select>
            </div>

            <Button
              type="submit"
              disabled={busy}
              className="gap-2"
            >
              <UserPlus className="size-4" />
              Create user
            </Button>
          </div>
        </form>
      </section>


      {/* ==========================================
          SUCCESS AND ERROR MESSAGES
      ========================================== */}

      {message && (
        <div
          role="status"
          className="alert-success"
        >
          <CheckCircle2 className="size-5 shrink-0" />

          <p>{message}</p>
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="alert-error flex items-center gap-3"
        >
          <AlertCircle className="size-5 shrink-0" />

          <p>{error}</p>
        </div>
      )}


      {/* ==========================================
          REGISTERED USERS
      ========================================== */}

      <section className="panel space-y-4">

        {/* Section header */}
        <div className="section-header">
          <div className="icon-box-large">
            <Users className="section-icon-large" />
          </div>

          <div>
            <h2 className="section-title">
              Registered users
            </h2>

            <p className="section-description">
              View and manage existing accounts.
            </p>
          </div>
        </div>

        <div className="section-divider" />


        {/* Search field */}
        <div className="search-field">
          <Search className="search-icon" />

          <input
            className="form-input pl-10"
            aria-label="Filter current page by email"
            placeholder="Filter current page by email..."
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
          />
        </div>


        {/* Loading state */}
        {users.isPending && (
          <div
            role="status"
            className="loading-state"
          >
            <LoaderCircle className="section-icon animate-spin" />

            Loading users...
          </div>
        )}


        {/* Error state */}
        {users.isError && (
          <div
            role="alert"
            className="alert-error"
          >
            {getErrorMessage(users.error)}
          </div>
        )}


        {/* Registered users table */}
        {users.isSuccess && (
          <div className="table-container">
            <table className="data-table">

              {/* Table headings */}
              <thead>
                <tr>
                  {[
                    "Email",
                    "Role",
                    "Status",
                    "Created (UTC)",
                    "Last login (UTC)",
                    "Action",
                  ].map((heading) => (
                    <th
                      key={heading}
                      scope="col"
                    >
                      {heading}
                    </th>
                  ))}
                </tr>
              </thead>


              {/* Table rows */}
              <tbody>
                {filteredUsers.map((user) => (
                  <tr key={user.id}>

                    {/* Email */}
                    <td className="break-all font-medium">
                      {user.email}
                    </td>


                    {/* Account role */}
                    <td className="whitespace-nowrap">
                      <span
                        className={
                          user.role === "admin"
                            ? "role-admin"
                            : "role-user"
                        }
                      >
                        {user.role === "admin"
                          ? "Administrator"
                          : "Researcher"}
                      </span>
                    </td>


                    {/* Account status */}
                    <td className="whitespace-nowrap">
                      <span
                        className={`account-status ${
                          user.is_active
                            ? "status-success"
                            : "status-pending"
                        }`}
                      >
                        <span
                          className={`status-dot ${
                            user.is_active
                              ? "status-dot-active"
                              : "status-dot-inactive"
                          }`}
                        />

                        {user.is_active
                          ? "Active"
                          : "Inactive"}
                      </span>
                    </td>


                    {/* Account creation date */}
                    <td className="whitespace-nowrap text-muted-foreground">
                      {user.created_at.slice(0, 10)}
                    </td>


                    {/* Last login date */}
                    <td className="whitespace-nowrap text-muted-foreground">
                      {user.last_login_at?.slice(0, 10) ??
                        "Never"}
                    </td>


                    {/* Account management action */}
                    <td className="whitespace-nowrap">
                      {user.role === "admin" &&
                      user.is_active ? (
                        <span className="helper-text">
                          Protected
                        </span>
                      ) : (
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          disabled={busy}
                          onClick={() =>
                            void handleToggleUser(user)
                          }
                        >
                          {user.is_active
                            ? "Deactivate"
                            : "Activate"}
                        </Button>
                      )}
                    </td>
                  </tr>
                ))}


                {/* Empty search results */}
                {filteredUsers.length === 0 && (
                  <tr>
                    <td colSpan={6}>
                      <div className="empty-state">
                        No users found.
                      </div>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        )}


        {/* ========================================
            PAGINATION
        ======================================== */}

        <div className="pagination">

          <p className="muted-text">
            Page {currentPage}
            {" · "}
            {filteredUsers.length} users displayed
          </p>

          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={
                offset === 0 ||
                users.isPending ||
                busy
              }
              onClick={() =>
                setOffset((current) =>
                  Math.max(0, current - PAGE_SIZE),
                )
              }
            >
              <ChevronLeft className="size-4" />
              Previous
            </Button>

            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={
                users.data?.length !== PAGE_SIZE ||
                users.isPending ||
                busy
              }
              onClick={() =>
                setOffset((current) =>
                  current + PAGE_SIZE,
                )
              }
            >
              Next
              <ChevronRight className="size-4" />
            </Button>
          </div>
        </div>
      </section>
    </div>
  );
}