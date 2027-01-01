output "instance_id" {
  description = "OCI compute instance OCID"
  value       = oci_core_instance.portfolio.id
}

output "public_ip" {
  description = "Public IP address for restricted SSH access"
  value       = oci_core_instance.portfolio.public_ip
}

output "private_ip" {
  description = "Private IP address of the Kubernetes server"
  value       = oci_core_instance.portfolio.private_ip
}

output "vcn_id" {
  description = "Portfolio VCN OCID"
  value       = oci_core_vcn.portfolio.id
}

output "subnet_id" {
  description = "Portfolio subnet OCID"
  value       = oci_core_subnet.portfolio.id
}