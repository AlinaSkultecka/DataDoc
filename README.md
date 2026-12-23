# DataDoc

[![CI/CD](https://github.com/AlinaSkultecka/DataDoc/actions/workflows/pipeline.yml/badge.svg?branch=master)](https://github.com/AlinaSkultecka/DataDoc/actions/workflows/pipeline.yml)

**Python 3.13 · React · LangGraph · Docker · Terraform · Microsoft Azure**

**An AI-powered research assistant for scientific literature, built with agentic Retrieval-Augmented Generation (RAG).**

DataDoc helps users explore scientific publications, retrieve relevant evidence and generate research-oriented answers with citations. It combines a searchable collection of open-access scientific papers with live literature and web search, using a LangGraph agent to coordinate retrieval and answer generation.

The project demonstrates the complete lifecycle of a RAG application: document discovery, ingestion, embeddings, vector search, agent orchestration, evaluation, API development and a web interface.

## Deployment status

DataDoc is deployed to Microsoft Azure. The automated CI/CD pipeline and hosted website were successfully verified on 23 December 2026. The deployment is an educational environment with IP-restricted HTTPS ingress and authenticated application access; it is not an unrestricted public demo.

- [CI/CD workflow runs](https://github.com/AlinaSkultecka/DataDoc/actions/workflows/pipeline.yml)
- [Azure deployment and operations](docs/AZURE_DEPLOYMENT.md)
- [CI/CD and automated testing](docs/CICD.md)

## Features

- **Scientific literature discovery:** search PubMed Central (PMC) through NCBI E-utilities and retrieve publication metadata and abstracts.
- **Automated PDF ingestion:** download available PDFs from the PMC Open Access Cloud Service, extract text, remove references and split documents into chunks.
- **Semantic search:** generate OpenAI embeddings and store searchable text, vectors and source metadata in Pinecone.
- **Agentic research:** coordinate knowledge-base retrieval, article-specific search, external literature and web search using LangGraph.
- **Source-grounded answers:** retain publication identifiers and page metadata to support citations and evidence inspection.
- **Knowledge base management:** track publications, processing status and chunk counts in SQL Server; skip already indexed articles.
- **Administration:** authenticated users, role-based access and administrator-only ingestion by PMCID, batch or research topic. Topic requests are limited to 10 publications.
- **Evaluation and monitoring:** compare retrieval strategies, inspect evaluation results and check application health.



## Application Preview

### AI Research Assistant

Agentic RAG-powered research assistant that retrieves
scientific evidence and generates structured answers
with source citations using LangGraph, OpenAI and Pinecone.

![Research Assistant](docs/screenshots/application/research-assistant.png)

### Retrieval Evaluation

Evaluation dashboard presenting historical retrieval
performance, relevance metrics and a comparison of
baseline and diversified retrieval strategies.

![Retrieval Evaluation](docs/screenshots/application/retrieval-evaluation.png)

### Azure Deployment

Successfully deployed to Azure Container Apps in North
Europe, with Terraform-managed infrastructure, HTTPS
ingress, managed identities and Azure Log Analytics
integration.

![Azure Container App](docs/screenshots/azure/container-app-overview.png)

### Automated CI/CD Pipeline

GitHub Actions pipeline integrating automated backend
and frontend testing, Playwright browser tests,
Terraform validation, Docker image publishing,
passwordless Azure authentication and automated
deployment with revision health verification.

![CI/CD Pipeline](docs/screenshots/devops/cicd-pipeline.png)

### Deployment Availability

The Azure deployment was successfully validated on
December 23, 2026. Cloud resources may be decommissioned
to control costs. The screenshots preserve evidence of
the working deployment, and the application can be
redeployed using the included Terraform configuration
and CI/CD workflows.

For additional application screenshots, cloud
infrastructure and deployment evidence, see the
[Project Screenshot Gallery](docs/SCREENSHOTS.md).



## Architecture

```mermaid
flowchart TD
    UI[React + TypeScript frontend] --> API[FastAPI backend]
    API --> Agent[LangGraph research agent]
    API --> Ingest[Ingestion pipeline]
    CLI[Bulk ingestion script] --> Ingest
    Ingest --> PMC[PMC search and Open Access PDFs]
    Ingest --> PDF[Extract, clean and chunk text]
    PDF --> Embed[OpenAI embeddings]
    Embed --> PC[(Pinecone)]
    Ingest --> SQL[(SQL Server)]
    API --> SQL
    Agent --> PC
    Agent --> PMC
    Agent --> Web[SerpAPI web search]
    Agent --> LLM[OpenAI chat model]
    LLM --> Agent
```

SQL Server is the publication registry and application database. Pinecone stores document chunks, embeddings and retrieval metadata. Original PDFs are stored locally under `data/raw/`. The agent retrieves evidence at question time; bulk ingestion is a separate operation.

### Azure deployment architecture

```mermaid
flowchart LR
    GH[GitHub Actions] -->|OIDC and image push| ACR[Azure Container Registry]
    TF[Local Terraform] -. provisions .-> ENV
    User[Authorized browser] -->|HTTPS| NG
    subgraph ENV[Azure Container Apps Environment]
        subgraph APP[DataDoc Container App]
            NG[React / Nginx] -->|localhost:8000| API[FastAPI / LangGraph]
        end
    end
    ACR -->|Managed identity image pull| APP
    API --> SQL[(Azure SQL Database)]
    KV[Azure Key Vault] -->|Secret references| APP
    ENV --> LOG[Log Analytics]
    API --> EXT[OpenAI / Pinecone / PMC / SerpAPI]
```

The frontend and backend run as two containers in a single Container App in North Europe. Nginx serves the frontend and proxies API and health requests to FastAPI on localhost. Azure SQL stores application records, while Pinecone remains an external vector database. The cloud deployment uses a separate database and namespace from local development. Container-local PDF files are not durable across replica replacement.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, shadcn/ui, TanStack Query, React Router, Lucide React |
| Backend | Python, FastAPI, Pydantic |
| Agent orchestration | LangGraph, LangChain |
| Language models and embeddings | OpenAI |
| Vector database | Pinecone |
| Relational database | SQL Server, SQLAlchemy, pyodbc, Alembic |
| Scientific literature | NCBI E-utilities, PubMed Central, PMC Open Access Cloud Service |
| Web search | SerpAPI |
| PDF processing | pypdf, LangChain text splitters |
| Testing | pytest, pytest-cov, Vitest, Playwright, Oxlint |
| Containerization | Docker, Docker Compose, Nginx |
| Cloud | Azure Container Apps, Azure Container Registry, Azure SQL Database, Key Vault, Log Analytics |
| Infrastructure as code | Terraform (AzureRM, AzAPI, Random) |
| CI/CD | GitHub Actions, reusable workflows, OIDC, managed identities, Azure RBAC |

## Project structure

```text
DataDoc/
├── .github/workflows/  # CI, CD and pipeline orchestration
├── infra/              # Terraform and initial deployment scripts
├── backend/
│   ├── agent/          # Agent graph, tools, prompts and citations
│   ├── api/            # FastAPI routers, schemas and services
│   ├── core/           # Database connection and models
│   ├── ingestion/      # PDF processing, indexing and registry
│   ├── rag/            # Embeddings, vector storage and retrieval
│   ├── research/       # Literature and external research providers
│   ├── security/       # Authentication and security utilities
│   ├── paths.py
│   └── settings.py
├── frontend/           # React application (frontend/src/)
├── data/               # Local application data and downloaded PDFs
├── evaluation/         # Retrieval metrics, scripts, questions and results
├── migrations/         # Alembic database migrations
├── scripts/            # Bulk ingestion and operator utilities
├── tests/              # Backend unit and integration tests
├── docs/               # Project documentation
├── .env.example
├── alembic.ini
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

This overview focuses on the main application components rather than listing every file.

## Getting started

### Prerequisites

- Python 3.13 (the current development environment)
- Node.js 24 and npm (matching CI)
- SQL Server or SQL Server LocalDB, with ODBC Driver 18 installed
- OpenAI and Pinecone accounts and API keys
- SerpAPI key for web search
- A Pinecone dense index configured for cosine similarity and 1,536 dimensions when using the default embedding configuration

### 1. Install backend dependencies

From the repository root, using Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

### 2. Configure environment variables

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` with your own credentials and settings. Do not overwrite an existing working `.env` file.

| Variable | Purpose / example |
| --- | --- |
| `OPENAI_API_KEY` | OpenAI API credential |
| `OPENAI_CHAT_MODEL` | A chat model available to your OpenAI API account |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` |
| `OPENAI_EMBEDDING_DIMENSIONS` | `1536` |
| `PINECONE_API_KEY` | Pinecone API credential |
| `PINECONE_INDEX_NAME` | Your existing index, e.g. `langgraph-research-agent` |
| `PINECONE_NAMESPACE` | Your knowledge base namespace, e.g. `datadoc-v2-clean` |
| `SERPAPI_KEY` | Web search credential |
| `SQL_SERVER` | Your SQL Server instance |
| `SQL_DATABASE` | `DataDocDB` |
| `SQL_DRIVER` | `ODBC Driver 18 for SQL Server` |
| `SQL_AUTH_MODE` | `windows` for LocalDB or `sql` for SQL authentication |
| `SQL_USERNAME`, `SQL_PASSWORD` | Required for SQL authentication; keep the password private |
| `SQL_TRUST_SERVER_CERTIFICATE` | `yes` for local development if needed; `no` in Azure |
| `APP_ENV` | `development` for local development |
| `API_CORS_ORIGINS` | `http://127.0.0.1:5173` |
| `AUTH_ALLOWED_ORIGINS` | `http://127.0.0.1:5173` |
| `PDF_RETENTION_DAYS` | Local PDF retention setting, e.g. `30` |

Never commit API keys, passwords or the real `.env` file. Keep embedding dimensions consistent with the Pinecone index; changing the embedding model may require rebuilding the knowledge base.

### 3. Prepare the database

Create an empty `DataDocDB` database in your SQL Server instance if it does not already exist. LocalDB can use Windows integrated authentication (`SQL_AUTH_MODE=windows`); Docker SQL Server and Azure SQL use SQL authentication (`SQL_AUTH_MODE=sql`) with the corresponding username and password. Azure validates the SQL server certificate. Run the migrations and create an administrator:

```powershell
python -m alembic upgrade head
python -m scripts.admin.create_admin
```

Follow the interactive prompts to configure the account.

### 4. Start the backend

```powershell
python -m uvicorn backend.api.main:app --reload --host 127.0.0.1 --port 8000
```

- API documentation: http://127.0.0.1:8000/docs
- Liveness: http://127.0.0.1:8000/health/live
- Readiness: http://127.0.0.1:8000/health/ready

### 5. Start the frontend

Open a second terminal:

```powershell
cd frontend
npm ci
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Ensure `VITE_API_BASE_URL=http://127.0.0.1:8000` in the frontend `.env`. Open http://127.0.0.1:5173 and sign in. Use the same hostname consistently for local authentication and trusted-origin configuration.

For frontend structure, styling and development instructions, see [Frontend README](frontend/README.md).

## Building the knowledge base

### Ingestion pipeline

1. Search PMC for publications matching a scientific topic.
2. Identify available open-access PDFs and retrieve bibliographic metadata.
3. Download or reuse a local PDF identified by its PMCID.
4. Extract page text and remove bibliography sections.
5. Split text into overlapping chunks (default: 1,000 characters, 200-character overlap).
6. Generate OpenAI embeddings and upsert vectors with source metadata into Pinecone.
7. Update the SQL article registry with the indexing status and chunk count.

### Initial bulk ingestion

The bulk ingestion script is designed to seed the knowledge base independently of the web interface. Its initial focus is metabolic liver disease and related conditions.

| Research area | Target new publications |
| --- | ---: |
| MASLD, MAFLD and NAFLD | 30 |
| Liver fibrosis and cirrhosis | 30 |
| Type 2 diabetes and insulin resistance | 30 |
| Obesity and metabolic syndrome | 30 |
| MASLD and cardiovascular disease | 30 |
| **Total** | **150** |

To test bulk ingestion with a small request, run from the repository root:

```powershell
python -m scripts.build_knowledge_base --per-topic 1
```

Then start the full ingestion:

```powershell
python -m scripts.build_knowledge_base --per-topic 30
```

The script targets new articles, skips already indexed publications and uses extra search candidates to compensate for failures. The actual number indexed depends on available eligible PDFs. Re-running the script requests additional publications rather than restoring an exact previous quota. Avoid running multiple ingestion jobs concurrently. API usage can incur costs.

### Adding publications through the UI

Sign in as an administrator and open the ingestion page. Select a scientific topic, enter a publication count from 1 to 10 and submit the request. The existing pipeline adds eligible articles to the same configured knowledge base. The count is a search limit, not a guarantee of successful new indexing.

### Checking indexing progress

```sql
SELECT status, COUNT(*) AS article_count,
       SUM(chunk_count) AS total_chunks
FROM dbo.articles
GROUP BY status;
```

Inspect the configured namespace in Pinecone to confirm vector storage. One publication normally produces many vectors, so publication counts and vector counts are different.

## Research workflow

The research agent uses LangGraph to coordinate tools and state. Depending on the question, it can retrieve relevant chunks from Pinecone, search within a specific publication, obtain abstracts and consult external web sources. Retrieved evidence is used to generate a structured answer with citations.

Example research questions:

- What mechanisms link insulin resistance and MASLD?
- What evidence connects liver fibrosis with cardiovascular risk?
- How do recent studies describe non-invasive assessment of liver fibrosis?

## Evaluation and testing

Retrieval evaluation is centralized in `evaluation/`. It compares baseline semantic retrieval with diversified retrieval and supports relevance labeling and metric analysis. Evaluation questions and historical reports are kept separately from application code.

```powershell
python -m evaluation.evaluate_retrieval --strategy baseline
python -m evaluation.evaluate_retrieval --strategy diversified
```

Evaluation results are written to `evaluation/results/`. Historical results should not be treated as measurements of a newly rebuilt knowledge base; run evaluation again after changing the corpus.

### Historical retrieval benchmark

The benchmark recorded on 9 December 2026 used 15 questions (13 answerable and 2 unanswerable) and retrieved five chunks per question. The following baseline metrics apply to the answerable questions.

| Metric | Result |
| --- | ---: |
| Hit rate @ 5 | 100.00% |
| MRR @ 5 | 1.000 |
| Article coverage | 92.31% |
| Mean retrieval latency | 1.029 s |

| Retrieval strategy | Relevant chunks | Chunk relevance |
| --- | ---: | ---: |
| Baseline semantic | 41 / 65 | 63.08% |
| Diversified | 34 / 65 | 52.31% |

Relevance labels were LLM-assisted and require human verification. Latency excludes answer generation. These historical retrieval results do not measure generated answer accuracy or guarantee performance on the current corpus.

### Automated tests

Run backend tests from the repository root:

```powershell
$env:APP_ENV = "development"
$env:API_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
$env:AUTH_ALLOWED_ORIGINS = $env:API_CORS_ORIGINS
python -m pytest tests/unit tests/integration/api -m "not live" --cov=backend
```

Run frontend checks from `frontend/`:

```powershell
npm run lint
npm run build
npm test
```

Browser end-to-end tests use synthetic API responses. From `frontend/`:

```powershell
npx playwright install chromium
npm run test:e2e
```

## Continuous integration and deployment

Three GitHub Actions files separate orchestration from implementation:

| Workflow | Responsibility |
| --- | --- |
| `.github/workflows/pipeline.yml` | Triggers CI on pushes and pull requests to `master`; starts CD only after successful CI on `master` outside pull requests |
| `.github/workflows/ci.yml` | Backend tests and coverage, frontend lint/tests/build, Playwright browser tests, Terraform formatting and validation |
| `.github/workflows/cd.yml` | Builds and publishes commit-tagged Docker images, authenticates to Azure using OIDC, updates both containers and verifies revision health and image versions |

```mermaid
flowchart TD
    Push[Push to master] --> CI[Reusable CI workflow]
    CI --> B[Backend tests and coverage]
    CI --> F[Frontend lint, tests and build]
    CI --> E[Playwright browser tests]
    CI --> T[Terraform validation]
    B --> Gate{All jobs successful?}
    F --> Gate
    E --> Gate
    T --> Gate
    Gate -->|No| Stop[Deployment blocked]
    Gate -->|Yes| CD[Reusable CD workflow]
    CD --> Build[Build both Docker images]
    Build --> Login[Azure OIDC login and ACR authentication]
    Login --> Publish[Publish commit-tagged images]
    Publish --> Deploy[Update Container App revision]
    Deploy --> Verify[Verify health and expected image versions]
```

CI does not require production API credentials. Test artifacts and the frontend build are retained for seven days. Terraform provisions infrastructure separately from application releases; CI validates Terraform but does not apply it. Database migrations remain an explicit operator task.

See [CI/CD documentation](docs/CICD.md) for workflow triggers, quality gates and deployment verification.

## Security and responsible use

DataDoc includes authentication, role-based access, session management, trusted-origin checks and API hardening. Production uses HTTPS, IP-restricted ingress, secure HTTP-only session cookies, explicitly configured trusted origins, managed identities and Key Vault secret references. GitHub Actions authenticates with short-lived OIDC tokens rather than stored Azure client secrets. The deployment identity has resource-scoped permissions; the runtime identity pulls images and reads secrets. The current school-subscription RBAC restrictions required Contributor on selected resources, which is broader than the minimum individual permissions. See [Azure deployment documentation](docs/AZURE_DEPLOYMENT.md) for limitations and operational safeguards.

Automated literature retrieval uses PMC's Open Access Cloud Service. Respect article-specific licenses, attribution requirements and provider request limits. The initial bulk script is designed to select CC BY and CC0 publications with available PDFs. Open access does not automatically mean unrestricted reuse.

DataDoc is a research and educational tool, not a clinical decision-support system. AI-generated answers and citations can contain errors and should be checked against original publications.

## Current status and roadmap

The project includes a modular Python backend, a React frontend, centralized retrieval evaluation, authentication, administrative workflows, Docker containerization, Terraform-managed Azure infrastructure and a working automated CI/CD pipeline.

### Knowledge base snapshot

The latest recorded ingestion snapshot for the `datadoc-v2-clean` namespace contains:

| Metric | Count |
| --- | ---: |
| Registered publications | 164 |
| Successfully indexed publications | 158 |
| Failed publications | 6 |
| Indexed chunks | 9,428 |
| Pinecone vectors | 9,428 |

These are recorded development results, not live database statistics. Failed publications are included in the registry total but not in the successfully indexed total.

### Remaining improvements

- Investigate failed ingestion attempts and improve retry and resume behavior.
- Repeat retrieval evaluation after corpus changes.
- Manually verify relevance labels and evaluate generated answer and citation quality.
- Validate browser end-to-end workflows after frontend changes.
- Introduce a controlled database migration and rollback process for application releases.
- Reconcile the outstanding local Terraform SQL password discrepancy before any full apply.
- Reduce deployment RBAC privileges where subscription policy permits, and improve SQL network isolation.
- Add deployed application smoke tests from an authorized network and durable document storage if required.

## References

- [PubMed Central](https://pmc.ncbi.nlm.nih.gov/)
- [PMC Cloud Service](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/)
- [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/)
- [LangGraph](https://docs.langchain.com/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Pinecone](https://docs.pinecone.io/)
- [OpenAI API](https://platform.openai.com/docs/)
- [Azure Container Apps](https://learn.microsoft.com/azure/container-apps/)
- [Terraform](https://developer.hashicorp.com/terraform/docs)
- [GitHub Actions](https://docs.github.com/actions)

## License

Copyright © 2026 Alina Skultecka.

DataDoc is available for personal, educational and
non-commercial research purposes.

Commercial use requires prior written permission
from the author.

See [LICENSE](LICENSE) for details.
