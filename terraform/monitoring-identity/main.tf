locals {
  audience        = "sts.amazonaws.com"
  issuer_hostpath = trimprefix(var.oidc_issuer_url, "https://")
  namespace       = "monitoring"
  service_account = "monitoring-aws-reader"
  secret_arns     = [var.pve_secret_arn, var.grafana_secret_arn]
}

resource "aws_iam_openid_connect_provider" "rke2" {
  url            = var.oidc_issuer_url
  client_id_list = [local.audience]
}

resource "aws_iam_role" "monitoring" {
  name        = var.role_name
  description = "Read the RKE2 monitoring credentials using a dedicated Kubernetes service account"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = aws_iam_openid_connect_provider.rke2.arn }
      Condition = {
        StringEquals = {
          "${local.issuer_hostpath}:aud" = local.audience
          "${local.issuer_hostpath}:sub" = "system:serviceaccount:${local.namespace}:${local.service_account}"
        }
      }
    }]
  })
}

resource "aws_iam_role_policy" "read_monitoring_secrets" {
  name = "ReadMonitoringSecrets"
  role = aws_iam_role.monitoring.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = concat([{
      Effect   = "Allow"
      Action   = ["secretsmanager:GetSecretValue", "secretsmanager:DescribeSecret"]
      Resource = local.secret_arns
      }], var.kms_key_arn == null ? [] : [{
      Effect   = "Allow"
      Action   = ["kms:Decrypt"]
      Resource = [var.kms_key_arn]
      Condition = {
        StringEquals = {
          "kms:ViaService"                  = "secretsmanager.${var.aws_region}.amazonaws.com"
          "kms:EncryptionContext:SecretARN" = local.secret_arns
        }
      }
    }])
  })

  lifecycle {
    precondition {
      condition = alltrue([
        for arn in local.secret_arns : startswith(arn, "arn:aws:secretsmanager:${var.aws_region}:")
      ]) && var.pve_secret_arn != var.grafana_secret_arn
      error_message = "Provide two distinct secret ARNs from aws_region."
    }
    precondition {
      condition     = var.kms_key_arn == null ? true : startswith(var.kms_key_arn, "arn:aws:kms:${var.aws_region}:")
      error_message = "The optional KMS key must be in aws_region."
    }
  }
}

output "role_arn" {
  description = "IAM role assumed by the monitoring service account."
  value       = aws_iam_role.monitoring.arn
}

output "monitoring_secrets_yaml" {
  description = "GitOps resources containing only role and secret references."
  value = templatefile("${path.module}/monitoring-secrets.yaml.tftpl", {
    namespace       = local.namespace
    service_account = local.service_account
    role_arn        = aws_iam_role.monitoring.arn
    aws_region      = var.aws_region
    pve_secret_arn  = var.pve_secret_arn
    grafana_arn     = var.grafana_secret_arn
  })
}
