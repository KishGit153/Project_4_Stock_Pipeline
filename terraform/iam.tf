data "azurerm_client_config" "current" {}

# Synapse managed identity needs read/write access to storage for external tables
resource "azurerm_role_assignment" "synapse_storage" {
  scope                = azurerm_storage_account.main.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_synapse_workspace.main.identity[0].principal_id
}

# Your own user account needs access to upload/download blobs locally
resource "azurerm_role_assignment" "user_storage" {
  scope                = azurerm_storage_account.main.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = data.azurerm_client_config.current.object_id
}