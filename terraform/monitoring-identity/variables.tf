variable "aws_region" {
  type        = string
  description = "Commercial AWS region containing both Secrets Manager secrets."
}

variable "oidc_issuer_url" {
  type        = string
  description = "Public HTTPS service-account issuer dedicated to this RKE2 lab, without trailing slash."
  validation {
    condition     = can(regex("^https://[a-zA-Z0-9.-]+(/[a-zA-Z0-9._/-]*[a-zA-Z0-9._-])?$", var.oidc_issuer_url))
    error_message = "Use a dedicated HTTPS issuer URL without a port, query, fragment, or trailing slash."
  }
}

variable "role_name" {
  type        = string
  description = "Unique IAM role name in the AWS account."
  default     = "rke2-t410-monitoring-external-secrets"
}

variable "pve_secret_arn" {
  type        = string
  description = "Exact ARN of the Secrets Manager secret whose value is the complete pve.yml."
  validation {
    condition     = can(regex("^arn:aws:secretsmanager:[a-z0-9-]+:[0-9]{12}:secret:[A-Za-z0-9/_+=.@-]+-[A-Za-z0-9]{6}$", var.pve_secret_arn))
    error_message = "Provide the full Proxmox secret ARN including its six-character suffix."
  }
}

variable "grafana_secret_arn" {
  type        = string
  description = "Exact ARN of the JSON Secrets Manager secret with admin-user and admin-password."
  validation {
    condition     = can(regex("^arn:aws:secretsmanager:[a-z0-9-]+:[0-9]{12}:secret:[A-Za-z0-9/_+=.@-]+-[A-Za-z0-9]{6}$", var.grafana_secret_arn))
    error_message = "Provide the full Grafana secret ARN including its six-character suffix."
  }
}

variable "kms_key_arn" {
  type        = string
  description = "Optional customer-managed key used by the two secrets. Leave unset for aws/secretsmanager."
  default     = null
  validation {
    condition     = var.kms_key_arn == null ? true : can(regex("^arn:aws:kms:[a-z0-9-]+:[0-9]{12}:key/[A-Za-z0-9-]+$", var.kms_key_arn))
    error_message = "Provide an exact KMS key ARN."
  }
}
