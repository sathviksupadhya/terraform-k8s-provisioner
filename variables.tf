variable "teams" {
  description = "Development teams and their environments"

  type = map(object({
    environment = string
  }))
}