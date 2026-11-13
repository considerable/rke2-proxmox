terraform {
  required_version = ">= 1.6, < 2.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.66.0"
    }
  }

  backend "local" {}
}

provider "aws" {
  region = "us-west-2"
}

locals {
  secret_descriptions = {
    "tutorial-ingress-tls" = "T410 Traefik tutorial HTTPS certificate and private key"
    "wifi"                 = "T410 backup Wi-Fi network credential"
    "idrac"                = "T410 iDRAC shutdown credential"
    "grafana"              = "T410 Grafana administrator bootstrap credential"
    "argocd"               = "T410 Argo CD administrator bootstrap credential"
    "pve-exporter"         = "T410 Proxmox exporter configuration and read-only token"
  }
}

resource "aws_secretsmanager_secret" "lab" {
  for_each = local.secret_descriptions

  name                    = "rke2-proxmox/t410/${each.key}"
  description             = each.value
  recovery_window_in_days = 30

  tags = {
    Project   = "rke2-proxmox"
    Lab       = "t410"
    ManagedBy = "terraform"
  }

  lifecycle {
    prevent_destroy = true
  }
}

output "secret_arns" {
  description = "Lab secret identifiers for narrowly scoped IAM policies and consumers."
  value       = { for name, secret in aws_secretsmanager_secret.lab : name => secret.arn }
}
