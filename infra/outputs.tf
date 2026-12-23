output "resource_group" {
  value = data.azurerm_resource_group.datadoc.name
}
output "registry_name" {
  value = azurerm_container_registry.datadoc.name
}
output "registry_server" {
  value = azurerm_container_registry.datadoc.login_server
}
output "key_vault_name" {
  value = azurerm_key_vault.datadoc.name
}
output "sql_server_name" {
  value = azurerm_mssql_server.datadoc.name
}
output "app_name" {
  value = local.app_name
}
output "pinecone_namespace" {
  value = local.namespace
}
output "app_url" {
  value = var.deploy_app ? "https://${azurerm_container_app.datadoc[0].ingress[0].fqdn}" : null
}
output "outbound_ips" {
  value = var.deploy_app ? azurerm_container_app.datadoc[0].outbound_ip_addresses : []
}

output "azure_client_id" {
  value = azurerm_user_assigned_identity.github.client_id
}

output "azure_tenant_id" {
  value = data.azurerm_client_config.current.tenant_id
}

output "azure_subscription_id" {
  value = data.azurerm_client_config.current.subscription_id
}
