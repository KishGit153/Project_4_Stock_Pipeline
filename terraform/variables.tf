variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
  default     = "uksouth"
}

variable "resource_group_name" {
  description = "Resource group name"
  type        = string
  default     = "rg-stock-pipeline"
}

variable "storage_account_name" {
  description = "Storage account name — must be globally unique, lowercase, 3-24 chars, no hyphens"
  type        = string
}

variable "databricks_workspace_name" {
  description = "Databricks workspace name"
  type        = string
  default     = "dbw-stock-pipeline"
}

variable "synapse_workspace_name" {
  description = "Synapse workspace name — must be globally unique"
  type        = string
}

variable "synapse_sql_admin" {
  description = "Synapse SQL admin username"
  type        = string
  default     = "sqladminuser"
}

variable "synapse_sql_password" {
  description = "Synapse SQL admin password"
  type        = string
  sensitive   = true
}