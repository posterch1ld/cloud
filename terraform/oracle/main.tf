terraform {
  required_providers { oci = { source = "oracle/oci", version = "~> 6.0" } }
}
# Auth comes from ~/.oci/config or OCI_* / TF_VAR_* environment variables
provider "oci" { region = var.region }

variable "region"         { default = "us-ashburn-1" }
variable "compartment_id" { type = string }
variable "image"          { type = string }
variable "ssh_public_key" { type = string }

locals { rules = yamldecode(file("${path.module}/../../config/firewall.yaml")).rules }

data "oci_identity_availability_domains" "ads" { compartment_id = var.compartment_id }
data "oci_core_images" "ubuntu" {
  compartment_id           = var.compartment_id
  operating_system         = "Canonical Ubuntu"
  operating_system_version = "22.04"
  shape                    = "VM.Standard.E2.1.Micro"
  sort_by                  = "TIMECREATED"
  sort_order               = "DESC"
}

resource "oci_core_vcn" "vcn" {
  compartment_id = var.compartment_id
  cidr_blocks    = ["10.30.0.0/16"]
  display_name   = "hybrid-vcn"
}
resource "oci_core_internet_gateway" "igw" {
  compartment_id = var.compartment_id
  vcn_id         = oci_core_vcn.vcn.id
}
resource "oci_core_route_table" "rt" {
  compartment_id = var.compartment_id
  vcn_id         = oci_core_vcn.vcn.id
  route_rules {
    destination       = "0.0.0.0/0"
    network_entity_id = oci_core_internet_gateway.igw.id
  }
}

# Firewall generated from config/firewall.yaml (one ingress rule per source CIDR)
resource "oci_core_security_list" "sl" {
  compartment_id = var.compartment_id
  vcn_id         = oci_core_vcn.vcn.id
  egress_security_rules {
    destination = "0.0.0.0/0"
    protocol    = "all"
  }
  dynamic "ingress_security_rules" {
    for_each = flatten([for r in local.rules : [for s in r.sources : merge(r, { src = s })]])
    content {
      source   = ingress_security_rules.value.src
      protocol = lookup(ingress_security_rules.value, "protocol", "tcp") == "tcp" ? "6" : "17"
      dynamic "tcp_options" {
        for_each = lookup(ingress_security_rules.value, "protocol", "tcp") == "tcp" ? [1] : []
        content {
          min = ingress_security_rules.value.port
          max = ingress_security_rules.value.port
        }
      }
      dynamic "udp_options" {
        for_each = lookup(ingress_security_rules.value, "protocol", "tcp") == "udp" ? [1] : []
        content {
          min = ingress_security_rules.value.port
          max = ingress_security_rules.value.port
        }
      }
    }
  }
}

resource "oci_core_subnet" "subnet" {
  compartment_id    = var.compartment_id
  vcn_id            = oci_core_vcn.vcn.id
  cidr_block        = "10.30.1.0/24"
  route_table_id    = oci_core_route_table.rt.id
  security_list_ids = [oci_core_security_list.sl.id]
}

resource "oci_core_instance" "vm" {
  compartment_id      = var.compartment_id
  availability_domain = data.oci_identity_availability_domains.ads.availability_domains[0].name
  shape               = "VM.Standard.E2.1.Micro"
  create_vnic_details { subnet_id = oci_core_subnet.subnet.id }
  source_details {
    source_type = "image"
    source_id   = data.oci_core_images.ubuntu.images[0].id
  }
  metadata = {
    ssh_authorized_keys = var.ssh_public_key
    user_data           = base64encode(templatefile("${path.module}/../../scripts/cloud-init.sh.tpl", { image = var.image, cloud = "oracle-vm" }))
  }
}

output "oracle_url" { value = "http://${oci_core_instance.vm.public_ip}:8080" }
