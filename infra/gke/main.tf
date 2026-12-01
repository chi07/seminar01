terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

locals {
  project = "seminar01-515622"
  region  = "asia-southeast1"
  zone    = "asia-southeast1-a"
  zones   = [local.zone, "asia-southeast1-b"]
  name    = "smarttools-seminar"
}

provider "google" {
  project = local.project
  region  = local.region
}

variable "nodes_per_zone" {
  type    = number
  default = 0
  validation {
    condition     = contains([0, 1], var.nodes_per_zone)
    error_message = "Choose 0 to pause or 1 to boot one worker per zone."
  }
}

variable "protect_cluster_from_deletion" {
  type    = bool
  default = true
}

resource "google_compute_network" "demo" {
  name                    = local.name
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "demo" {
  name                     = local.name
  region                   = local.region
  network                  = google_compute_network.demo.id
  ip_cidr_range            = "10.0.0.0/24"
  private_ip_google_access = true
  secondary_ip_range {
    range_name    = "pods"
    ip_cidr_range = "10.4.0.0/16"
  }
  secondary_ip_range {
    range_name    = "services"
    ip_cidr_range = "10.5.0.0/24"
  }
}

resource "google_compute_router" "demo" {
  name    = local.name
  region  = local.region
  network = google_compute_network.demo.id
}

resource "google_compute_router_nat" "demo" {
  name                               = local.name
  region                             = local.region
  router                             = google_compute_router.demo.name
  nat_ip_allocate_option             = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "LIST_OF_SUBNETWORKS"
  subnetwork {
    name                    = google_compute_subnetwork.demo.id
    source_ip_ranges_to_nat = ["ALL_IP_RANGES"]
  }
}

resource "google_service_account" "nodes" {
  account_id   = "smarttools-gke-nodes"
  display_name = "SmartTools seminar GKE nodes"
}

resource "google_project_iam_member" "node_role" {
  project = local.project
  role    = "roles/container.defaultNodeServiceAccount"
  member  = google_service_account.nodes.member
}

resource "google_artifact_registry_repository" "demo" {
  location      = local.region
  repository_id = local.name
  format        = "DOCKER"
  docker_config {
    immutable_tags = true
  }
}

resource "google_artifact_registry_repository_iam_member" "node_reader" {
  location   = local.region
  repository = google_artifact_registry_repository.demo.name
  role       = "roles/artifactregistry.reader"
  member     = google_service_account.nodes.member
}

resource "google_container_cluster" "demo" {
  name                     = local.name
  location                 = local.zone
  network                  = google_compute_network.demo.id
  subnetwork               = google_compute_subnetwork.demo.id
  remove_default_node_pool = true
  initial_node_count       = 1
  deletion_protection      = var.protect_cluster_from_deletion
  datapath_provider        = "ADVANCED_DATAPATH"
  networking_mode          = "VPC_NATIVE"

  node_config {
    machine_type    = "e2-standard-2"
    disk_size_gb    = 20
    disk_type       = "pd-balanced"
    service_account = google_service_account.nodes.email
    oauth_scopes    = ["https://www.googleapis.com/auth/cloud-platform"]
  }

  ip_allocation_policy {
    cluster_secondary_range_name  = "pods"
    services_secondary_range_name = "services"
  }
  private_cluster_config {
    enable_private_nodes = true
  }
  control_plane_endpoints_config {
    dns_endpoint_config {
      allow_external_traffic = true
    }
    ip_endpoints_config {
      enabled = false
    }
  }
  workload_identity_config {
    workload_pool = "${local.project}.svc.id.goog"
  }
  release_channel {
    channel = "REGULAR"
  }
  logging_config {
    enable_components = ["SYSTEM_COMPONENTS"]
  }
  monitoring_config {
    enable_components = ["SYSTEM_COMPONENTS"]
    managed_prometheus {
      enabled = false
    }
  }
  depends_on = [google_project_iam_member.node_role, google_compute_router_nat.demo]
}

resource "google_container_node_pool" "demo" {
  name           = "demo"
  cluster        = google_container_cluster.demo.name
  location       = local.zone
  node_locations = local.zones
  node_count     = var.nodes_per_zone

  node_config {
    machine_type    = "e2-standard-2"
    disk_size_gb    = 20
    disk_type       = "pd-balanced"
    service_account = google_service_account.nodes.email
    oauth_scopes    = ["https://www.googleapis.com/auth/cloud-platform"]
    workload_metadata_config {
      mode = "GKE_METADATA"
    }
  }
  management {
    auto_repair  = true
    auto_upgrade = true
  }
  upgrade_settings {
    max_surge       = 1
    max_unavailable = 0
  }
  depends_on = [google_artifact_registry_repository_iam_member.node_reader]
}

output "cluster_name" {
  value = google_container_cluster.demo.name
}

output "registry" {
  value = "${local.region}-docker.pkg.dev/${local.project}/${google_artifact_registry_repository.demo.repository_id}"
}

output "workers_requested" {
  value = var.nodes_per_zone * length(local.zones)
}
