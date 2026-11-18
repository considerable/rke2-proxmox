# Terraform and the off-host AWS boundary

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    Config[Terraform configuration] --> Plan[Review metadata plan]
    Plan --> Records[AWS secret records]
    CLI[AWS CLI: secret values] --> Records
    Records --> Ansible[Ansible runtime lookup]
    Ansible --> Lab[T410 services]
```

## 01 / Identify what Terraform owns

The live terraform/lab-secrets root manages six Secrets Manager records in us-west-2. Ansible and AWS CLI consumers read values at runtime. The AWS CLI uploaded each value separately, so Terraform state holds record metadata and ARNs.

```bash
terraform -chdir=terraform/lab-secrets fmt -check
terraform -chdir=terraform/lab-secrets output -json secret_arns
```

## 02 / Read the plan before applying

Initialize with the existing private state path. A fresh state file does not know about the six existing records. Review the plan before applying. The records have a 30-day recovery window and a prevent_destroy lifecycle guard.

```bash
terraform -chdir=terraform/lab-secrets init -backend-config="path=/path/to/private/terraform.tfstate"
terraform -chdir=terraform/lab-secrets plan
```

## 03 / Separate identities and secret values

The six suffixes are idrac, grafana, argocd, pve-exporter, wifi, and tutorial-ingress-tls. The last stores the Traefik tutorial certificate and private key, with a runtime Kubernetes Secret copy. The power playbooks already retrieve the iDRAC entry. The separate monitoring IAM root defines a scoped OIDC role for two monitoring secrets. The cluster still uses bootstrap Kubernetes Secrets until that IAM and External Secrets Operator integration is deployed.

```bash
aws secretsmanager describe-secret --region us-west-2 --secret-id rke2-proxmox/t410/idrac --query Name
```

## 04 / Respect the Proxmox provider boundary

The BPG provider excludes Proxmox VE 7.x. This T410 currently uses native qm for guest provisioning. A future provider migration needs a supported host version, a plan for the existing VM IDs, and proof that CPU affinity and host NUMA policy survive changes.

```bash
pveversion
qm config 201
```

## Flash-card practice

<div class="flashcards" data-topic="terraform" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/terraform)
