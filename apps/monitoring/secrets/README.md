# Monitoring secret references

The Grafana and exporter values are already in [AWS Secrets Manager](../../../terraform/lab-secrets/README.md). The live monitoring deployment still uses bootstrap Kubernetes Secrets. Once the public OIDC issuer and scoped IAM role are configured, generate `identity.yaml` here from the [Terraform identity output](../../../terraform/monitoring-identity/README.md). Commit the generated references after review. Keep the credential values in AWS.
