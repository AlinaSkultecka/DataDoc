resource "azurerm_mssql_server" "datadoc" {
  name                          = "sql-datadoc-${local.suffix}"
  resource_group_name           = data.azurerm_resource_group.datadoc.name
  location                      = data.azurerm_resource_group.datadoc.location
  version                       = "12.0"
  administrator_login           = local.sql_admin
  administrator_login_password  = var.sql_admin_password
  minimum_tls_version           = "1.2"
  public_network_access_enabled = true
  connection_policy             = "Proxy"
  tags                          = local.tags
}

# Azure SQL Database with the free database offer.
# Automatically pauses when the free monthly limit is exhausted.
resource "azapi_resource" "database" {
  type      = "Microsoft.Sql/servers/databases@2023-08-01"
  name      = local.database_name
  parent_id = azurerm_mssql_server.datadoc.id
  location  = data.azurerm_resource_group.datadoc.location
  tags      = local.tags

  body = {
    sku = {
      name     = "GP_S_Gen5"
      tier     = "GeneralPurpose"
      family   = "Gen5"
      capacity = 2
    }

    properties = {
      createMode                       = "Default"
      maxSizeBytes                     = 34359738368
      requestedBackupStorageRedundancy = "Local"
      useFreeLimit                     = true
      freeLimitExhaustionBehavior      = "AutoPause"
    }
  }
}

# Option 1: Restrict SQL access to individual outbound IP addresses.
# Container App outbound addresses can change over time.
resource "azurerm_mssql_firewall_rule" "app" {
  for_each = var.sql_allowed_ips

  name             = "aca-${replace(each.value, ".", "-")}"
  server_id        = azurerm_mssql_server.datadoc.id
  start_ip_address = each.value
  end_ip_address   = each.value
}

# Option 2: Allow connections from Azure services.
# Intended for temporary school deployment.
# Allows connection attempts from other Azure subscriptions.
# SQL authentication is still required.
resource "azurerm_mssql_firewall_rule" "allow_azure" {
  count = var.allow_azure_services ? 1 : 0

  name             = "AllowAllWindowsAzureIps"
  server_id        = azurerm_mssql_server.datadoc.id
  start_ip_address = "0.0.0.0"
  end_ip_address   = "0.0.0.0"
}
