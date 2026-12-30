variable "environments" {
  description = "Approved Kubernetes environments"

  type = map(object({
    team        = string
    environment = string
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
}