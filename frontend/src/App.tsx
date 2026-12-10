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

function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<ResearchPage />} />

        <Route
          path="articles"
          element={<ArticlesPage />}
        />

        <Route
          path="ingestion"
          element={<IngestionPage />}
        />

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
    </Routes>
  );
}

export default App;