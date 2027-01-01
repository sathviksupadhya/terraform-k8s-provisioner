resource "oci_core_security_list" "portfolio" {
  compartment_id = var.compartment_id
  vcn_id         = oci_core_vcn.portfolio.id
  display_name   = "portfolio-security-list"

  ingress_security_rules {
    protocol    = "6"
    source      = var.ssh_allowed_cidr
    source_type = "CIDR_BLOCK"
    stateless   = false
    description = "SSH from approved source"

    tcp_options {
      min = 22
      max = 22
    }
  }

  ingress_security_rules {
    protocol    = "1"
    source      = "0.0.0.0/0"
    source_type = "CIDR_BLOCK"
    stateless   = false
    description = "IPv4 path MTU discovery"

    icmp_options {
      type = 3
      code = 4
    }
  }

  egress_security_rules {
    protocol         = "all"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"
    stateless        = false
    description      = "Allow outbound connectivity"
  }
}