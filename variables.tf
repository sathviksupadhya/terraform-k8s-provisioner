variable "environments" {
  description = "Approved Kubernetes environments"

  type = map(object({
    team           = string
    environment    = string
    cpu_millicores = number
    memory_mib     = number
    max_pods       = number
  }))

  validation {
    condition = alltrue([
      for name, config in var.environments :
      name == "${config.team}-${config.environment}"
    ])

    error_message = "Environment keys must follow the team-environment naming convention."
  }

  validation {
    condition = alltrue([
      for name in keys(var.environments) :
      length(name) <= 63 &&
      can(regex("^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", name))
    ])

    error_message = "Environment names must be valid Kubernetes namespace names."
  }

  validation {
    condition = alltrue([
      for config in values(var.environments) :
      config.cpu_millicores >= 500 &&
      config.memory_mib >= 256 &&
      config.max_pods >= 1 &&
      floor(config.cpu_millicores) == config.cpu_millicores &&
      floor(config.memory_mib) == config.memory_mib &&
      floor(config.max_pods) == config.max_pods
    ])

    error_message = "Resource quotas must be whole numbers with at least 500m CPU, 256Mi memory and one pod."
  }
}