# T410 monitoring through GitOps

The T410 runs Proxmox VE 7.4. Native Proxmox commands create the VMs and Ansible configures RKE2. The intended steady state uses GitHub and Argo CD to reconcile the exporter and the monitoring chart. CI renders changes without access to the cluster or Proxmox.

## Verified bootstrap

The live cluster was bootstrapped directly using Argo CD chart `10.16.0` and kube-prometheus-stack chart `89.2.0`. The bootstrap Helm release is named `monitoring`. The **Dell T410 / Proxmox** dashboard reports node and guest status, CPU and memory use, and Proxmox datastore use. Grafana and the exporter use bootstrap Kubernetes Secrets. Their values and the Argo CD bootstrap login are also stored in AWS Secrets Manager. Private bootstrap files still exist on the operator Mac. The GitOps Applications use placeholder Git URLs. No monitoring Applications or External Secrets Operator release are deployed. The tutorial Applications are separate.

| App | Access | Service |
| --- | --- | --- |
| Argo CD | Direct LAN: `https://192.168.12.135/argocd/` | Traefik → `argocd/argocd-server:80` |
| Grafana T410 dashboard | `http://127.0.0.1:13000/d/t410-proxmox` | `monitoring/monitoring-grafana:80` |

The Grafana forward requires a running `kubectl port-forward` process and a private kubeconfig. Argo CD now uses [direct Traefik HTTPS access](../argocd/README.md), with the shared self-signed certificate and no browser tunnel. Prometheus storage and Grafana state are ephemeral in the bootstrap.

## Prepare the repository and RKE2

1. Put this folder in a Git repository reachable by Argo CD. Replace `https://git.example.invalid/owner/rke2-proxmox.git` in the Application manifests under `gitops/` with that URL. Adjust their Git revisions if your default branch differs from `main`.
2. Replace both instances of `pve.example.invalid` in [values.yaml](values.yaml) with the Proxmox API hostname, without a scheme or port. It must resolve from RKE2, match the API certificate, and be reachable on TCP 8006.
3. After VM provisioning and Ansible bring up the lab, install Argo CD in the **new RKE2 cluster** and configure read access to the Git repository if private. The retired k3s cluster is historical. The monitoring chart creates cluster-scoped resources, including CRDs, so use an Argo CD project authorized for those resources. The examples use the built-in `default` project for the lab.
4. Run `sh ci/validate-gitops.sh` locally and as a pull-request check on your Git host. It needs Helm, kubectl, and chart repository access, with no lab credentials. It renders the exporter and the pinned monitoring chart. The Terraform IAM root and Ansible guest playbook can be validated separately. Check the chart's Kubernetes version requirement against your RKE2 release before syncing.

## Bootstrap and sync

Confirm `kubectl config current-context` points to the new RKE2 lab. Push the reviewed files to Git.

Follow the [Terraform AWS identity runbook](../../terraform/monitoring-identity/README.md) to create the IAM role, install External Secrets Operator, and generate the GitOps references. Use the existing Grafana and exporter ARNs from the [lab secrets Terraform root](../../terraform/lab-secrets/README.md). For a privilege-separated Proxmox token, grant the required read-only permission to the token as well as its user.

After committing and pushing the generated references, register the monitoring-secrets Application in Argo CD.

```sh
kubectl apply -f gitops/monitoring-secrets.yaml
```

Manually sync **monitoring-secrets** and wait for ESO to populate both Kubernetes Secrets before registering the monitoring applications.

```sh
kubectl -n monitoring wait --for=condition=Ready --timeout=120s \
  externalsecret/pve-exporter-credentials externalsecret/grafana-admin
kubectl apply -f gitops/pve-exporter.yaml
kubectl apply -f gitops/monitoring-stack.yaml
```

The T410 exporter Application uses the [7.4 overlay](overlays/t410-pve7). Copy the public `/etc/pve/pve-root-ca.pem` file from the authenticated Proxmox host, then populate the CA ConfigMap before syncing. This overlay uses exporter 3.4.7 for compatibility with the legacy certificate and retains TLS verification.

```sh
kubectl -n monitoring create configmap pve-api-ca --from-file=ca.crt=pve-root-ca.pem \
  --dry-run=client -o yaml | kubectl apply -f -
```

Before syncing to a cluster with the direct Helm bootstrap, plan the handoff of the existing monitoring release. It already owns chart resources, including cluster-scoped definitions. After rotating the token, restart the exporter Deployment so the mounted configuration is reread.

Manually sync **pve-exporter** first, then **monitoring-stack**. Once the Helm handoff and initial sync are complete, Argo CD becomes the deployment owner. Subsequent changes go through Git and an Argo CD sync. Enable automated sync per Application once the manual rollout succeeds. [Argo CD Helm and Git values](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) · [Exporter authentication and TLS](https://github.com/prometheus-pve/prometheus-pve-exporter#authentication)

## Verify and tune

The commands below use the live Helm release. After the GitOps handoff, check the Grafana Service name before forwarding.

```sh
kubectl -n monitoring rollout status deployment/pve-exporter --timeout=120s
kubectl -n monitoring get svc
kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80
```

Open Grafana at `http://127.0.0.1:3000`. Use the configured administrator credentials. In Explore, query `up{job="proxmox"}` for `1`, then query `pve_up{job="proxmox"}` for the host and the three guests. Open **Dell T410 / Proxmox**, provisioned from [the dashboard ConfigMap](dashboards/t410.yaml).

The chart starts with one Prometheus replica, a 60-second Proxmox scrape, and short retention. It omits Alertmanager, default dashboard provisioning, and the guest Kubernetes scrape stack. Storage is ephemeral initially. Add persistent storage via the chart values after choosing an RKE2 StorageClass. Host-side Node Exporter with NUMA metrics can be added separately if needed.

The shared [Traefik endpoint](../tutorials/ingress/README.md) serves tutorials and Argo CD. Grafana keeps its existing access method; it has not yet been migrated to a direct LAN route.
