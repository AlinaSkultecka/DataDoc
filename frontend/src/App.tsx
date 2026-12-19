import { lazy, Suspense } from "react";

import {
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { AuthProvider } from "@/auth/AuthContext";
import { ProtectedRoute } from "@/auth/ProtectedRoute";

import { AppLayout } from "@/layouts/AppLayout";
import { LoginPage } from "@/pages/LoginPage";


// Lazy-loaded application pages.
const ResearchPage = lazy(() =>
  import("@/pages/ResearchPage").then((module) => ({
    default: module.ResearchPage,
  })),
);

const ArticlesPage = lazy(() =>
  import("@/pages/ArticlesPage").then((module) => ({
    default: module.ArticlesPage,
  })),
);

const IngestionPage = lazy(() =>
  import("@/pages/IngestionPage").then((module) => ({
    default: module.IngestionPage,
  })),
);

const EvaluationPage = lazy(() =>
  import("@/pages/EvaluationPage").then((module) => ({
    default: module.EvaluationPage,
  })),
);

const SystemStatusPage = lazy(() =>
  import("@/pages/SystemStatusPage").then((module) => ({
    default: module.SystemStatusPage,
  })),
);

const UsersPage = lazy(() =>
  import("@/pages/UsersPage").then((module) => ({
    default: module.UsersPage,
  })),
);


function App() {
  return (
    <AuthProvider>

      <Suspense
        fallback={
          <p
            role="status"
            className="loading-state"
          >
            Loading page...
          </p>
        }
      >

        <Routes>

          {/* Public route */}
          <Route
            path="login"
            element={<LoginPage />}
          />


          {/* Authenticated routes */}
          <Route element={<ProtectedRoute />}>

            <Route element={<AppLayout />}>

              {/* Research */}
              <Route
                index
                element={<ResearchPage />}
              />

              {/* Article library */}
              <Route
                path="articles"
                element={<ArticlesPage />}
              />

              {/* Retrieval evaluation */}
              <Route
                path="evaluation"
                element={<EvaluationPage />}
              />

              {/* System monitoring */}
              <Route
                path="system"
                element={<SystemStatusPage />}
              />


              {/* Administrator-only routes */}
              <Route element={<ProtectedRoute admin />}>

                <Route
                  path="users"
                  element={<UsersPage />}
                />

                <Route
                  path="ingestion"
                  element={<IngestionPage />}
                />

              </Route>


              {/* Unknown routes */}
              <Route
                path="*"
                element={<Navigate to="/" replace />}
              />

            </Route>

          </Route>

        </Routes>

      </Suspense>

    </AuthProvider>
  );
}

export default App;
