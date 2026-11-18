# Where this lab actually runs

The tutorial portal, lessons and flash cards run as Kubernetes containers in **RKE2 inside three Ubuntu VMs on the Dell T410**. Proxmox VE (`pve.lan`) is the bare-metal hypervisor. The Mac is the editing and administration machine. Starting Docker Desktop on the Mac is not needed to inspect or deploy these services.

```mermaid
flowchart LR
    repo[GitHub: considerable/rke2-proxmox main] --> argo[Argo CD inside RKE2]
    argo --> content[ConfigMaps from repository JSON/assets]
    hub[Docker Hub: generic server images] --> runtime[RKE2 containerd on Ubuntu VMs]
    content --> pods[Tutorial pods and portal]
    runtime --> pods
    subgraph T410[Physical Dell T410]
      pve[Proxmox VE / pve.lan] --> vms[Ubuntu VMs 201, 202, 203]
      vms --> runtime
      vms --> argo
    end
    mac[Mac: VS Code / CLI / browser] --> repo
    mac --> pods
```

| Item | Location / source |
| --- | --- |
| Project source | `/Volumes/256GB/code/rke2-proxmox` on the Mac; private GitHub repo `considerable/rke2-proxmox` |
| VM 201 | `rke2-server`, configured IP `192.168.12.221` |
| VM 202 | `rke2-worker-1`, configured IP `192.168.12.222` |
| VM 203 | `rke2-worker-2`, configured IP `192.168.12.223` |
| Tutorial resources | RKE2 namespace `tutorials`; see `gitops/tutorials.yaml` |
| Every topic server image, including Bamboo | `docker.io/library/busybox:1.37.0`, pulled from Docker Hub |
| Build-only init image | `zensical/zensical:0.1.2`, official image pinned by digest; generates the site, then exits |
| Portal server image | `docker.io/nginxinc/nginx-unprivileged:1.28.0-alpine`, pulled from Docker Hub |
| Lesson source | `apps/tutorials/<topic>/tutorial.md` → generated portal bundle → Zensical → static HTML; also mounted in the topic pod |
| Flash cards | `apps/tutorials/<topic>/cards.json` → topic ConfigMap → BusyBox → `/api/<topic>` |
| Portal UI + catalog | Zensical 0.1.2 init build from generated source ConfigMap → emptyDir static site → nginx |
| Image cache | Each Ubuntu RKE2 node's containerd storage under `/var/lib/rancher/rke2/agent/containerd/`; not a directory of ordinary Docker image files |
| Custom images in GHCR | None used by the tutorial manifests. `ci/deck.Dockerfile`, build/promotion helpers and cleaner are optional exercises, not the active deployment pipeline |

Live checks on 2026-11-18 confirmed that the portal catalog lists 16 topics, including EC2 Image Builder, AWS CodePipeline/Elastic Beanstalk and Azure DevOps. All sixteen `/api/<topic>` endpoints returned the matching topic IDs. EC2 Image Builder has four lesson sections and ten cards, and its Argo Application and the portal are Synced/Healthy. The table above describes checked-in image and content sources. Use the commands below to verify live state and resolved image digests; a configured tag alone is not proof of what a currently running pod has cached.

An optional [RKE2-on-EC2 Terraform root](terraform/rke2-ec2/README.md) describes three private EC2 nodes in an existing VPC. It has not been planned or applied and does not change where the live tutorial services run. Its instance types, AMI, VPC, subnet, and trusted operator CIDRs are operator-supplied.

The guest addresses are now static in `ansible/wifi-guests.yml`, so Wi-Fi-only operation does not depend on renewing router DHCP leases. Reserve or exclude `.221–.223` in the router DHCP pool to prevent other clients receiving them; router reservation state has not been verified.

## How a tutorial is deployed

Every topic, including Bamboo, uses the same path:

