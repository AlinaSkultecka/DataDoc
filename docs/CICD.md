# Continuous integration and continuous deployment

[Back to DataDoc README](../README.md) · [Azure deployment](AZURE_DEPLOYMENT.md)

## 1. Purpose and design

DataDoc uses three GitHub Actions workflow files. A central orchestrator calls reusable CI and CD workflows. CI verifies the application and infrastructure configuration; CD publishes and deploys the tested commit only after CI succeeds. The successful pipeline and website were reported verified on 23 December 2026.

```mermaid
flowchart TD
    Trigger[Push or manual run on master] --> CI[ci.yml]
    PR[Pull request to master] --> CI
    CI --> Backend[Python tests and coverage]
    CI --> Frontend[Lint, Vitest and build]
    CI --> Browser[Playwright Chromium]
    CI --> Infra[Terraform validation]
    Backend --> Gate{All checks pass and eligible master run?}
    Frontend --> Gate
    Browser --> Gate
    Infra --> Gate
    Gate -->|No| Stop[Skip CD]
    Gate -->|Yes| CD[cd.yml]
    CD --> Build[Build both Docker images]
    Build --> Auth[OIDC and ACR login]
    Auth --> Push[Push SHA-tagged images]
    Push --> Release[Update both containers]
    Release --> Verify[Verify revision and image versions]
```

## 2. Workflow orchestration

| File | Trigger | Responsibility |
| --- | --- | --- |
| `.github/workflows/pipeline.yml` | Push, pull request to `master`, manual dispatch | Calls CI; CD uses `needs: ci` and a branch/event guard |
| `.github/workflows/ci.yml` | `workflow_call` | Executes four independent validation jobs |
| `.github/workflows/cd.yml` | `workflow_call` | Builds, publishes and deploys the exact tested commit |

| Event | CI | CD |
| --- | --- | --- |
| Push to master | Run | Run after CI succeeds |
| Pull request to master | Run | Skip |
| Manual run on master | Run | Run after CI succeeds |
| Failed CI job | Fail | Skip |

CI has read-only repository permissions. CD additionally receives `id-token: write` for OIDC authentication. Deployment concurrency uses `datadoc-production` with cancellation of running jobs disabled. The CD job checks the current master SHA both before building and before updating Azure, rejecting superseded commits. This reduces stale releases but is not a distributed transaction or a guarantee against every race.

## 3. Continuous integration

CI jobs run in parallel on Ubuntu runners.

| Job | Steps | Outputs |
| --- | --- | --- |
| Backend | Python 3.13, unixODBC, development dependencies, compile check, Pytest unit and API integration tests; excludes `live` marker | HTML/XML coverage and JUnit XML |
| Frontend | Node.js 24, `npm ci`, Oxlint, Vitest unit/integration tests with coverage, TypeScript/Vite build | Coverage and `dist/` build |
| Browser | Node.js 24, `npm ci`, Chromium with Playwright dependencies, E2E tests | Test-results artifacts when generated |
| Terraform | Setup Terraform, init without backend, format check, validate | Validation logs |

Backend tests use explicitly configured development origins so CORS behavior is consistent without a private `.env` file. API integration tests use synthetic fixtures and mocked dependencies. Playwright intercepts API requests and checks login, password visibility, protected routes, dashboard navigation, mocked ingestion, logout and expired-session behavior. It does not test the deployed database or real external services. Frontend build includes TypeScript compilation. There is no configured minimum coverage threshold in the workflow.

Artifacts are retained for seven days. The production images are rebuilt in CD from the tested source commit; the CI frontend artifact is not used as the deployment input. Terraform validation is static and does not execute `plan` or `apply` against Azure.

### Run checks locally

From repository root in an activated Python 3.13 virtual environment:

```powershell
python -m pip install -r requirements-dev.txt
$env:APP_ENV = "development"
$env:API_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
$env:AUTH_ALLOWED_ORIGINS = $env:API_CORS_ORIGINS
python -m compileall -q backend scripts migrations
python -m pytest tests/unit tests/integration/api -m "not live" --cov=backend
```

From `frontend/`:

```powershell
npm ci
npm run lint
npm run test:coverage
npm run build
npx playwright install chromium
npm run test:e2e
```

From `infra/`:

```powershell
terraform init "-backend=false"
terraform fmt -check -recursive
terraform validate
```

## 4. Continuous deployment

The CD job checks out `github.sha`, builds `linux/amd64` images using `backend/Dockerfile` and `frontend/Dockerfile.azure`, authenticates to Azure using OIDC, and pushes both images to ACR. Image names are `datadoc-backend:<commit-sha>` and `datadoc-frontend:<commit-sha>`. SHA tags identify the source commit; registry immutability is not enforced by this workflow.

The job identifies the two containers by name, updates their image references in one Azure resource update and checks the resulting revision. It polls for the `Healthy` state, equality with the latest ready revision and exact expected image references. The workflow produces a deployment summary. This is a revision-level verification, not a public HTTP smoke test or guarantee of database readiness.

### GitHub repository variables

Configure Settings → Secrets and variables → Actions → Variables. Use values from the correct local Terraform state; do not copy terminal prompt characters. These identifiers are configuration, not API credentials.

| Variable | Terraform output |
| --- | --- |
| `AZURE_CLIENT_ID` | `azure_client_id` |
| `AZURE_TENANT_ID` | `azure_tenant_id` |
| `AZURE_SUBSCRIPTION_ID` | `azure_subscription_id` |
| `ACR_NAME` | `registry_name` |
| `ACR_SERVER` | `registry_server` |
| `CONTAINER_APP_NAME` | `app_name` |
| `RESOURCE_GROUP` | `resource_group` |

Example: `terraform output -raw azure_client_id` from `infra/`. The Azure application secrets are managed separately in Key Vault. Do not add a client secret or production provider keys to CI.

## 5. Monitoring and failure handling

Open [GitHub Actions](https://github.com/AlinaSkultecka/DataDoc/actions/workflows/pipeline.yml) to inspect job logs, test artifacts and deployment summaries. Fix failing tests rather than disabling quality gates. For a failed deployment with no source changes, rerun failed jobs after correcting the external configuration; a newer master commit will cause the stale-commit guard to reject the earlier release.

Known resolved failures included missing CI CORS environment values, outdated Playwright assertions after dashboard redesign, malformed tenant ID and missing Azure linked-resource permissions. The final RBAC configuration is documented in [Azure deployment](AZURE_DEPLOYMENT.md).

## 6. Current limitations and future improvements

- No automatic database migrations or automatic rollback. Review schema compatibility and use an explicit operator-controlled migration process before incompatible releases.
- Browser tests use mocked responses. Verify the deployed website and readiness endpoint from the IP-allowed network after releases.
- No image vulnerability scan, dependency audit gate, SBOM or artifact signing is configured in the pipeline.
- No enforced coverage minimum or independent staging environment.
- Terraform state is local; infrastructure provisioning and application deployment have separate lifecycles.

## References

- [Reusable workflows](https://docs.github.com/actions/sharing-automations/reusing-workflows)
- [GitHub Actions OIDC with Azure](https://docs.github.com/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-azure)
- [Azure Container Apps revisions](https://learn.microsoft.com/azure/container-apps/revisions)
