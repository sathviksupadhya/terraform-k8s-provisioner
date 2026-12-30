module "namespace" {
  source = "./modules/namespace"

  for_each = var.environments

  team           = each.value.team
  environment    = each.value.environment
  cpu_millicores = each.value.cpu_millicores
  memory_mib     = each.value.memory_mib
  max_pods       = each.value.max_pods
}