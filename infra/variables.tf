variable "location" {
  type    = string
  default = "swedencentral"
}

variable "sql_admin_password" {
  type      = string
  sensitive = true
  validation {
    condition     = length(var.sql_admin_password) >= 16
    error_message = "Use a unique SQL password of at least 16 characters, with upper/lowercase, numbers and symbols."
  }
}

variable "openai_chat_model" {
  type        = string
  description = "The working model ID from your LOCAL configuration (not an API key)."
  validation {
    condition     = length(trimspace(var.openai_chat_model)) > 0
    error_message = "Specify a chat model available to your OpenAI API account."
  }
}

variable "pinecone_index_name" {
  type    = string
  default = "langgraph-research-agent"
}

variable "deploy_app" {
  type    = bool
  default = false
}

variable "image_tag" {
  type    = string
  default = "v1"
}

variable "min_replicas" {
  type    = number
  default = 1
  validation {
    condition     = contains([0, 1], var.min_replicas)
    error_message = "Use 0 or 1."
  }
}

variable "sql_allowed_ips" {
  type        = set(string)
  default     = []
  description = "Container App outbound IPv4 addresses. Populated after the app exists."
  validation {
    condition     = alltrue([for ip in var.sql_allowed_ips : can(cidrnetmask("${ip}/32")) && ip != "0.0.0.0"])
    error_message = "Supply individual IPv4 addresses; 0.0.0.0 is not allowed."
  }
}
