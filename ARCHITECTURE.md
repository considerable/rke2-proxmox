# Proxmox VE and RKE2 lab architecture

## Cluster and network

| VM | Observed LAN IPv4 | RKE2 role | vCPU | Fixed RAM |
| --- | --- | --- | ---: | ---: |
| 201, `rke2-server` | `192.168.12.221` | Control plane and embedded etcd | 4 | 16 GiB |
| 202, `rke2-worker-1` | `192.168.12.222` | Agent | 4 | 12 GiB |
| 203, `rke2-worker-2` | `192.168.12.223` | Agent | 4 | 12 GiB |
| **Total** | | | **12** | **40 GiB** |

```mermaid
flowchart TD
    admin["Operator / Ansible control machine"] --> lan["Trusted LAN"]
    subgraph host["Dell T410 / Proxmox VE 7.4"]
        uplink["eno1 / physical uplink"] --- bridge["vmbr0 / Linux bridge"]
        bridge --- server["rke2-server / VirtIO"]
        bridge --- w1["rke2-worker-1 / VirtIO"]
        bridge --- w2["rke2-worker-2 / VirtIO"]
        w1 -.->|"RKE2 registration and API"| server
        w2 -.->|"RKE2 registration and API"| server
    end
    lan --- uplink
```

Proxmox management uses `192.168.12.168/24` on `vmbr0`, bridged to physical uplink `eno1`. The table shows observed DHCP leases. Verify or reserve them before relying on them for registration or operator access. Use a lab VLAN if the switch and router support it and keep administrative access scoped to trusted clients. Same-host guest traffic can traverse the bridge without leaving the T410. The RKE2 CNI provides pod networking inside the guests. Choose pod and service CIDRs that avoid overlap with the LAN, routed networks, and any legacy cluster that will coexist.

