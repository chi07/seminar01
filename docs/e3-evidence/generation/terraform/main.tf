terraform {
  required_version = ">= 1.6, < 2.0"

  backend "local" {}
}

variable "service_name" {
  type    = string
  default = "smarttools"
}

resource "terraform_data" "release" {
  input = var.service_name
}

output "service_name" {
  value = terraform_data.release.output
}
