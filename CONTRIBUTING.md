
# Contributing to DataDoc

## Overview

DataDoc is a full-stack AI-powered scientific research assistant
developed and maintained by Alina Skultecka.

Suggestions, bug reports and improvements are welcome, subject to
the project's licensing terms.

## License

DataDoc is distributed under a custom Non-Commercial Software License.

Contributors must respect the licensing restrictions described in
[LICENSE.md](LICENSE.md).

Commercial use requires prior written permission from the copyright
holder.

## Development Environment

The following tools are required for local development:

| Technology | Purpose |
|------------|---------|
| Python 3.13 | Backend development |
| Node.js 24 | Frontend development |
| Git | Version control |
| Docker | Containerized development |
| SQL Server | Relational database |
| Terraform | Azure infrastructure management |
| Azure CLI | Optional cloud administration |

External API credentials are required for live OpenAI, Pinecone
and SerpAPI operations.

See [README.md](README.md) for detailed installation and application
configuration instructions.

## Development Workflow

1. Fork or clone the repository.
2. Create a branch for the proposed change.
3. Implement the change using the existing project architecture.
4. Run the relevant automated tests.
5. Update documentation where necessary.
6. Submit a pull request describing the changes.

Keep contributions focused and avoid unrelated modifications.

## Project Organization

| Directory | Responsibility |
|-----------|----------------|
| backend/ | FastAPI, application logic and AI research |
| frontend/ | React and TypeScript user interface |
| infra/ | Terraform and Azure infrastructure |
| migrations/ | Database schema migrations |
| scripts/ | Administration and automation utilities |
| tests/ | Backend automated tests |
| docs/ | Technical documentation |
| .github/workflows/ | Continuous integration and deployment |

## Coding Standards

### Backend

- Follow PEP 8 conventions.
- Use descriptive variable and function names.
- Maintain separation between API, business logic and data access.
- Use type annotations where appropriate.
- Handle errors explicitly.
- Avoid unnecessary dependencies.

### Frontend

- Use TypeScript for application logic.
- Follow the existing React component architecture.
- Reuse shared components and styles.
- Maintain accessible and consistent interface behavior.
- Keep API communication separate from presentation components.

### Infrastructure

- Use descriptive Terraform resource and variable names.
- Maintain resource-level access permissions.
- Keep credentials outside version-controlled configuration.
- Review infrastructure plans before applying changes.
- Never modify or delete unrelated Azure resources.

## Testing Requirements

Changes should include relevant automated tests.

### Backend Tests

Run from the repository root using the configured Python
virtual environment:

```bash
python -m pytest tests/unit tests/integration/api -v -m "not live"
```

### Frontend Tests and Build

Run from the frontend directory:

```bash
npm ci
npm run lint
npm run test:coverage
npm run test:e2e
npm run build
```

Playwright browser dependencies must be installed before running
end-to-end tests:

```bash
npx playwright install chromium
```

### Terraform Validation

Run from the infra directory:

```bash
terraform init -backend=false
terraform fmt -check -recursive
terraform validate
```

Automated tests should avoid unnecessary paid API requests and
production credentials.

## Continuous Integration and Deployment

DataDoc uses three GitHub Actions workflow files:

- `pipeline.yml` — workflow orchestration.
- `ci.yml` — automated testing and validation.
- `cd.yml` — automated Azure application deployment.

Deployment is permitted only after successful continuous integration.

The `DEPLOY_TO_AZURE` repository variable controls whether the
Azure deployment workflow is enabled.

The educational Azure infrastructure has been decommissioned.
Do not enable deployment until the required cloud infrastructure
has been provisioned and its configuration verified.

See [CI/CD Documentation](docs/CICD.md) for additional information.

## Commit Messages

Use clear commit messages following the Conventional Commits format.

Examples:

```text
feat(backend): add publication retrieval functionality
fix(frontend): correct authentication error handling
test(api): extend authentication test coverage
docs: update deployment documentation
refactor(agent): simplify research workflow
chore(infra): update Terraform configuration
```

## Pull Request Requirements

Before submitting a pull request, confirm that:

- [ ] The changes have a clearly defined purpose.
- [ ] Relevant automated tests pass.
- [ ] Frontend linting and builds succeed where applicable.
- [ ] Terraform configuration is valid where applicable.
- [ ] No credentials or sensitive files are included.
- [ ] Documentation has been updated where necessary.
- [ ] The changes comply with the project license.

## Reporting Issues

Bug reports should include:

- A clear description of the problem.
- Steps to reproduce the issue.
- Expected and actual behavior.
- Relevant environment information.
- Sanitized logs or screenshots, if applicable.

Security vulnerabilities must be reported privately according to
[SECURITY.md](SECURITY.md).

## Contribution Review

All contributions are subject to review by the repository owner.

The maintainer reserves the right to accept, request modifications
to or decline proposed changes based on project scope, quality,
security and licensing requirements.
