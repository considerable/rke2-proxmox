# AWS identity for RKE2 monitoring

This Terraform root defines the AWS IAM OIDC provider, role, and read policy independently of the disposable Proxmox/RKE2 infrastructure. Once deployed, only the `monitoring/monitoring-aws-reader` Kubernetes service account can assume the role using a token with audience `sts.amazonaws.com`. The role can read the two configured Secrets Manager ARNs. It has no AWS access key. External Secrets Operator (ESO) will request a short-lived service account token and exchange it with AWS STS. The generated SecretStore uses that identity specifically for monitoring. [AWS OIDC trust](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html) · [ESO AWS authentication](https://external-secrets.io/latest/provider/aws-access/)

The Grafana and exporter records and values are already in [AWS Secrets Manager](../lab-secrets/README.md). The public OIDC issuer, IAM role, and External Secrets Operator integration have yet to be deployed. The live Helm bootstrap still uses Kubernetes Secrets.

## Prepare the issuer and identify the AWS secrets

Choose a dedicated, publicly reachable HTTPS URL on **off-host static hosting** you control. Restrict write access to that hosting because its public key set determines which tokens IAM trusts. On a rebuild, configure the issuer before the first server boot. For the running lab, plan and verify the control-plane change before restarting RKE2. Put these settings in an operator-managed drop-in under `/etc/rancher/rke2/config.yaml.d/` and preserve other API server arguments. [RKE2 server options](https://docs.rke2.io/reference/server_config) · [Kubernetes issuer discovery](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/#service-account-issuer-discovery)

```yaml
kube-apiserver-arg:
  - service-account-issuer=https://oidc.example.invalid/rke2-t410
  - service-account-jwks-uri=https://oidc.example.invalid/rke2-t410/openid/v1/jwks
```

After RKE2 starts, export its public documents from a trusted admin context. Publish them as JSON under the corresponding paths of your HTTPS issuer. Verify that the served discovery document reports your issuer URL and points to the published JWKS. Publish only these two public documents. Keep the signing keys and Kubernetes API private.

```sh
kubectl get --raw /.well-known/openid-configuration > openid-configuration.json
kubectl get --raw /openid/v1/jwks > jwks.json
```

Use the two existing records in the same commercial AWS account and region as this Terraform root:

- Proxmox secret value is the full exporter `pve.yml` as a text string. It contains the `default` module with `user`, `token_name`, `token_value`, and `verify_ssl: true`. Use the dedicated read-only `PVEAuditor` token.
- Grafana secret value is a JSON object with string keys `admin-user` and `admin-password`.

Get the complete ARNs from the lab-secrets Terraform output. Update or rotate values directly in AWS. Pass only the ARNs to the monitoring identity root. If both secrets use a customer-managed KMS key, supply its ARN and ensure its key policy permits the role to decrypt via Secrets Manager. The AWS-managed Secrets Manager key needs no optional KMS policy here.

## Apply and connect ESO

Copy `terraform.tfvars.example` to `terraform.tfvars` in this directory and supply your region, issuer URL, and two full secret ARNs. Use your normal AWS administrative session for Terraform. If the account already has the same issuer registered, import that IAM OIDC provider into this root first. Keep this root's Terraform state in a durable off-host backend or encrypted off-host backup. Keep it out of Git and separate from the VM state.

From the repository root:

```sh
terraform -chdir=terraform/monitoring-identity init
terraform -chdir=terraform/monitoring-identity plan -out=identity.tfplan
terraform -chdir=terraform/monitoring-identity apply identity.tfplan
terraform -chdir=terraform/monitoring-identity output -raw monitoring_secrets_yaml \
  > apps/monitoring/secrets/identity.yaml
```

Review and commit the generated YAML. It holds identifiers only. Install ESO on the new RKE2 cluster before syncing `gitops/monitoring-secrets.yaml`. Allow outbound HTTPS from ESO to AWS STS and Secrets Manager. Restrict access to create pods or service account tokens for `monitoring-aws-reader` to trusted principals. [ESO installation](https://external-secrets.io/latest/introduction/getting-started/)

```sh
helm upgrade --install external-secrets external-secrets \
  --repo https://charts.external-secrets.io --version 2.14.0 \
  --namespace external-secrets --create-namespace --wait --timeout 5m
```

Apply the monitoring-secrets Application in the verified RKE2 context, sync it in Argo CD, then wait for both Secrets to be available before syncing the exporter and Grafana.

```sh
kubectl -n monitoring wait --for=condition=Ready --timeout=120s \
  externalsecret/pve-exporter-credentials externalsecret/grafana-admin
```

On rebuild, reuse the same issuer URL and IAM state. Publish the new cluster's JWKS when its signing keys change, and allow time for cached keys to expire. Reinstall ESO and sync the same references. If Proxmox was also reinstalled and its API token no longer works, issue a replacement and update its AWS secret. ESO refreshes the Kubernetes Secret, then restart the exporter to reload the mounted file. Grafana's admin password is a bootstrap setting and an existing Grafana database requires its own password-change procedure.
