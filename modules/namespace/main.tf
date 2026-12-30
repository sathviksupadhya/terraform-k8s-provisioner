resource "kubernetes_namespace_v1" "this" {
  metadata {
    name = "${var.team}-${var.environment}"

    labels = {
      team        = var.team
      environment = var.environment
      managed-by  = "terraform"

      "pod-security.kubernetes.io/enforce"         = "restricted"
      "pod-security.kubernetes.io/enforce-version" = "latest"
    }
  }
}