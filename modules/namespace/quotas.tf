resource "kubernetes_resource_quota_v1" "this" {
  metadata {
    name      = "namespace-quota"
    namespace = kubernetes_namespace_v1.this.metadata[0].name
  }

  spec {
    hard = {
      "requests.cpu"    = "${var.cpu_millicores}m"
      "requests.memory" = "${var.memory_mib}Mi"
      "limits.cpu"      = "${var.cpu_millicores}m"
      "limits.memory"   = "${var.memory_mib}Mi"
      "pods"            = tostring(var.max_pods)
    }
  }
}