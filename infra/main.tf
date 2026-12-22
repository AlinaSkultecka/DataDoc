data "azurerm_client_config" "current" {}

# A new suffix isolates each deployment from the existing local knowledge base.
resource "random_id" "suffix" {
  byte_length = 4
}

locals {
  suffix        = random_id.suffix.hex
  app_name      = "datadoc-${local.suffix}"
  sql_admin     = "datadocadmin"
  database_name = "DataDocDB"
  namespace     = "datadoc-azure-${local.suffix}"
  tags = {
    project    = "DataDoc"
    purpose    = "school-portfolio"
    managed_by = "Terraform"
  }
}

resource "azurerm_resource_group" "datadoc" {
  name     = "rg-datadoc-${local.suffix}"
  location = var.location
  tags     = local.tags
}
