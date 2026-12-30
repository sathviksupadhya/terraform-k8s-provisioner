resource "kubernetes_namespace_v1" "payments" {
  metadata {
    name = "payments-dev"

    labels = {
      team        = "payments"
      environment = "dev"
      managed-by  = "terraform"
    }
  }
}