output "namespaces" {
  description = "Provisioned Kubernetes environments"

  value = {
    for name, namespace in module.namespace :
    name => namespace.namespace_name
  }
}