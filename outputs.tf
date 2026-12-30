output "namespace_name" {
  description = "Name of the provisioned namespace"
  value       = kubernetes_namespace_v1.payments.metadata[0].name
}