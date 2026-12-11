# Dashboard batch
Replace the three existing page files and add the snapshot module. Existing App routes and administrator guard are unchanged. No new dependencies or backend changes. The ingestion API must be the cookie-authenticated version from the login batch.

From frontend: npm run build; npm run lint; npx vitest run. Start backend and frontend as before.

Acceptance checks: admin opens /ingestion; regular user is denied; invalid PMCID is rejected locally; existing indexed PMCID returns skipped; batch and topic results show per-item outcomes (new imports may cost money); system page handles readiness 503 and unreachable API; evaluation displays historical values, not live metrics. Test logout and route access. No automatic ingestion retry. Do not start a second job while a previous request may still be running.

Evaluation source: Pasted text (2).txt baseline summary and labels_clean_baseline_llm.json / labels_clean_diversified_llm.json. Only available metrics are displayed. Labels are provisional. Full diversified benchmark report is missing. No live evaluation or live ingestion progress is implemented. System checks are existing API endpoints; production readiness access and polling policy remain deployment tasks.

No local project dependency installation or build was available in the authoring environment; run your existing regression suite and browser checks.
