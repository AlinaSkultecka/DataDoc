# Managed identity used by GitHub Actions.
resource "azurerm_user_assigned_identity" "github" {
  name                = "id-datadoc-github"
  resource_group_name = data.azurerm_resource_group.datadoc.name
  location            = data.azurerm_resource_group.datadoc.location
  tags                = local.tags
}

# Trust GitHub Actions running from the master branch.
resource "azurerm_federated_identity_credential" "github" {
  name                      = "github-actions"
  user_assigned_identity_id = azurerm_user_assigned_identity.github.id

  audience = ["api://AzureADTokenExchange"]
  issuer   = "https://token.actions.githubusercontent.com"
  subject  = "repo:AlinaSkultecka/DataDoc:ref:refs/heads/master"
}

# Allow GitHub Actions to publish Docker images.
resource "azurerm_role_assignment" "github_acr_push" {
  scope                = azurerm_container_registry.datadoc.id
  role_definition_name = "AcrPush"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}

# Allow GitHub Actions to update the existing Container App.
resource "azurerm_role_assignment" "github_app_contributor" {
  count = var.deploy_app ? 1 : 0

  scope                = azurerm_container_app.datadoc[0].id
  role_definition_name = "Contributor"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}

# Allow GitHub Actions to use the Container Apps Environment.
resource "azurerm_role_assignment" "github_environment_contributor" {
  scope                = azurerm_container_app_environment.datadoc.id
  role_definition_name = "Contributor"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}

# Allow GitHub Actions to assign the application's runtime identity.
resource "azurerm_role_assignment" "github_identity_contributor" {
  scope                = azurerm_user_assigned_identity.datadoc.id
  role_definition_name = "Contributor"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}