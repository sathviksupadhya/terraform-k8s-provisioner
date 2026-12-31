terraform {
  backend "oci" {
    bucket    = "terraform-state"
    region    = "ap-hyderabad-1"
    key       = "project-01/infrastructure/terraform.tfstate"
    auth      = "InstancePrincipal"
  }
}