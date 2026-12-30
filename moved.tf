moved {
  from = kubernetes_namespace_v1.payments
  to   = module.namespace["payments"].kubernetes_namespace_v1.this
}