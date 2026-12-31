resource "oci_core_vcn" "portfolio" {
  compartment_id = var.compartment_id
  display_name   = "portfolio-vcn"
  cidr_blocks    = [var.vcn_cidr]
  dns_label      = "portfolio"
}

resource "oci_core_internet_gateway" "portfolio" {
  compartment_id = var.compartment_id
  vcn_id         = oci_core_vcn.portfolio.id
  display_name   = "portfolio-igw"
  enabled        = true
}

resource "oci_core_route_table" "portfolio" {
  compartment_id = var.compartment_id
  vcn_id         = oci_core_vcn.portfolio.id
  display_name   = "portfolio-route-table"

  route_rules {
    destination       = "0.0.0.0/0"
    destination_type  = "CIDR_BLOCK"
    network_entity_id = oci_core_internet_gateway.portfolio.id
  }
}

resource "oci_core_subnet" "portfolio" {
  compartment_id             = var.compartment_id
  vcn_id                     = oci_core_vcn.portfolio.id
  cidr_block                 = var.subnet_cidr
  display_name               = "portfolio-subnet"
  dns_label                  = "k8s"
  route_table_id             = oci_core_route_table.portfolio.id
  security_list_ids          = [oci_core_security_list.portfolio.id]
  prohibit_public_ip_on_vnic = false
}