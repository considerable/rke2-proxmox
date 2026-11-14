# Argo CD direct LAN access

Open **https://192.168.12.135/argocd/** over Wi-Fi or **https://192.168.12.168/argocd/** over a working Ethernet link. No Mac tunnel or port-forward is required. Argo CD's existing login remains required. Both addresses use the shared self-signed lab certificate; the client must trust it.

```mermaid
flowchart LR
    browser[Browser] -->|HTTPS /argocd/| pve[Proxmox TCP 443 forward]
    pve -->|Encrypted TCP| traefik[Traefik in RKE2: TLS termination]
    traefik -->|HTTP /argocd/ unchanged| argo[Argo CD ClusterIP Service port 80]
    argo --> login[Existing Argo CD authentication]
```

`values-lan.yaml` overlays the existing `argocd` Helm release at chart version `10.16.0`. It sets `server.rootpath` and `server.basehref` to `/argocd` and `server.insecure` to true for HTTP behind Traefik. This disables backend TLS, not authentication. External traffic remains HTTPS. The existing shared `TLSStore/default` supplies the AWS-backed certificate for IP access; no additional private key is created or copied here.

`lan/ingress.yaml` is a hostless Prefix route for `/argocd`. It preserves the prefix and takes precedence over the tutorial portal's `/` route. The tutorial HTTP redirect also covers this path. The existing Proxmox TCP forwarding is reused.

## Apply

```sh
# Use your private reachable T410 kubeconfig.
ansible-playbook ansible/argocd-lan.yml
```

For an administrative API tunnel, pass its selected endpoint explicitly with `-e expected_lab_api=https://127.0.0.1:16444`. This is optional operator connectivity for applying the playbook; browser access needs no tunnel.

Ansible owns this bootstrap route and Helm upgrade; this is not an Argo self-management Application. The playbook uses `--reuse-values` to preserve existing release settings. Keep this overlay in future Helm upgrades so the subpath remains configured. Credentials and existing RBAC are unchanged. Future SSO configuration must use an external URL/callback path consistent with this prefix.

The previous `https://127.0.0.1:18445/` access instructions are retired: the server now speaks HTTP internally and uses `/argocd`. Prefer the direct LAN URL. Native Argo CLI HTTP/2 gRPC routing is not configured by this single HTTP ingress; use gRPC-web with `/argocd` as its root path if using the CLI.

See [the shared ingress runbook](../tutorials/ingress/README.md) for certificate storage, Proxmox forwarding and bare-metal ingress-status reporting. [Argo's subpath/TLS documentation](https://argo-cd.readthedocs.io/en/stable/operator-manual/ingress/).

Verified 2026-11-13 over Wi-Fi: HTTPS page, `/argocd/` base href, all UI scripts, HTTP redirect and unauthenticated API rejection passed. The Ethernet URL is configured through the same wildcard TCP socket and certificate, but remains dependent on an active Ethernet link.
