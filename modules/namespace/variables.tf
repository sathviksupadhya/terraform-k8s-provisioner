variable "team" {
  description = "Name of the development team"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "cpu_millicores" {
  description = "Namespace CPU quota in millicores"
  type        = number
}

variable "memory_mib" {
  description = "Namespace memory quota in MiB"
  type        = number
}

variable "max_pods" {
  description = "Maximum number of non-terminal pods"
  type        = number
}