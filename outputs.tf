output "namespaces" {
  description = "Provisioned team namespaces"

  value = {
    for team, namespace in module.namespace :
    team => namespace.namespace_name
  }
}