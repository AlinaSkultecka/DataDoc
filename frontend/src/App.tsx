import {
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { AppLayout } from "@/layouts/AppLayout";

import { ResearchPage } from "@/pages/ResearchPage";
import { ArticlesPage } from "@/pages/ArticlesPage";
import { IngestionPage } from "@/pages/IngestionPage";
import { EvaluationPage } from "@/pages/EvaluationPage";
import { SystemStatusPage } from "@/pages/SystemStatusPage";

import { AuthProvider } from "@/auth/AuthContext";
import { ProtectedRoute } from "@/auth/ProtectedRoute";
import { UsersPage } from "@/pages/UsersPage";
import { LoginPage } from "@/pages/LoginPage";

function App() {
  return (
    <AuthProvider>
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
    </AuthProvider>
  );
}

export default App;
