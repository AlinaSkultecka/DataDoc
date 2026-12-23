# Azure deployment and operations

[Back to DataDoc README](../README.md) · [CI/CD](CICD.md)

## 1. Deployment overview

DataDoc uses Azure Container Apps to host its React/Nginx frontend and FastAPI backend in a single Container App. Terraform manages the infrastructure from a local state file. GitHub Actions manages application image releases separately. The deployment and website were reported working on 23 December 2026.

```mermaid
flowchart LR
    Browser -->|HTTPS restricted by IP| Frontend
    subgraph ACA[Container Apps - North Europe]
        subgraph App[Single Container App]
            Frontend[Nginx :80] -->|localhost:8000| Backend[FastAPI]
        end
    end
    Registry[ACR] -->|Runtime identity| App
    Vault[Key Vault] -->|Secret references| App
    Backend --> SQL[(Azure SQL)]
    Backend --> Pinecone[(Pinecone)]
    Backend --> Providers[OpenAI / PMC / SerpAPI]
    ACA --> Logs[Log Analytics]
```

| Resource | Responsibility |
| --- | --- |
| Existing resource group | School-provided scope; not created or owned by Terraform |
| Container Apps Environment | Consumption workload profile in North Europe |
| Container App | Single revision mode, two containers, maximum one replica |
| Container Registry | Basic private registry; admin account disabled |
| Azure SQL Database | Users, sessions, articles and indexing status; configured serverless free-limit offer with auto-pause on exhaustion |
| Key Vault | Stores provider API keys and SQL password; RBAC authorization |
| Log Analytics | Container Apps diagnostic logging |
| User-assigned managed identities | Separate runtime and deployment identities |

SQL and the other resource-group-location resources are hosted in Sweden Central in the current deployment. The frontend uses 0.25 vCPU/0.5 GiB and the backend 0.75 vCPU/1.5 GiB. One replica is kept running in the current configuration. The design is suitable for a portfolio environment, not a high-availability deployment.

## 2. Infrastructure organization

| File | Responsibility |
| --- | --- |
| `infra/providers.tf` | Provider versions, Azure authentication and provider-registration configuration |
| `infra/main.tf` | Existing resource group, naming and tags |
| `infra/variables.tf` | Deployment inputs and validations |
| `infra/acr.tf` | Container Registry and access assignments |
| `infra/sql.tf` | SQL logical server, database and firewall rules |
| `infra/keyvault.tf` | Key Vault, application identity and secret access |
| `infra/container_apps.tf` | Environment, logging, Container App, networking and runtime settings |
| `infra/github_identity.tf` | GitHub identity, OIDC federation and deployment permissions |
| `infra/outputs.tf` | Resource names, endpoint and GitHub configuration identifiers |
| `infra/Publish-DataDoc.ps1` | Initial image publication and Key Vault secret configuration |

The Azure resource group must already exist and the operator needs permissions to create resources and the required scoped RBAC assignments. Azure provider registrations are not performed automatically by this configuration. Local state is intentionally used due to school-subscription authorization constraints. Keep `.terraform.lock.hcl` in version control; never commit state, plans, credentials or actual variable files. Keep an encrypted backup of state and coordinate infrastructure changes with the release operator.

## 3. Initial provisioning (new environment only)

Do not repeat initial provisioning for an existing working deployment. These commands are for an authorized operator using Windows PowerShell, Azure CLI, Terraform and Docker Desktop. Review resource names, resource-group input, OIDC subject, ingress allowlist and cost settings for the intended environment before applying.

1. Run `az login`, select the authorized subscription and verify it with `az account show`.
2. From `infra/`, prepare local ignored inputs. Set the resource group, working OpenAI model ID and SQL password (16–128 characters, upper/lowercase, digit and special character). Use the same SQL password for provisioning and Key Vault. The publish script specifically requires `TF_VAR_sql_admin_password` in the current shell; avoid conflicting values in `.tfvars` files. Set `deploy_app = false` for first provisioning.
3. Run `terraform init`, `terraform fmt -check`, `terraform validate` and `terraform plan "-input=false"`. Review the entire plan, then apply only the intended changes.
4. With Docker running and `TF_VAR_sql_admin_password` set securely, run `./Publish-DataDoc.ps1`. It prompts for API keys, writes secrets to Key Vault, builds and pushes initial Docker images, and writes ignored `deployment.auto.tfvars.json` to enable the Container App. The script briefly passes secret values to Azure CLI as process arguments; run it on a trusted workstation.
5. Configure the intended SQL firewall access. The current educational environment uses `allow_azure_services = true`; this is broader than an application-specific network rule. Do not run `Allow-AppSql.ps1` over that configuration without reviewing its effect on firewall inputs.
6. Review a new Terraform plan and apply to create the Container App and its scoped deployment role assignment. Check the URL with `terraform output -raw app_url` from an authorized network.
7. Run migrations and create the initial administrator using the backend container (see below). Configure GitHub repository variables as described in [CI/CD](CICD.md).

