# T410 secret records

Terraform created the six Secrets Manager records in `us-west-2`. The AWS CLI uploaded each value and verified its `AWSCURRENT` version by readback. This root has no secret-version resources, so the plan and state hold record metadata and ARNs.

| Secret name suffix | SecretString format |
| --- | --- |
| `tutorial-ingress-tls` | JSON with `certificate_pem` and `private_key_pem` |
| `wifi` | JSON with `ssid` and `password` |
| `idrac` | JSON with `username` and `password` |
| `grafana` | JSON with `admin-user` and `admin-password` |
| `argocd` | JSON with `username` and `password` |
| `pve-exporter` | Exporter `pve.yml` as text |

The Wi-Fi playbook retrieves the Wi-Fi record on the control machine and writes a root-readable derived WPA key on Proxmox.

Each full name starts with `rke2-proxmox/t410/`. From the project root, initialize Terraform with an absolute path to the existing private state file on the Mac. Reuse that state path for subsequent runs. Preserve it off-host, since the AWS records outlive a lab reinstall.

```sh
terraform -chdir=terraform/lab-secrets init -backend-config="path=/absolute/path/to/private/terraform.tfstate"
terraform -chdir=terraform/lab-secrets plan
terraform -chdir=terraform/lab-secrets output -json secret_arns
```

When rotating a value, prepare its payload in a private file or pipe it on standard input. Use an AWS identity with write access to the chosen record. Supplying the payload as a file reference keeps the value out of the command arguments.

```sh
aws secretsmanager put-secret-value --region us-west-2 \
  --secret-id rke2-proxmox/t410/SECRET_SUFFIX --secret-string file:///path/to/private/payload
```

The [monitoring identity root](../monitoring-identity/README.md) can use the Grafana and exporter ARNs from this root. Until that identity and External Secrets Operator are configured, Grafana and the exporter continue to use their existing Kubernetes Secrets. The Argo CD entry stores the current bootstrap credential. Both power playbooks fetch the iDRAC login via the AWS CLI. The live shutdown and cold-start cycle verified that lookup and IPMI over LAN end to end. Use an identity with read access to only the iDRAC record for routine operations.

The tutorial ingress Ansible bootstrap stores or reads the dedicated certificate value via AWS CLI and copies it to a Kubernetes TLS Secret. Terraform holds only the record metadata. Certificate expiry/renewal is manual; see [the ingress runbook](../../apps/tutorials/ingress/README.md).
