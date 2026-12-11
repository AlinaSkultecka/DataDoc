# Batch A — local production preparation
Back up or commit first. Extract at repository root. No Azure or Docker work.

## Run
From root: `python -m pytest -q`. From frontend: `npm install -D @playwright/test`, `npx playwright install chromium`, `npm run build`, `npm run lint`, `npx vitest run src`, `npx playwright test`.
Playwright uses a separate Vite port 5174 and mocked API port 8999. Do not start a real API there. These tests exercise browser UI, not real cookie security. Keep test reports out of Git (playwright-report/, test-results/). If an existing Playwright config exists, merge rather than overwrite.

## Local real acceptance
Run existing verify_login.py against local backend for both roles. Verify real login, refresh, logout, deactivation, forbidden admin API access. Never share credentials. Avoid paid research/ingestion during tests.

## Production configuration checklist (not activated)
Keep local APP_ENV=development. For deployment use APP_ENV=production, HTTPS frontend/API, explicit matching API_CORS_ORIGINS and AUTH_ALLOWED_ORIGINS, secure cookies, same-site or same-origin architecture. No wildcard origins. Secrets outside Git. Set VITE_API_BASE_URL to deployed HTTPS API before building. Restrict readiness and API documentation at infrastructure boundary. Configure TLS/HSTS at proxy, CSP on frontend, trusted proxy settings, distributed login throttling, request size/time limits, shared ingestion locking, audit logs, password reset and session concurrency review. Current process-local rate limiter is not a distributed production control. Do not expose local dev server publicly.

## Limits
Lazy loading splits routes; measure actual build output before claiming improvement. New API headers do not configure frontend CSP or cover CORS preflight. Existing source packages were used, not a live checkout. Tests/build must be executed locally. No new backend dependencies.
