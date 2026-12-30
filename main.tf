module "namespace" {
  source = "./modules/namespace"

  for_each = var.environments

  team        = each.value.team
  environment = each.value.environment
}