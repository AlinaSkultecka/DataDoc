resource "azurerm_log_analytics_workspace" "datadoc" {
  name                = "log-${local.app_name}"
  resource_group_name = azurerm_resource_group.datadoc.name
  location            = azurerm_resource_group.datadoc.location
  sku                 = "PerGB2018"
  retention_in_days   = 30
  daily_quota_gb      = 0.1
  tags                = local.tags
}

resource "azurerm_container_app_environment" "datadoc" {
  name                       = "cae-${local.app_name}"
  resource_group_name        = azurerm_resource_group.datadoc.name
  location                   = azurerm_resource_group.datadoc.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.datadoc.id
  tags                       = local.tags
}

locals {
  public_origin = "https://${local.app_name}.${azurerm_container_app_environment.datadoc.default_domain}"
  secret_env = {
    OPENAI_API_KEY   = "openai-api-key"
    PINECONE_API_KEY = "pinecone-api-key"
    SERPAPI_KEY      = "serpapi-key"
    SQL_PASSWORD     = "sql-password"
  }
  backend_env = {
    APP_ENV                      = "production"
    SQL_AUTH_MODE                = "sql"
    SQL_SERVER                   = "tcp:${azurerm_mssql_server.datadoc.fully_qualified_domain_name},1433"
    SQL_DATABASE                 = local.database_name
    SQL_DRIVER                   = "ODBC Driver 18 for SQL Server"
    SQL_USERNAME                 = local.sql_admin
    SQL_TRUST_SERVER_CERTIFICATE = "no"
    OPENAI_CHAT_MODEL            = var.openai_chat_model
    OPENAI_EMBEDDING_MODEL       = "text-embedding-3-small"
    OPENAI_EMBEDDING_DIMENSIONS  = "1536"
    PINECONE_INDEX_NAME          = var.pinecone_index_name
    PINECONE_NAMESPACE           = local.namespace
    API_CORS_ORIGINS             = local.public_origin
    AUTH_ALLOWED_ORIGINS         = local.public_origin
    PDF_RETENTION_DAYS           = "30"
  }
}

# Phase 2: images and Key Vault secrets must already exist.
resource "azurerm_container_app" "datadoc" {
  count                        = var.deploy_app ? 1 : 0
  name                         = local.app_name
  resource_group_name          = azurerm_resource_group.datadoc.name
  container_app_environment_id = azurerm_container_app_environment.datadoc.id
  revision_mode                = "Single"
  tags                         = local.tags

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.datadoc.id]
  }

  registry {
    server   = azurerm_container_registry.datadoc.login_server
    identity = azurerm_user_assigned_identity.datadoc.id
  }

  dynamic "secret" {
    for_each = toset(values(local.secret_env))
    content {
      name                = secret.value
      identity            = azurerm_user_assigned_identity.datadoc.id
      key_vault_secret_id = "${azurerm_key_vault.datadoc.vault_uri}secrets/${secret.value}"
    }
  }

  ingress {
    external_enabled           = true
    allow_insecure_connections = false
    target_port                = 80
    transport                  = "http"
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = var.min_replicas
    max_replicas = 1

    # 1.0 total vCPU and 2Gi total memory: a valid Consumption combination.
    container {
      name   = "frontend"
      image  = "${azurerm_container_registry.datadoc.login_server}/datadoc-frontend:${var.image_tag}"
      cpu    = 0.25
      memory = "0.5Gi"
    }
    container {
      name   = "backend"
      image  = "${azurerm_container_registry.datadoc.login_server}/datadoc-backend:${var.image_tag}"
      cpu    = 0.75
      memory = "1.5Gi"

      dynamic "env" {
        for_each = local.backend_env
        content {
          name  = env.key
          value = env.value
        }
      }
      dynamic "env" {
        for_each = local.secret_env
        content {
          name        = env.key
          secret_name = env.value
        }
      }
      liveness_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/health/live"
      }
      readiness_probe {
        # Do not gate initial deployment on SQL: its firewall is configured
        # after we discover this app's outbound addresses.
        transport = "HTTP"
        port      = 8000
        path      = "/health/live"
      }
    }
  }
  depends_on = [
    azapi_resource.database,
    azurerm_role_assignment.app_pull,
    azurerm_role_assignment.app_secrets
  ]
}
