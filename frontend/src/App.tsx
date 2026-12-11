import { lazy, Suspense } from "react";
import {
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { AppLayout } from "@/layouts/AppLayout";

const ResearchPage = lazy(() => import("@/pages/ResearchPage").then(module => ({ default: module.ResearchPage })));
const ArticlesPage = lazy(() => import("@/features/articles/ArticlesPage").then(module => ({ default: module.ArticlesPage })));
const IngestionPage = lazy(() => import("@/pages/IngestionPage").then(module => ({ default: module.IngestionPage })));
const EvaluationPage = lazy(() => import("@/pages/EvaluationPage").then(module => ({ default: module.EvaluationPage })));
const SystemStatusPage = lazy(() => import("@/pages/SystemStatusPage").then(module => ({ default: module.SystemStatusPage })));

import { AuthProvider } from "@/auth/AuthContext";
import { ProtectedRoute } from "@/auth/ProtectedRoute";
const UsersPage = lazy(() => import("@/pages/UsersPage").then(module => ({ default: module.UsersPage })));
import { LoginPage } from "@/pages/LoginPage";

function App() {
  return (
    <AuthProvider>
    <Suspense fallback={<p role="status" className="p-8">Loading page…</p>}>
    <Routes>
      <Route path="login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
      <Route element={<AppLayout />}>
        <Route index element={<ResearchPage />} />

        <Route
          path="articles"
          element={<ArticlesPage />}
        />

        <Route element={<ProtectedRoute admin />}>
          <Route path="users" element={<UsersPage />} />
          <Route path="ingestion" element={<IngestionPage />} />
        </Route>

        <Route
          path="evaluation"
          element={<EvaluationPage />}
        />

        <Route
          path="system"
          element={<SystemStatusPage />}
        />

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