Allow SSH from the Ansible machine and TCP 9345 and 6443 from cluster nodes to the server. Allow TCP 6443 from trusted Kubernetes operators. Apply node-to-node rules for the selected CNI and kubelet metrics. For Canal with VXLAN, this includes UDP 8472 and TCP 9099 between nodes. Keep cluster-only ports off public networks. [RKE2 network requirements](https://docs.rke2.io/install/requirements)

## Routed wireless backup

The Wi-Fi station stays outside `vmbr0`. Each guest keeps its LAN address and uses Proxmox `192.168.12.168` as its IPv4 default gateway. Proxmox forwards traffic to the wired router normally and applies guest-scoped NAT when selecting Wi-Fi. Both uplinks currently use the same home router.

```mermaid
flowchart LR
    guests["RKE2 VMs 201–203"] --> pve["Proxmox IPv4 gateway / vmbr0"]
    pve -->|"preferred"| eth["eno1 / Ethernet"]
    pve -->|"backup NAT"| wifi["MT7610U / Wi-Fi station"]
    eth --> router["Home router / same ISP"]
    wifi --> router
```

The failover test verified new IPv4 HTTPS requests from the host and all guests with Ethernet disabled. VM and host wired management addresses can become unreachable from the external LAN during that outage. Proxmox remains manageable through its Wi-Fi DHCP address. See the [Ansible runbook](ANSIBLE.md#whole-lab-wi-fi-backup) for setup, state checks, and recovery limits.

## Proxmox release and Terraform boundary

Proxmox VE 7.4 is the working bare-metal baseline on this T410. The 7.4-1 ISO installed successfully and the running host reported kernel `5.15.102-1-pve`. Proxmox documents Debian 11.6 and Linux 5.15 as the default release baseline. Intel identifies the Xeon X5660 as Westmere-EP. The evidence for this machine is the successful install and the live KVM, storage, networking, and NUMA checks in the [changelog](CHANGELOG.md). [Proxmox release notes](https://proxmox.com/en/about/company-details/press-releases/proxmox-virtual-environment-7-4) [Intel Xeon X5660 specifications](https://www.intel.com/content/www/us/en/products/sku/47921/intel-xeon-processor-x5660-12m-cache-2-80-ghz-6-40-gts-intel-qpi/specifications.html)

The [native provisioning script](proxmox/provision-pve7-guests.sh) is the current VM path because the BPG provider excludes 7.x. Terraform manages the six AWS secret records. The monitoring IAM root is separate and has yet to be applied. [An optional `terraform/rke2-ec2` root](terraform/rke2-ec2/README.md) defines three private EC2 nodes in an operator-supplied VPC/subnet; it is not applied and does not replace the T410. Before adopting a VM provider, validate the installed Proxmox/provider pairing, import or otherwise account for existing VMs, and verify that CPU affinity and host memory policy survive plan and apply. [BPG compatibility](https://github.com/bpg/terraform-provider-proxmox#compatibility)

## CPU and memory placement

The live Proxmox survey found six physical cores per socket, two logical CPUs per core, and approximately 31.45 GiB on NUMA node 0 and 31.42 GiB on node 1. The controller uses 16 GiB on node 0, leaving about 15.5 GiB. The two 12 GiB workers use 24 GiB on node 1, leaving about 7.4 GiB. These are capacity estimates before Proxmox, QEMU overhead, storage caches, and other services.

The live Proxmox survey confirmed the CPU numbering and sibling pairs below. Recheck the lists after firmware or SMT changes.

| Guest | Verified KVM vCPU affinity mask | Guest RAM backing target |
| --- | --- | --- |
| Server | `0,2,4,6`, one thread from each of four physical cores on node 0 | 16 GiB on node 0 |
| Worker 01 | `1,13` and `3,15`, two sibling pairs on node 1 | 12 GiB on node 1 |
| Worker 02 | `5,17` and `7,19`, two sibling pairs on node 1 | 12 GiB on node 1 |

```mermaid
flowchart LR
    server["Server / 4 vCPU"] -->|"16 GiB"| n0["Host NUMA 0 / 16 GiB guest RAM"]
    w1["Worker 01 / 4 vCPU"] -->|"12 GiB"| n1["Host NUMA 1 / 24 GiB guest RAM"]
    w2["Worker 02 / 4 vCPU"] -->|"12 GiB"| n1
```

- Each worker's four logical CPUs share two physical cores. The workers have disjoint core sets, and two whole physical cores on each socket are outside the guest masks. An affinity mask limits where VM threads can run. Host processes and IRQs can still share those cores.
- Each VM uses fixed RAM and one guest NUMA cell with `policy=bind` and `hostnodes` set to its assigned host node. We checked each KVM vCPU thread’s allowed CPUs and sampled bound resident guest pages. Some QEMU I/O workers could use the wider assigned socket. Proxmox’s `affinity` lists host CPUs, while `numaN` CPU lists identify guest vCPUs. [Proxmox VM configuration](https://pve.proxmox.com/pve-docs/qm.conf.5.html)
- Strict memory binding can fail when local capacity is exhausted. Measure node 1 memory headroom and worker CPU contention under representative load before increasing allocations.

## Storage and recovery

Proxmox and the three 64 GiB thin-provisioned guest disks use the PERC-backed SSD. The separate HDD holds the curated pre-install backup and was excluded from provisioning. The legacy k3s cluster was retired. The installation and disk checks are recorded in the [changelog](CHANGELOG.md).

The controller and its embedded etcd run on one VM. A controller outage interrupts the API and scheduling, and a host outage takes down the whole lab. The cold-start test brought all three nodes back to Ready. Cross-node network testing, placement measurements under representative load, and an etcd snapshot restore remain separate acceptance checks.

## Headlamp cluster overview

Headlamp is defined as a pinned Helm chart plus a dedicated viewer ServiceAccount and read-only cluster RBAC. A separate Argo CD Application reconciles both sources. Ansible registers the repository and bootstraps that Application. Access uses HTTPS on Proxmox TCP 9443, a native TCP proxy, and an eight-hour viewer token. See the [Headlamp runbook](apps/headlamp/README.md).

## Power and workloads

[t410 PE Lab](apps/tutorials/README.md) defines a portal and sixteen independent tutorial services, including learning material about EC2 Image Builder, AWS CodePipeline/Elastic Beanstalk, and Azure DevOps. These decks do not mean the T410 lab publishes AWS AMIs or runs AWS/Azure pipelines. Argo CD tracks each component as its own Application in the tutorials namespace. Traefik provides same-origin API routes directly to topic Services; static-only portal nginx serves the UI, which keeps study progress in the learner’s browser.

[Ansible power playbooks](ANSIBLE.md#start-the-lab) retrieve the iDRAC credential from AWS Secrets Manager. Shutdown stops both workers before the controller and uses iDRAC to confirm physical power off. Startup powers on through iDRAC, waits for Proxmox, and starts any lab VMs that autostart missed. The live cold start used Proxmox autostart for all three VMs.

Argo CD and the Grafana/Prometheus stack were bootstrapped with Helm. The exporter scrapes Proxmox with a dedicated read-only token and TLS verification. Grafana displays those metrics through a Mac-only forward. See the [monitoring runbook](apps/monitoring/README.md).

[Terraform manages six AWS secret records](terraform/lab-secrets/README.md), and the AWS CLI manages their values. The power playbooks already read from AWS. The monitoring apps still use their bootstrap Kubernetes Secrets. Monitoring GitOps reconciliation, public OIDC discovery, and the scoped [monitoring identity and External Secrets Operator setup](terraform/monitoring-identity/README.md) remain pending.

### Tutorial runtime and Bamboo

See [RUNTIME.md](RUNTIME.md) for the image and content path. All topics, including Bamboo, use direct Argo source overlays and ConfigMaps, with BusyBox from Docker Hub. The portal uses Docker Hub nginx. The separate unlicensed Bamboo server and special Actions publisher are retired. Paired Bamboo/Actions cards remain teaching content; no CI engine is required to deploy them.

## Traefik tutorial ingress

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

Proxmox forwards ports 80/443 to VM 201; Traefik terminates TLS and routes static UI requests to nginx and exact API requests directly to topic Services. TLS keys live durably in AWS with an in-cluster runtime Secret. The self-signed certificate requires client trust. See [the ingress runbook](apps/tutorials/ingress/README.md) for default TLSStore scope, the single-target availability limit and rebuild steps. Other dashboards retain their existing access paths.

### Argo CD on the shared HTTPS endpoint

The hostless `/argocd` Prefix route is more specific than the tutorial portal root route. It reaches the existing Argo CD service over HTTP after Traefik terminates TLS. The pinned Helm overlay sets rootpath/basehref to `/argocd`; authentication stays enabled. Ansible owns this bootstrap overlay and route. See [Argo access and Mermaid diagram](apps/argocd/README.md).

## Zensical lesson portal

```mermaid
flowchart TD
    MD[16 canonical Markdown lessons with Mermaid] --> Bundle[Generated source ConfigMap]
    Config[Zensical configuration and custom card UI] --> Bundle
    Bundle --> Init[Zensical 0.1.2 init build]
    Init --> Site[Static files on bounded emptyDir]
    Site --> Nginx[Unprivileged nginx portal]
    Browser[Browser] --> HTTPS[Traefik: TLS termination]
    HTTPS -->|HTML and assets| Nginx
    HTTPS -->|Card APIs and raw Markdown| Topics[16 independent BusyBox topic services]
```

The portal renderer is Zensical, with a small project-specific flash-card component. Card-only changes remain topic-only; Markdown changes also rebuild the shared portal. Its init builder is pinned by image digest and limited to 1 CPU/512 MiB; actual builder work ends before nginx starts. The 128 MiB init memory request contributes to scheduling reservation. Inputs/output are bounded ConfigMap/emptyDir resources. A cold build needs outbound HTTPS for checksum-verified Mermaid; browsers use the self-hosted asset. [Authoring and build contract](apps/tutorials/portal/README.md).
