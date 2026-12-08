terraform {
  required_providers { google = { source = "hashicorp/google", version = "~> 5.0" } }
}
provider "google" {
  project = var.project
  region  = var.region
  zone    = var.zone
}

variable "project" { type = string }
variable "region"  { default = "us-central1" }
variable "zone"    { default = "us-central1-a" }
variable "image"   { type = string }

locals { rules = yamldecode(file("${path.module}/../../config/firewall.yaml")).rules }

resource "google_compute_firewall" "rule" {
  for_each      = { for r in local.rules : r.name => r }
  name          = "hybrid-${each.key}"
  network       = "default"
  source_ranges = each.value.sources
  target_tags   = ["hybrid-app"]
  allow {
    protocol = lookup(each.value, "protocol", "tcp")
    ports    = [tostring(each.value.port)]
  }
}

resource "google_compute_instance" "vm" {
  name         = "hybrid-app"
  machine_type = "e2-micro"
  tags         = ["hybrid-app"]
  boot_disk {
    initialize_params { image = "ubuntu-os-cloud/ubuntu-2404-lts-amd64" }
  }
  network_interface {
    network = "default"
    access_config {}
  }
  metadata_startup_script = templatefile("${path.module}/../../scripts/cloud-init.sh.tpl", { image = var.image, cloud = "gcp-vm" })
}

output "gcp_url" { value = "http://${google_compute_instance.vm.network_interface[0].access_config[0].nat_ip}:8080" }
