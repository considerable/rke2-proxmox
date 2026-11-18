# rke2-proxmox

## Access the lab

| App | Ethernet (`.168`, cable/link required) | Wi-Fi (`.135`) |
| --- | --- | --- |
| Tutorials and flash cards | [Open tutorials](https://192.168.12.168/) | [Open tutorials](https://192.168.12.135/) |
| Argo CD | [Open Argo CD](https://192.168.12.168/argocd/) | [Open Argo CD](https://192.168.12.135/argocd/) |
| Headlamp | [Open Headlamp](https://192.168.12.168:9443/) | [Open Headlamp](https://192.168.12.135:9443/) |
| Proxmox VE | [Open Proxmox](https://192.168.12.168:8006/) | [Open Proxmox](https://192.168.12.135:8006/) |

Tutorial and Argo access use Traefik HTTPS with a self-signed lab certificate; trust is required on first use. Wi-Fi is the verified path; Ethernet requires an active link. App login/token requirements still apply. Grafana has not yet been exposed on a direct LAN route.

Tutorial API examples: [catalog](https://192.168.12.135/catalog.json), [Bamboo flash-card JSON](https://192.168.12.135/api/bamboo), [Ansible flash-card JSON](https://192.168.12.135/api/ansible), [EC2 Image Builder flash-card JSON](https://192.168.12.135/api/ec2-image-builder), [AWS CodePipeline to Elastic Beanstalk flash-card JSON](https://192.168.12.135/api/aws-elastic-beanstalk), [Azure DevOps Pipelines flash-card JSON](https://192.168.12.135/api/azure-devops). All catalog topics have `/api/<topic-id>` endpoints on either reachable address. See [Argo access](apps/argocd/README.md) and [tutorial ingress](apps/tutorials/ingress/README.md) for setup and troubleshooting.


**The tutorial apps run in RKE2 inside Ubuntu VMs on the Dell T410 / Proxmox host (`pve.lan`).** The Mac is the administration machine. Topics use Docker Hub’s `busybox:1.37.0`; the portal uses `nginxinc/nginx-unprivileged:1.28.0-alpine`. Lessons are Markdown with Mermaid diagrams. A pinned Zensical init container builds them into static portal pages; flash cards remain JSON from independent topic services. Sources come from Git through ConfigMaps; no custom tutorial images are deployed from GHCR. **Read [RUNTIME.md](RUNTIME.md) for image storage, node placement and verification commands.**


A single-host Kubernetes lab on the Dell PowerEdge T410. Proxmox VE runs three Ubuntu VMs connected by a Linux bridge and VirtIO NICs. One RKE2 server provides the control plane and embedded etcd. Two RKE2 agents run workloads. Each VM has **4 vCPU**. The controller has **16 GiB RAM** and each worker has **12 GiB RAM**, for **12 vCPU and 40 GiB** of guest capacity.

The T410 runs Proxmox VE 7.4-3 at `https://192.168.12.168:8006/`. VMs 201–203 are running Ubuntu 24.04 on the SSD-backed `local-lvm` datastore. The legacy k3s cluster was removed before the host installation. The hardware survey found two Intel Xeon X5660 sockets (Westmere-EP), 12 physical cores, 24 Hyper-Thread logical CPUs, and two NUMA nodes with just under 32 GiB usable per node. The design pairs CPU affinity with host NUMA memory policy so guest RAM can reside near the cores that use it. The controller is assigned to NUMA node 0 and both workers to NUMA node 1. Each guest fits within its assigned node’s memory budget. See the changelog for the measured QEMU CPU masks and guest memory residency. [Intel Xeon X5660 specifications](https://www.intel.com/content/www/us/en/products/sku/47921/intel-xeon-processor-x5660-12m-cache-2-80-ghz-6-40-gts-intel-qpi/specifications.html)

The 7.4 installer was selected for its Debian 11.6 and Linux 5.15 baseline after the 9.2 installer hit media read errors. Version 7 is past vendor support and the current BPG Terraform provider excludes it. [Proxmox 7.4 release notes](https://proxmox.com/en/about/company-details/press-releases/proxmox-virtual-environment-7-4) · [Support lifecycle](https://forum.proxmox.com/threads/proxmox-ve-support-lifecycle.35755/) · [BPG compatibility](https://github.com/bpg/terraform-provider-proxmox#compatibility)

| Layer | Responsibility | Project status |
| --- | --- | --- |
| Proxmox VE | KVM, VM storage, virtual switching, CPU affinity, and host NUMA memory policy | Native `qm` provisioning on Proxmox VE 7.4. See [the host script](proxmox/provision-pve7-guests.sh) |
| Terraform | Manage AWS secret records, monitoring IAM, and optional EC2 infrastructure | Six Secrets Manager records are live. Monitoring IAM awaits deployment. The separate EC2 root is code-only |
| Ansible | Configure Ubuntu and RKE2, and operate lab power | [Guest configuration](ansible/site.yml), [startup](ansible/start-lab.yml), and [shutdown](ansible/shutdown-lab.yml) use separate guest and power inventories |

All three RKE2 nodes returned to Ready after an Ansible-controlled cold start. Both power playbooks fetch the iDRAC login from AWS Secrets Manager. Argo CD and the monitoring stack were installed directly with Helm. The [monitoring runbook](apps/monitoring/README.md) covers Grafana access and the remaining GitHub and External Secrets Operator integration.

The lab uses one physical host and one control plane, so a T410 outage takes down the entire cluster. Compute and storage run locally. AWS Secrets Manager is an off-host service billed separately.

- [Headlamp](apps/headlamp/README.md) — read-only RKE2 nodes, workloads, logs, events, and metrics.
- [Architecture](ARCHITECTURE.md) — topology, placement, networking, and acceptance checks.
- [Ansible](ANSIBLE.md) — guest configuration and [Proxmox/iDRAC startup and shutdown](ANSIBLE.md#start-the-lab).
- [Changelog and hardware discovery](CHANGELOG.md) — SSH commands, observed output, and open checks.
- [AI-assisted build workflow](AI-WORKFLOW.md#start-in-vs-code) — start a VS Code agent session and use the Terraform and Ansible assignments. [AGENTS.md](AGENTS.md) holds the shared project rules.
- [t410 PE Lab](apps/tutorials/README.md) — Sixteen lab tutorials and flash card decks covering infrastructure, coding, CI/CD, and observability.
- [GitOps monitoring](apps/monitoring/README.md) — validate and deploy Prometheus, Grafana, and the Proxmox exporter through Git and Argo CD.
- [AWS monitoring identity](terraform/monitoring-identity/README.md) — provision narrowly scoped, short-lived AWS access for External Secrets Operator on RKE2.
- [AWS lab secrets](terraform/lab-secrets/README.md) — Terraform-managed records and AWS CLI-managed values.
- [Optional RKE2 on EC2](terraform/rke2-ec2/README.md) — an unapplied Terraform/Ansible path for three private EC2 nodes in an existing VPC.

The [Ansible Wi-Fi workflow](ANSIBLE.md#whole-lab-wi-fi-backup) provides tested IPv4 internet backup for the host and all three VMs through the Panda AC600. Ethernet remains preferred.

The unlicensed Bamboo server experiment is retired; Bamboo is a tutorial topic using the standard deployment. [Bamboo/GHCR scripts](ci/BAMBOO.md) cover image building, digest promotion and conservative package cleanup.

[Dual Bamboo/GitHub Actions lab](ci/DUAL-CI.md) compares both pipeline systems. Bamboo deploys directly from its source overlay through Argo, like the other topics. Both topics include paired Q&A cards.

Open the tutorials at **https://192.168.12.135/** over Wi-Fi (self-signed lab certificate). [Traefik ingress and Mermaid diagram](apps/tutorials/ingress/README.md) describe HTTPS termination in RKE2, direct topic routing and static-only portal nginx. Proxmox forwards TCP; its management UI remains on port 8006.

The [Zensical portal runbook](apps/tutorials/portal/README.md) documents Markdown authoring, diagram rendering, flash-card integration, build limits and how to regenerate the GitOps source bundle.
