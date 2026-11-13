# Headlamp cluster overview

Headlamp shows RKE2 nodes, namespaces, workloads, logs, events, storage, and current node and pod metrics when the metrics API is available. The chart is pinned to 0.46.0 and runs as a single replica in `headlamp`. The chart's default administrator binding is disabled. Login uses an expiring token for the dedicated read-only `headlamp-viewer` account.

Argo CD owns the chart and viewer RBAC through [the project and Application](../../gitops/headlamp.yaml). The separate `t410-headlamp` project accepts the official chart repository and this private Git repository. It uses a project-scoped read-only repository credential.

## Bootstrap with Ansible

Set an explicit kubeconfig for the T410. Pass the existing read-only GitHub deploy key file when registering the repository for the first time. The key stays outside Git.

```sh
export KUBECONFIG=/path/to/private/lab-kubeconfig
ansible-playbook -i localhost, ansible/headlamp.yml \
  -e headlamp_repo_key_file=/path/to/private/read-only-deploy-key
```

Ansible registers the private repository and applies the Argo CD project and Application, then waits for sync and health. Argo CD performs the installation and reconciles later Git changes. Once repository access exists, the key-file argument can be omitted. Check mode verifies the target API address and skips deployment.

## Open the dashboard

The live Argo CD Application is Synced and Healthy. The direct HTTPS URL returned 200, and a real viewer token read all three nodes and their metrics while Secret listing and workload mutation were denied.

The direct LAN address is `https://192.168.12.135:9443/`. With Ethernet available, `https://192.168.12.168:9443/` also reaches the same dashboard. Ansible configures Proxmox's native systemd socket proxy to forward TCP 9443 to the Headlamp TLS NodePort. TLS terminates in the dedicated nginx sidecar beside Headlamp. The certificate is self-signed, so the browser may ask you to trust it on first use.

Apply the LAN listener with a private inventory targeting the reachable Proxmox address and its verified SSH host key:

```sh
ansible-playbook -i /path/to/private-network-inventory.ini ansible/headlamp-lan.yml
```

An optional Mac-only forward also remains available:

```sh
kubectl -n headlamp port-forward --address 127.0.0.1 svc/headlamp 14466:80
```

Open `http://127.0.0.1:14466/`. On the Mac, copy a temporary login token to the clipboard with:

```sh
ansible-playbook -i localhost, ansible/headlamp-login.yml
```

Paste the token into Headlamp. It is requested for eight hours and can be renewed with the same command. The token is kept out of Ansible output and Git. Kubernetes permissions allow viewing resources and logs, with no Secret access or workload changes.

For a cluster operation, use the appropriate Ansible, Terraform, or GitOps workflow. Live metrics provide a current view, while Grafana and Prometheus hold the available time-series history. [Headlamp installation and authentication](https://headlamp.dev/docs/latest/installation/)

## Deploy while Ethernet is unavailable

Open a private SSH tunnel through the verified Wi-Fi address to VM 201, for example local TCP 16443 to `192.168.12.221:6443`. Use a private kubeconfig copy whose server is `https://127.0.0.1:16443` and whose `tls-server-name` remains `192.168.12.221`, preserving the cluster CA and client identity. Pass `-e expected_lab_api=https://127.0.0.1:16443` to the bootstrap and login playbooks. The direct LAN dashboard continues to operate independently of that deployment tunnel.

The certificate and private key are generated beside the private kubeconfig under `headlamp-tls/`. Keep that directory outside Git. To rotate the certificate, regenerate that pair, reapply the bootstrap, and restart the Headlamp Deployment to load it. The Wi-Fi address is a DHCP lease; reserve it or update the certificate names and management inventory when it changes.

After changing `access/nginx.conf`, restart the Headlamp Deployment to reload nginx.

The [tutorial Traefik ingress](../tutorials/ingress/README.md) applies to the tutorial collection only. This dashboard keeps the access method described above; it has not been migrated to that ingress.
