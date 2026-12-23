# DataDoc — Project Screenshot Gallery

[Back to project README](../README.md) · [Azure deployment](AZURE_DEPLOYMENT.md) · [CI/CD](CICD.md)

This gallery documents DataDoc's application functionality, Azure infrastructure and automated delivery pipeline. The screenshots preserve evidence of the successful cloud deployment validated on 23 December 2026. They are historical records, not a live service status page; the educational Azure environment may be decommissioned to control costs.

## Application

### Login

Authentication entry point for registered researchers and administrators.

![DataDoc login](docs/screenshots/application/login.png)

### Research workspace

Scientific research interface for submitting questions to the LangGraph-powered research agent.

![Research workspace](docs/screenshots/application/research-assistant.png)

### Research processing

User feedback while the research request is being processed.

![Research processing](docs/screenshots/application/research-processing.png)

### Research answer and citations

Example of a structured, evidence-oriented answer with source references. Generated claims and citations should be verified against original publications.

![Research answer](docs/screenshots/application/research-answer.png)

### Research execution trace

Visibility into the research agent's execution and evidence retrieval workflow.

![Research execution trace](docs/screenshots/application/research-execution-trace.png)

### Article library

Publication registry showing indexed scientific literature and associated processing information.

![Article library](docs/screenshots/application/article-library.png)

### Ingestion dashboard

Administrator workflow for adding publications to the knowledge base and reviewing per-article processing results, including unsuccessful attempts.

![Ingestion dashboard](docs/screenshots/application/ingestion-dashboard.png)

### Retrieval evaluation

Historical benchmark results and comparison of baseline and diversified retrieval strategies. These measurements do not establish generated answer accuracy or current corpus performance.

![Retrieval evaluation](docs/screenshots/application/retrieval-evaluation.png)

### System status

Application health monitoring for API liveness, configuration, SQL Server and Pinecone readiness.

![System status](docs/screenshots/application/system-status.png)

### User management

Administrator interface for account management and role-based access control.

![User management](docs/screenshots/application/user-management.png)

## Azure infrastructure

### Resource group

Overview of the cloud resources supporting the DataDoc deployment. The existing school resource group was shared with unrelated resources and was not managed as a Terraform resource.

![Azure resource group](docs/screenshots/azure/resource-group.png)

### Container App overview

Terraform-managed DataDoc Container App hosted in North Europe, with HTTPS ingress and Log Analytics integration. Frontend and backend run as separate containers within the same application.

![Container App overview](docs/screenshots/azure/container-app-overview.png)

### Healthy application revision

Active revision and traffic allocation, documenting the running deployment at the time of capture.

![Healthy Container App revision](docs/screenshots/azure/healthy-revision.png)

### Backend container image tags

Azure Container Registry repository containing backend images. Automated deployments use Git commit SHA tags to associate images with source revisions.

![Backend image tags](docs/screenshots/azure/backend-image-tags.png)

### Frontend container image tags

Azure Container Registry repository containing the React/Nginx frontend images, including commit-based deployment tags.

![Frontend image tags](docs/screenshots/azure/frontend-image-tags.png)

### Azure SQL Database

Cloud relational database used for application accounts, sessions and publication registry records.

![Azure SQL Database](docs/screenshots/azure/sql-database.png)

## Continuous integration and deployment

### Successful GitHub Actions pipeline

The orchestrated pipeline runs backend tests, frontend checks and builds, Playwright browser tests and Terraform validation. After successful CI, the deployment workflow builds and publishes Docker images, authenticates to Azure using OIDC, updates the Container App and verifies the revision health. The deployment shown here was completed before cloud decommissioning.

![Successful CI/CD pipeline](docs/screenshots/devops/cicd-pipeline.png)

[GitHub Actions history](https://github.com/AlinaSkultecka/DataDoc/actions)

## Deployment availability

The screenshots document a completed educational cloud deployment. The Azure endpoint is not an unrestricted public demo. When cloud resources are removed, the source code, local development setup, Terraform configuration and GitHub release remain available. Automated CI can continue independently of CD through the `DEPLOY_TO_AZURE` repository variable.

Application screenshots and infrastructure identifiers should be reviewed for sensitive information before publication. No credentials, Terraform state or database backups belong in this gallery.

[Back to project README](../README.md)
