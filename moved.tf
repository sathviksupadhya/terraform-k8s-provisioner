moved {
  from = kubernetes_namespace_v1.payments
  to   = module.namespace["payments-dev"].kubernetes_namespace_v1.this
}