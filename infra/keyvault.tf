resource "azurerm_user_assigned_identity" "datadoc" {
  name                = "id-${local.app_name}"
  resource_group_name = data.azurerm_resource_group.datadoc.name
  location            = data.azurerm_resource_group.datadoc.location
  tags                = local.tags
}

resource "azurerm_key_vault" "datadoc" {
  name                       = "kv-datadoc-${local.suffix}"
  resource_group_name        = data.azurerm_resource_group.datadoc.name
  location                   = data.azurerm_resource_group.datadoc.location
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  soft_delete_retention_days = 7
  purge_protection_enabled   = false
  tags                       = local.tags
}

resource "azurerm_role_assignment" "developer_secrets" {
  scope                = azurerm_key_vault.datadoc.id
  role_definition_name = "Key Vault Secrets Officer"
  principal_id         = data.azurerm_client_config.current.object_id
  principal_type       = "User"
}

resource "azurerm_role_assignment" "app_secrets" {
  scope                = azurerm_key_vault.datadoc.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_user_assigned_identity.datadoc.principal_id
  principal_type       = "ServicePrincipal"
}