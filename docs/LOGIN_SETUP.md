# DataDoc login setup
Back up or commit your working tree before extracting. Extract at repository root. Existing library RBAC files are not replaced.

1. Ensure backend .env contains APP_ENV=development, API_CORS_ORIGINS=http://127.0.0.1:5173 and AUTH_ALLOWED_ORIGINS=http://127.0.0.1:5173 (edit existing entries; preserve secrets). Frontend .env VITE_API_BASE_URL=http://127.0.0.1:8000.
2. Activate venv; run python -m alembic upgrade head; python create_admin.py. Run again with role user for a regular account.
3. python -m pytest -q (expected 544, modified tests retain counts).
4. python -m uvicorn backend.api.main:app --reload --host 127.0.0.1 --port 8000
5. In another activated terminal: python verify_login.py (once per role).
6. In frontend: npm run generate:api; npm run build; npm run lint; npx vitest run; npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
7. Open http://127.0.0.1:5173. Check anonymous redirect, wrong password, correct password, refresh, sign out, browser back, regular user /ingestion redirect, admin /ingestion access. No research or valid ingestion request is needed for smoke testing.

Notes: API-key ingestion is replaced with cookie authentication. Old security helper remains unused. Ingestion page remains a placeholder. CLI is local operator-only; no public registration or admin user-management UI. Auth types are handwritten until generated schema is integrated. Cookie security scheme documentation is deferred. No real database/browser tests were executed in the packaging environment. Existing frontend tests may need adjustments if source has changed since export. Do not deploy development cookie settings to Azure.
