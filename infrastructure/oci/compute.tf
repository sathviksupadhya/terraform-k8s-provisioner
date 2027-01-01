resource "oci_core_instance" "portfolio" {
  compartment_id      = var.compartment_id
  availability_domain = var.availability_domain
  display_name        = "portfolio-k8s"
  shape               = "VM.Standard.A1.Flex"

  shape_config {
    ocpus         = 2
    memory_in_gbs = 12
  }

  source_details {
    source_type             = "image"
    source_id               = var.image_id
    boot_volume_size_in_gbs = 50
    boot_volume_vpus_per_gb = 10
  }

  create_vnic_details {
    subnet_id        = oci_core_subnet.portfolio.id
    assign_public_ip = true
    hostname_label   = "portfolio-k8s"
  }

  metadata = {
    ssh_authorized_keys = trimspace(var.ssh_public_key)
  }

  preserve_boot_volume = false

  freeform_tags = {
    project    = "devops-portfolio"
    managed-by = "terraform"
  }
}