1. Edit tutorial.md/cards.json, refresh the portal bundle with `python3 ci/prepare-zensical.py`, validate, commit and push to main.
2. Its Argo Application reads `apps/tutorials/<topic>` directly and runs Kustomize.
3. The generated ConfigMap name changes with content, causing that topic Deployment to roll.
4. Traefik terminates HTTPS and routes `/api/<topic>` directly to `<topic>-tutorial`, rewriting to `/cards.json`; `/source/<topic>` serves raw Markdown. Portal nginx serves Zensical-generated static pages.

Each topic has **one card/raw-Markdown microservice**. Zensical compiles all lesson pages centrally in the portal; Markdown changes also roll its init build. The portal is a separate microservice. No live Bamboo build server, special Actions publisher or custom image build is required for this model. CI concepts in the lessons are teaching material; do not infer an active pipeline from them. Other lab components have their own deployment methods; this paragraph describes the tutorial collection.

## Verify from the Mac

Use a private, reachable T410 kubeconfig. Do not paste it into chat or commit it. `kubectl` operates the remote cluster even when invoked on the Mac.

```sh
kubectl config current-context
kubectl get nodes -o wide
kubectl -n tutorials get pods -o wide
kubectl -n tutorials get deploy -o 'custom-columns=NAME:.metadata.name,IMAGES:.spec.template.spec.containers[*].image'
kubectl -n tutorials get pods -o 'custom-columns=NAME:.metadata.name,NODE:.spec.nodeName,IMAGE_ID:.status.containerStatuses[*].imageID'
kubectl -n argocd get applications
kubectl -n tutorials get configmaps
kubectl -n tutorials get ingress,middleware,tlsstore
# Browse https://192.168.12.135/ using the self-signed certificate trust procedure.
```

`127.0.0.1` in a kubeconfig or app URL is a local tunnel endpoint, not proof that the cluster or app runs on the Mac. If it refuses a connection, restore the tunnel or use the appropriate verified LAN path. Proxmox Wi-Fi management has used `192.168.12.135`, wired management `192.168.12.168`; DHCP/link state must be checked rather than assumed.

For low-level image inspection, SSH to the **Ubuntu RKE2 node hosting the pod**, then run:

```sh
sudo /var/lib/rancher/rke2/bin/crictl \
  --runtime-endpoint unix:///run/k3s/containerd/containerd.sock images
```

`docker image ls` on the Mac lists a different runtime and cannot answer what images the T410 RKE2 nodes are running. Proxmox itself hosts the VMs; run the container-runtime command inside the guest, not the Proxmox host.

## Tutorial request path and TLS

```mermaid
flowchart LR
    browser[Browser] -->|HTTPS| pve[Proxmox TCP proxy]
    pve -->|Encrypted TCP| traefik[Traefik in RKE2: TLS termination]
    traefik -->|HTTP /| portal[Static-only portal nginx]
    traefik -->|HTTP /api/topic rewritten to /cards.json| topic[Topic Service → BusyBox]
```

See [the ingress runbook](apps/tutorials/ingress/README.md). The default entry is https://192.168.12.135/; HTTP redirects to HTTPS. A self-signed certificate/key is durably stored in AWS and copied into a Kubernetes Secret. Proxmox holds no TLS private key for this endpoint. The earlier portal-only localhost forward does not provide topic APIs after this migration. Headlamp's separate :9443 TLS sidecar path and Proxmox management :8006 remain independent.

## Argo CD access

Argo CD is directly available at https://192.168.12.135/argocd/ (Wi-Fi) and https://192.168.12.168/argocd/ (active Ethernet). Traefik terminates HTTPS and sends HTTP to the ClusterIP Argo server with the prefix intact. Browser access does not need a tunnel. See [the Argo runbook](apps/argocd/README.md) and the README access table.

## Zensical build and authoring

See [the portal runbook](apps/tutorials/portal/README.md). Every lesson is canonical Markdown with Mermaid. The generated source bundle is committed to Git and checked for drift; Zensical 0.1.2 runs only during pod initialization. Mermaid 12.3.0 is downloaded and checksum-verified at build time, then served locally. Cold builds need outbound HTTPS. Static output is ephemeral and rebuilt after pod replacement. Browser progress retains the prior storage key/card IDs.
