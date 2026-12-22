resource "azurerm_mssql_server" "datadoc" {
  name                          = "sql-datadoc-${local.suffix}"
  resource_group_name           = azurerm_resource_group.datadoc.name
  location                      = azurerm_resource_group.datadoc.location
  version                       = "12.0"
  administrator_login           = local.sql_admin
  administrator_login_password  = var.sql_admin_password
  minimum_tls_version           = "1.2"
  public_network_access_enabled = true
  tags                          = local.tags
}

# Microsoft documents AzAPI for the free database offer. Do not remove
# useFreeLimit or enable paid overages if your subscription rejects it.
resource "azapi_resource" "database" {
  type      = "Microsoft.Sql/servers/databases@2023-08-01"
  name      = local.database_name
  parent_id = azurerm_mssql_server.datadoc.id
  location  = azurerm_resource_group.datadoc.location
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

# Never use the broad "allow all Azure services" 0.0.0.0 rule.
# Outbound addresses can change; refresh this list if connectivity fails.
resource "azurerm_mssql_firewall_rule" "app" {
  for_each         = var.sql_allowed_ips
  name             = "aca-${replace(each.value, ".", "-")}"
  server_id        = azurerm_mssql_server.datadoc.id
  start_ip_address = each.value
  end_ip_address   = each.value
}
