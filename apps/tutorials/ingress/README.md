# Tutorial HTTPS ingress

Traefik owns HTTPS termination and HTTP routing. Portal nginx serves only static UI files; BusyBox topic pods serve card JSON and raw Markdown. Zensical builds the lesson HTML served by nginx. The browser uses one HTTPS origin for everything.

```mermaid
flowchart LR
    browser[Browser] -->|HTTPS port 443| pve[Proxmox native TCP proxy]
    pve -->|Encrypted TCP to VM 201 port 443| traefik[Traefik in RKE2: TLS termination]
    traefik -->|HTTP / and static assets| portal[Portal nginx: HTML / CSS / JS / catalog]
    traefik -->|"/api/bamboo → /cards.json"| bamboo[Bamboo Service → BusyBox topic pod]
    traefik -->|"/api/ansible → /cards.json"| ansible[Ansible Service → BusyBox topic pod]
    traefik -->|Same mapping for every catalog topic| others[Other topic Services]
    aws[AWS Secrets Manager] -->|Ansible bootstrap| secret[Kubernetes TLS Secret]
    secret --> traefik
```

Use **https://192.168.12.135/** on the Wi-Fi management address, or **https://192.168.12.168/** when Ethernet is reachable. `https://pve.lan/` works when local DNS resolves it to a reachable management address. Proxmox management stays on `:8006`; Headlamp's existing dedicated access stays on `:9443`. The shared endpoint also exposes [Argo CD at /argocd/](../../argocd/README.md). Other dashboards retain their separate access paths; the Traefik admin API is not exposed.

The certificate is self-signed, valid for one year, and covers both management IPs, `pve.lan` and `tutorials.t410.lan`. Browsers initially require explicit trust. Ansible saves its public certificate beside the private kubeconfig for `curl --cacert`. Terraform manages the AWS record `rke2-proxmox/t410/tutorial-ingress-tls`; the AWS CLI stores/retrieves `certificate_pem` and `private_key_pem`. Ansible copies these into `tutorials/tutorial-ingress-tls` with secret output suppressed and removes temporary keys. No private key goes into Git, Proxmox, or Terraform state. The in-cluster Secret is a runtime copy, not the durable source.

`TLSStore/default` selects this certificate when clients use an IP without SNI. This default store affects every Traefik entry point, regardless of namespace. Only one default store should exist. Future ingress apps must account for it or use explicit hostname certificates. Certificate renewal/rotation is manual: update the AWS value and rerun bootstrap; there is no cert-manager or automatic renewal in this configuration.

## Responsibilities and routing

- RKE2 owns its existing `rke2-traefik` Helm installation and host ports 80/443; this project does not install another controller.
- Argo `tutorial-ingress` owns these routing objects in namespace `tutorials`.
- A root Prefix Ingress selects portal nginx. Exact `/api/<catalog-id>` rules select the corresponding topic Service, with Traefik `replacePath` rewriting the request to `/cards.json`. Additional exact `/source/<topic>` routes rewrite to `/tutorial.md`.
- Unknown topics and extra path suffixes return 404. The portal has no upstream proxy or DNS map.
- HTTP redirects to HTTPS. Proxmox systemd sockets forward bytes to `192.168.12.221:80/443`; Proxmox does not terminate application TLS.
- VM 201 is the TCP forwarding target. This remains a single-host/single-target lab, not a highly available ingress endpoint. Forwarding hides the original client IP from Traefik.

## Rebuild and operate

Use the existing private Terraform state, credentials and verified kubeconfig; never create replacement state for existing secret records. Review the metadata plan before applying it.

```sh
terraform -chdir=terraform/lab-secrets plan
# Review and apply the record metadata plan with the existing private backend.
ansible-playbook ansible/tutorial-ingress.yml
ansible-playbook -i YOUR_PRIVATE_NETWORK_INVENTORY ansible/tutorial-ingress-lan.yml
kubectl -n argocd get application tutorial-ingress tutorial-portal
kubectl -n tutorials get ingress,middleware,tlsstore
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/catalog.json
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/bamboo
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/ec2-image-builder
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/aws-elastic-beanstalk
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/azure-devops
```

Bootstrap defaults to API `https://192.168.12.221:6443`. When using a private management tunnel, pass the actual endpoint explicitly, such as `-e expected_lab_api=https://127.0.0.1:16444`. TLS verification in the kubeconfig must still retain the controller's certificate identity.

If LAN HTTP access is unavailable, forward **Traefik**, not the portal:

```sh
kubectl -n kube-system port-forward svc/rke2-traefik 18447:443
curl --resolve pve.lan:18447:127.0.0.1 --cacert /PRIVATE/PATH/tutorial-ingress.crt \
  https://pve.lan:18447/api/bamboo
```

A direct portal Service forward serves only the UI files and cannot load topic APIs. To add a topic, add its overlay, catalog entry, exact ingress mapping and Argo Application. Card-only edits roll only that topic; Markdown edits also regenerate the source bundle and roll the shared Zensical portal.

References: [Traefik Ingress annotations](https://doc.traefik.io/traefik/reference/routing-configuration/kubernetes/ingress/), [default TLS store](https://doc.traefik.io/traefik/reference/routing-configuration/http/tls/tls-certificates/).

## Health reporting and verified behavior

On 2026-11-13 the live endpoint passed certificate-verified HTTPS checks for the UI assets, catalog and all thirteen then-configured API routes. The EC2 Image Builder, AWS CodePipeline/Elastic Beanstalk, and Azure DevOps routes were added afterward and are not included in that live verification; verify them after their Argo Applications sync. Unknown topics and extra API path suffixes returned 404; HTTP returned a 308 redirect. The new static portal rolled out successfully and passed `nginx -t`; direct requests to its `/api/bamboo` returned 404, proving routing is outside nginx. All three Traefik pods and RKE2 nodes were Ready.

The portal Application reports Synced/Healthy. The routing Application reports Synced/Progressing because the existing hostPort/ClusterIP Traefik setup does not publish a LoadBalancer address into Ingress status. Argo's built-in Ingress health check waits for that address. This setup does not suppress that check or invent an external address. Verify the controller readiness and actual HTTPS responses as above; a Synced state alone is not a reachability test. [Argo's explanation](https://argo-cd.readthedocs.io/en/stable/faq/#why-is-my-application-stuck-in-progressing-state).

On 2026-11-18 the expanded live catalog was verified against all sixteen local topics. Every HTTPS API returned its matching topic ID, including EC2 Image Builder (four sections/ten cards), Beanstalk and Azure DevOps. EC2 Image Builder and the portal reported Synced/Healthy; ingress retains the documented address-based Progressing status.

The current portal is [Zensical-built](../portal/README.md). Browser pages are `/tutorials/<topic>/`, card APIs stay at `/api/<topic>`, and raw authored Markdown is available at `/source/<topic>`.
