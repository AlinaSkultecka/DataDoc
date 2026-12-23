# Basic is a paid registry tier. The administrative account is disabled.
resource "azurerm_container_registry" "datadoc" {
  name                = "datadoc${local.suffix}"
  resource_group_name = data.azurerm_resource_group.datadoc.name
  location            = data.azurerm_resource_group.datadoc.location
  sku                 = "Basic"
  admin_enabled       = false
  tags                = local.tags
}

resource "azurerm_role_assignment" "developer_push" {
  scope                = azurerm_container_registry.datadoc.id
  role_definition_name = "AcrPush"
  principal_id         = data.azurerm_client_config.current.object_id
  principal_type       = "User"
}

resource "azurerm_role_assignment" "app_pull" {
  scope                = azurerm_container_registry.datadoc.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.datadoc.principal_id
  principal_type       = "ServicePrincipal"
}