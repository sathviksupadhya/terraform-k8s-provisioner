resource "kubernetes_limit_range_v1" "this" {
  metadata {
    name      = "container-limits"
    namespace = kubernetes_namespace_v1.this.metadata[0].name
  }

  spec {
    limit {
      type = "Container"

      default_request = {
        cpu    = "100m"
        memory = "128Mi"
      }

      default = {
        cpu    = "500m"
        memory = "256Mi"
      }
    }
  }
}