terraform {
  backend "azurerm" {
    resource_group_name  = "rg-datadoc-tfstate"
    storage_account_name = "YOUR_UNIQUE_STORAGE_NAME"
    container_name       = "tfstate"
    key                  = "datadoc.tfstate"

    use_azuread_auth = true
  }
}