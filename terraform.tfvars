environments = {
  payments-dev = {
    team           = "payments"
    environment    = "dev"
    cpu_millicores = 2000
    memory_mib     = 2048
    max_pods       = 10
  }

  payments-qa = {
    team           = "payments"
    environment    = "qa"
    cpu_millicores = 1000
    memory_mib     = 1024
    max_pods       = 5
  }
}