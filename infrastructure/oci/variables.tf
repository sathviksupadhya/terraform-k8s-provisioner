variable "region" {
  description = "OCI home region"
  type        = string
  default     = "ap-hyderabad-1"
}

variable "compartment_id" {
  description = "Portfolio compartment OCID"
  type        = string
}

variable "vcn_cidr" {
  description = "VCN address range"
  type        = string
  default     = "10.0.0.0/16"
}

variable "subnet_cidr" {
  description = "Subnet address range"
  type        = string
  default     = "10.0.1.0/24"
}

variable "ssh_public_key" {
  description = "Public key for instance SSH access"
  type        = string
}

variable "image_id" {
  description = "Ubuntu ARM64 platform image OCID"
  type        = string
}

variable "availability_domain" {
  description = "Availability domain for the compute instance"
  type        = string
}

variable "ssh_allowed_cidr" {
  description = "Approved IPv4 address for SSH access in CIDR format"
  type        = string

  validation {
    condition = (
      can(cidrnetmask(var.ssh_allowed_cidr)) &&
      can(regex("/32$", var.ssh_allowed_cidr))
    )
    error_message = "SSH access must be restricted to a single IPv4 address (/32)."
  }
}