### Database initialization

From `infra/`, after the app is running and SQL connectivity is configured:

```powershell
$appName = terraform output -raw app_name
$rg = terraform output -raw resource_group
az containerapp exec --name $appName --resource-group $rg --container backend --command "/bin/bash"
```

Inside the backend container:

```bash
cd /app
python -m alembic upgrade head
python -m scripts.admin.create_admin
```

Follow the interactive prompts; never store the administrator password in GitHub or documentation. Verify readiness and sign in before starting ingestion. Migrations are not automatically executed by CD. Review schema changes, backups and compatibility before subsequent releases.

## 4. Security and identity

The runtime and deployment identities are deliberately separate. GitHub uses federated OIDC credentials restricted to the repository's `master` branch, with audience `api://AzureADTokenExchange`. The application retrieves secrets from Key Vault using its runtime identity; API keys are not stored in GitHub Actions variables.

| Identity | Role | Scope |
| --- | --- | --- |
| GitHub deployment identity | AcrPush | Container Registry |
| GitHub deployment identity | Contributor | Container App |
| GitHub deployment identity | Contributor | Container Apps Environment |
| GitHub deployment identity | Contributor | Runtime managed identity |
| Runtime identity | AcrPull | Container Registry |
| Runtime identity | Key Vault Secrets User | Key Vault |

The two linked-resource Contributor assignments allow Azure to validate environment join and runtime identity assignment during application updates. They are broader than necessary at the action level, but scoped to individual resources because the school subscription restricts assignable roles. Prefer narrower roles when permitted; do not grant subscription-wide access. Protect `master` because authorized workflow code can deploy application images.

Ingress uses HTTPS with an IP allowlist. Nginx serves the frontend on port 80 and forwards `/api/v1/` and health requests to FastAPI on localhost port 8000. Browser requests use the same origin; production session cookies are secure and HTTP-only, and trusted origins are explicit. The Azure SQL connection uses SQL authentication with TLS certificate verification and Proxy connection policy. The current Azure-services firewall rule permits connection attempts from other Azure customers as well as this application; authentication is still required. Private networking is a future improvement.

Key Vault secret names: `openai-api-key`, `pinecone-api-key`, `serpapi-key`, `sql-password`. SQL administrator credentials remain sensitive in local Terraform state. Do not publish actual credentials, private IP allowlist values or state files in documentation.

## 5. Routine operations and troubleshooting

For application releases, push to `master`; do not rerun initial provisioning. GitHub Actions updates the images in one revision, and Terraform ignores those image changes so routine infrastructure plans do not revert releases.

```powershell
$appName = terraform output -raw app_name
$rg = terraform output -raw resource_group
az containerapp revision list --name $appName --resource-group $rg -o table
az containerapp logs show --name $appName --resource-group $rg --container backend --tail 50
```

| Symptom | Check |
| --- | --- |
| Website inaccessible | Authorized source IP, HTTPS URL and active revision |
| Azure OIDC login failure | Tenant, client and subscription IDs; exact federated subject |
| `managedEnvironments/join/action` denied | Environment-scoped deployment role |
| `userAssignedIdentities/assign/action` denied | Runtime-identity-scoped deployment role |
| SQL connection timeout | Firewall, server name, Proxy policy and readiness logs |
| Unexpected SQL password update in Terraform plan | Compare intended local input with existing configuration securely; do not apply until reconciled |

From the authorized network, verify `/health/live`, `/health/ready`, sign-in and a representative application workflow. Liveness is not a full readiness check. The current Container App readiness probe also uses `/health/live`; CD revision verification does not guarantee external service functionality.

The Azure knowledge base uses a separate Pinecone namespace and SQL database from local development. Container-local PDF storage is ephemeral across replica replacement. Avoid simultaneous ingestion jobs; production ingestion and external API calls may incur costs.

## 6. Maintenance, costs and cleanup

Review a full Terraform plan after targeted recovery operations. At the time of this documentation update, a local SQL password discrepancy was unresolved; do not perform a full apply until corrected. Targeted plans are exceptional recovery actions, not the normal deployment process.

Monitor Azure spending and external provider usage. The SQL free-limit configuration does not guarantee that all resources or API calls are free. To retire the educational deployment, first disable automatic deployment, back up required data and local state, reconcile inputs, then review `terraform plan -destroy` and destroy only the resources managed by the correct state. Never delete the shared school resource group. External Pinecone data and provider accounts are not automatically removed by Terraform. Verify that remaining billable resources and soft-deleted resources are handled according to school policy.

## References

- [Azure Container Apps](https://learn.microsoft.com/azure/container-apps/)
- [Azure managed identities](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
- [Azure RBAC](https://learn.microsoft.com/azure/role-based-access-control/overview)
- [Terraform documentation](https://developer.hashicorp.com/terraform/docs)
