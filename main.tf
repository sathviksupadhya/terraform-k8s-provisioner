module "namespace" {
  source = "./modules/namespace"

  for_each = var.teams

  team        = each.key
  environment = each.value.environment
}