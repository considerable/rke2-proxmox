# Changelog

## 2026-11-18 — Portal name: t410 PE Lab

Updated the current portal name exactly to `t410 PE Lab`, retaining the lowercase initial t, in the site title, homepage, generated source and active documentation labels. Supersedes the earlier t410 Lab name. The intermediate Platform name was not published. Source validation and strict Zensical build passed.

## 2026-11-18 — Portal name: t410 Lab

Renamed the portal exactly to `t410 Lab` in the Zensical site title, homepage heading, generated source bundle and active documentation labels. Lowercase initial t is intentional. Strict build, source validation and peer review passed.

## 2026-11-18 — Grouped two-level tutorial navigation

Added catalog group metadata and generated six collapsible sidebar categories: IaC (4 topics), Infrastructure (2), CI/CD (7), AI/SI (1), Languages (1), and Observability (1). Removed the outer Tutorials wrapper and always-expanded section styling, preserving all lesson URLs and card IDs. Updated the portal authoring guide and source bundle. All sixteen topics appear exactly once; strict Zensical build, source/card/route validation and peer review passed. The grouped revision reached Synced/Healthy on T410. Browser checks confirmed all six top-level groups, expansion/collapse for IaC and CI/CD, and navigation to Ansible with its IaC parent expanded. Screenshots confirmed the compact two-level layout; all lesson URLs stayed unchanged.

## 2026-11-18 — Zensical portal and Markdown tutorials

Replaced the handwritten lesson renderer with a Zensical 0.1.2 static site, using the official digest-pinned builder image as a bounded init container and the existing unprivileged nginx image for serving. Converted all sixteen lessons into canonical tutorial.md files with topic-specific Mermaid visualizations; separated question/answer data into cards.json while preserving card IDs and the existing browser-storage key. Added integrated card practice, navigation/search, raw Markdown routes and generated-source drift checks. Mermaid 12.3.0 is checksum-verified during build and self-hosted for browser rendering. No custom image publishing or additional cloud infrastructure is introduced.

A compatibility-first rollout publishes both old/new topic APIs, then switches ingress/portal, then removes the deprecated lesson JSON. Markdown edits now regenerate the shared source bundle and roll the portal as well as the corresponding source service; card-only edits remain topic-only. Local strict Zensical builds, all-topic JSON/Markdown/routing checks, JavaScript syntax and full GitOps rendering passed. Browser preview showed a rendered diagram and working card reveal. Live official-image init build completed successfully on T410 in 0.86 seconds. The portal reached Synced/Healthy. Certificate-verified HTTPS checks passed for all sixteen compiled lesson pages, raw Markdown sources and card APIs; sources/cards exactly matched final repository files with legacy JSON removed. Browser checks visited every tutorial and confirmed rendered Mermaid containers and loaded card widgets. Live search returned NUMA results; reveal/next worked, and preview testing confirmed saved learning progress survives reload. Long diagrams were made vertical for readable labels. nginx configuration validation passed. Full GitOps rendering and final peer review passed. Ingress retains its pre-existing address-based Progressing status. Temporary preview and administrative access were closed after verification. Unrelated optional EC2 infrastructure changes remain outside these commits.

## 2026-11-18 — Reconcile pending tutorial changes

Prepared EC2 Image Builder lesson/cards for the standard BusyBox/ConfigMap deployment, with catalog entry, exact Traefik route and independent Argo Application. Checked all sixteen local topics for matching JSON IDs, unique card IDs, route-to-service targets, Argo paths and rendered overlays. Corrected the pending documentation so the already-live Beanstalk and Azure DevOps topics are not described as waiting for sync. Optional EC2 infrastructure drafts are excluded from this tutorial commit and are not applied. Published tutorial commit `83f8fc4`, registered the new Argo Application and verified EC2 Image Builder and portal Synced/Healthy. Certificate-verified HTTPS returned an exact match to the sixteen-topic local catalog and correct JSON IDs for all sixteen APIs; Image Builder returned four sections and ten cards. Removed stale thirteen-topic UI labels found in peer review. Ingress retains its documented address-based Progressing status. The temporary administrative connection was closed after verification.

## 2026-11-17 — Added AWS Beanstalk and Azure DevOps pipeline tutorials

Added independent AWS CodePipeline-to-Elastic-Beanstalk and Azure DevOps Pipelines decks with four lesson sections and ten flash cards each. The AWS deck distinguishes the pipeline orchestrator from Beanstalk's deployment environment; the Azure deck covers YAML, stages, jobs, artifacts, deployment environments, and service connections. Registered both overlays, portal entries, exact Traefik routes, Argo Applications, and GitOps render checks. Updated tutorial counts, API examples, and official AWS/Microsoft references. JSON/card checks, all GitOps renders, route/service/Application alignment, and whitespace validation passed. Both pipeline decks were subsequently committed and verified live on 2026-11-18, with four sections and ten cards each.

## 2026-11-17 — Added optional RKE2 on EC2 path

Added a separate pinned AWS Terraform root for one private RKE2 server and two agents in an operator-supplied VPC/subnet, plus an EC2 Ansible inventory example. The root requires explicit AMI and instance types, creates encrypted gp3 root volumes, a restricted node security group, and an SSM instance role; it creates no VPC, public IP, NAT, load balancer, or custom AMI. Updated the root, architecture, Ansible, runtime, and Terraform runbooks. Terraform validation, provider-schema field checks, formatting, Ansible syntax/inventory checks, and whitespace validation passed. No AWS plan or apply was run; this path is not deployed and the live T410/Proxmox lab is unchanged.

## 2026-11-17 — Added EC2 Image Builder tutorial

Added a four-section lesson and ten flash cards covering Image Builder recipes, components, build infrastructure, testing, distribution, and safe operations. Registered the topic as its own Kustomize overlay, portal catalog entry, exact Traefik API route, Argo CD Application, and GitOps render check. Updated current topic counts, access examples, and AWS documentation links. Local JSON validation, GitOps rendering, and whitespace checks passed. The new route was subsequently deployed and verified on 2026-11-18; the T410 continues to host tutorials in RKE2 on Proxmox and does not build EC2 AMIs.

## 2026-11-13 — Argo CD direct HTTPS access

Added `/argocd/` on both management IPs through the existing Traefik/proxy entry point. Added pinned Argo Helm subpath/TLS-termination overlay, declarative Ingress and Ansible bootstrap preserving existing values and login. Added a prominent root README access table covering both Ethernet and Wi-Fi for tutorials, Argo, Headlamp and Proxmox. Corrected retired Argo localhost HTTPS instructions and documented resource ownership. Local syntax, exact-chart rendering, peer review and server-side ingress validation passed. Ansible upgraded the existing Helm release successfully and applied the route. The new Argo server pod was Ready with rootpath/basehref=/argocd and internal HTTP enabled. Certificate-verified browser-style requests to https://192.168.12.135/argocd/ returned the correct HTML base href and loaded all four UI scripts. Unauthenticated applications API requests returned 401; the session was not logged in. HTTP returned 308 to the same HTTPS path. The Bamboo tutorial API regression check passed. The .168 Ethernet route is configured but not live-verified while its physical link is unavailable.

## 2026-11-13 — Traefik tutorial ingress and static-only portal

Moved all thirteen exact `/api/<topic>` routes to the installed RKE2 Traefik controller, with a path rewrite to `/tutorial.json`. Portal nginx now serves UI files only. Added an independent `tutorial-ingress` Argo Application, HTTP-to-HTTPS redirect, dedicated AWS-backed TLS Secret/default store and Ansible Proxmox TCP 80/443 forwarding. Proxmox passes encrypted bytes; Traefik in RKE2 terminates tutorial TLS. Added Mermaid request-flow diagrams in ARCHITECTURE.md, RUNTIME.md and the ingress runbook. Reviewed all project Markdown; updated current runtime, app, secret, Ansible and AI runbooks and corrected affected lesson text. Historical changelog and legacy k3s material remain historical; monitoring IAM/secrets, Bamboo retirement and paired-CI docs required no routing rewrite beyond existing runtime links.

Verified before deployment: all three nodes Ready; installed Traefik DaemonSet ready on all nodes with host ports 80/443; no existing Ingress/default TLSStore or Proxmox listeners on 80/443. Server-side route validation, manifest rendering, JSON checks, Terraform validation and Ansible syntax checks passed. Reviewed Terraform plan contained exactly one secret record addition; applied it, and Ansible stored/generated the TLS value in AWS and installed the runtime Secret without logging keys. Live route checks follow.

## 2026-11-13 — Standard Bamboo tutorial deployment and explicit runtime map

Restored `tutorial-bamboo` to the direct `apps/tutorials/bamboo` Argo source overlay, matching the other topics. Removed the special GitHub Actions publisher; retained the paired Bamboo/Actions lesson and fourteen Q&A cards, updated to describe the standard deployment. Added RUNTIME.md and prominent README/AGENTS guidance: the apps run in RKE2 Ubuntu VMs on T410/Proxmox, topic images come from Docker Hub BusyBox, portal nginx comes from Docker Hub, and JSON/assets arrive through ConfigMaps. Optional GHCR scripts are not the live pipeline. Local JSON checks, topic rendering and shell syntax passed. Initial live checks found the recorded IPv4 API unreachable; the recovery and completed checks are recorded below.

## 2026-11-12 — Dual Bamboo / GitHub Actions release lab

Reworked both topic lessons and fourteen cards per topic into paired Bamboo/Actions explanations. Added a shared validator/render task, a render-only Bamboo Specs example, and a GitHub Actions publisher using the repository job token. At that time Argo followed `gitops/releases/bamboo`, published by GitHub Actions. This experiment was retired on 2026-11-13. Existing BusyBox/ConfigMap deployment avoids requiring GHCR credentials. Bamboo remains unlicensed; current Atlassian guidance says self-service Data Center trials ended March 30, 2026. Local JSON validation, shell syntax and both topic renders passed. GitHub Actions run 43304828071 succeeded and created release commit 7d1102e. Argo reported Bamboo, GitHub Actions and portal Synced/Healthy; the live Bamboo HTTP service returned five sections and fourteen dual cards, with release-engine=github-actions and source revision 9f90b10. Manual run 43305041449 succeeded with “Release already current”, verifying no-change idempotence. A malformed-card check failed validation as intended. Peer review passed after correcting the source-revision annotation to avoid rerun churn.

## 2026-11-12 — Added Headlamp cluster overview

Added a pinned Headlamp chart, viewer RBAC, a separate Argo CD project and Application, and Ansible bootstrap and temporary-login playbooks. The viewer can inspect cluster resources and metrics without Secret access or workload changes. Added direct HTTPS access through Proxmox TCP 9443 using a native systemd TCP proxy and a dedicated TLS sidecar. The live Application was Synced and Healthy, the direct Wi-Fi URL returned HTTP 200 with the generated certificate trusted explicitly, and an actual viewer token could read all three nodes and their metrics. Secret listing and workload mutation checks were denied. Deployment used the Wi-Fi management path because Ethernet had no carrier.

## 2026-11-11 — Verified whole-lab routed Wi-Fi fallback

Terraform added the Wi-Fi secret record and the AWS CLI stored the supplied credential. Ansible configured the MT7610U station, DHCP source routing, guest-specific NAT, and the automatic wired/Wi-Fi selector. Wi-Fi associated and received `192.168.12.135`. The three guests now use Proxmox as their IPv4 internet gateway.

With automatic Ethernet restoration armed, Ansible disabled `eno1`, waited for Wi-Fi selection, and verified IPv4 HTTPS and DNS from Proxmox and each guest. Guest NAT counters increased. It then restored the wired link and preference. The first test found an administrative-down carrier read error; the helper was corrected and the repeated link-loss test passed.

The earlier security repository URL was corrected, but the advertised security payloads still returned 404. Bootstrap used the available signed Bullseye WPA client. This fallback protects IPv4 outbound access through the same router and ISP. Active sessions and direct LAN management may need to reconnect through the appropriate address.

## 2026-11-11 — Inspected Panda AC600 Wi-Fi adapter

SSH and Ansible checks detected USB ID `0e8d:7610`, a MediaTek MT7610U on `wlx9cefd5f8f4e7`, with the `mt76x0u` driver loaded. Installed Debian `iw` and its netlink library through Ansible and verified managed station mode. The kernel log also recorded USB protocol errors during initial attachment before successful enumeration.

The Debian security repository base URL was corrected to include `/debian-security`. Metadata refresh succeeded, but the advertised WPA client and regulatory database package files returned HTTP 404. WPA installation, Wi-Fi authentication, and routing failover remain incomplete. SSID, credential source, and host-versus-VM failover scope are pending operator input.

## 2026-11-09 — Added the Observability deck

Added an independently deployable T410 observability lesson and ten flash cards. It covers the exporter-to-dashboard path, PromQL, scrape and resource health, and the current monitoring limits.

## 2026-11-09 — Added Codex and CI/CD decks

Added independently deployable Codex, GitHub Actions, GitLab CI/CD, and Jenkins lessons and ten flash cards per topic. The CI lessons use the repository render check as an example. No CI service is installed by the tutorial Applications.

## 2026-11-09 — Expanded T410 Lab School

Added independently deployable RKE2, Argo CD, Helm, and Python 3 lessons and ten flash cards for each topic. The portal now lists seven decks.

## 2026-11-09 — Added the T410 Lab School

Added a browser tutorial portal and separate Ansible, Terraform, and Proxmox services. Each topic contains a lab-specific lesson and ten flash cards. Four Argo CD Applications tracked the portal and individual decks from the private GitHub repository using a read-only deploy key. All four were Synced and Healthy on the T410. Verified the three live deck APIs and tested answer reveal, navigation, topic switching, and browser-local progress persistence.

## 2026-11-09 — Removed the Hello World smoke app

Deleted the dedicated Kubernetes namespace, Kustomize sources, and GitOps Application manifest. Removed the app from validation, the dashboard launcher, and current runbooks.

## 2026-11-09 — Reconciled project documentation with the live lab

Rechecked Proxmox VE 7.4-3, the physical uplink and bridge, all three running VMs, and all three RKE2 Ready conditions. Confirmed the direct Helm releases and four Secrets Manager records. Hello World, Argo CD, Grafana, and the exporter had ready deployments. Prometheus returned `pve_up=1` for the host and all three guests after the cold start. Argo CD listed zero Applications, and the Helm inventory had no External Secrets Operator release. Updated the project docs to distinguish the deployed bootstrap from the pending GitHub and monitoring identity integration.

Older entries describe the lab at the time of each check. The pre-install Ubuntu and PERC surveys are historical.

## 2026-11-09 — Verified cold startup with Ansible and iDRAC

Ansible retrieved the iDRAC login from AWS, confirmed the chassis was off, and powered it on. Proxmox took a few minutes to accept SSH. Its boot policy started VMs 201–203 automatically, so Ansible skipped the VM start commands and verified all three running. The web console returned HTTP 200 and Kubernetes reported the controller and both workers Ready after RKE2 finished starting.

## 2026-11-09 — Enabled iDRAC IPMI over LAN and verified graceful shutdown

An in-band IPMI check found that LAN channel 1 had access disabled. Verified its dedicated iDRAC IP and MAC, enabled channel access, and confirmed active and saved settings both reported access available. The factory login remains in AWS Secrets Manager at `rke2-proxmox/t410/idrac`.

The shutdown playbook retrieved the login from AWS and passed its read-only check. It then gracefully shut down VMs 203 and 202, followed by 201, verified that every guest had stopped, and requested Proxmox host poweroff. iDRAC independently reported that the T410 chassis was off.

## 2026-11-09 — AWS secret records and lab startup automation

Terraform created the four `rke2-proxmox/t410/` records in AWS Secrets Manager in `us-west-2`. The AWS CLI uploaded the Grafana and Argo CD bootstrap credentials, the read-only Proxmox exporter configuration, and the operator-confirmed iDRAC login. Each `AWSCURRENT` value matched the uploaded payload on readback. Terraform state holds record metadata and ARNs. The existing dashboard runtime Secrets and bootstrap files are still in use while workload identity and retrieval are wired.

Added the Ansible startup playbook. It reads the iDRAC login from AWS, powers on only if the chassis reports off, waits for Proxmox SSH and guest autostart, then starts only stopped lab VMs. Local simulation covered read-only check mode, power-on, recovery of a missing VM, and a no-change rerun. A live read-only test retrieved the AWS credential but iDRAC did not establish the IPMI v2/RMCP+ session. No live power command was issued.

## 2026-11-09 — After-hours Proxmox and iDRAC shutdown automation

Added a separate Ansible playbook and power inventory example. The play checks iDRAC chassis status from the control machine, shuts down the workers and then the controller through Proxmox, and verifies that all guests are stopped before scheduling host poweroff. iDRAC confirms the final chassis state.

Verified the live guest names and the installed `qm shutdown` options over SSH. A local simulation passed check mode, the worker-timeout guard, ordered shutdown, and an already-off rerun. Live iDRAC authentication and chassis shutdown were still untested at this stage. The later live shutdown entry records the successful verification.

## 2026-11-09 — RKE2, Argo CD, and T410 monitoring verified

All three Ubuntu 24.04.5 guests reported `Ready` on RKE2 `v1.36.6+rke2r1`. Two workers’ leases changed after cloud-init. Verified their identities via unique IPv6 link-local addresses, corrected the inventory, and removed the stale worker registration before the correct worker joined. Imported the checksummed RKE2 release bundle to avoid unavailable registry tags.

Applied the Hello World manifests and installed Argo CD chart `10.16.0` and kube-prometheus-stack chart `89.2.0` directly with Helm. Verified HTTP 200 for the Argo CD UI and the Hello World page. Logged into Grafana and opened the provisioned **Dell T410 / Proxmox** dashboard. Prometheus returned `pve_up=1` for `node/pve` and `qemu/201`, `qemu/202`, and `qemu/203`. A second run of the checked-in Ansible playbook reported zero changes and zero failures on all three guests. The GitOps validation script rendered the Hello World, T410 exporter overlay, and monitoring chart.

Exporter 3.10.1 rejected the Proxmox 7.4 certificate with `Missing Authority Key Identifier`. The T410 overlay pins exporter 3.4.7 and mounts the Proxmox CA. The working scrape retains certificate verification and uses a privilege-separated `PVEAuditor` token. This bootstrap uses private Mac files and Kubernetes runtime Secrets. At bootstrap, GitHub reconciliation and AWS integration were pending. The AWS records and values were created later. GitHub reconciliation and the monitoring IAM/OIDC and External Secrets Operator integration remain pending.

## 2026-11-09 — Why the T410 runs Proxmox VE 7.4

The operator chose 7.4 after discussing the older Xeon hardware and Linux 5.x with Gemini. Proxmox’s release notes confirm that 7.4 shipped with Debian 11.6 Bullseye and Linux 5.15 by default. Intel identifies the Xeon X5660 as Westmere-EP. We have no vendor validation record for this CPU specifically. On this T410, the 7.4-1 installer completed and the installed 7.4-3 host booted kernel `5.15.102-1-pve`. The 9.2-1 attempts had USB I/O and SquashFS errors, so those attempts did not establish a CPU or kernel incompatibility. [Proxmox 7.4 release notes](https://proxmox.com/en/about/company-details/press-releases/proxmox-virtual-environment-7-4) [Intel Xeon X5660 specifications](https://www.intel.com/content/www/us/en/products/sku/47921/intel-xeon-processor-x5660-12m-cache-2-80-ghz-6-40-gts-intel-qpi/specifications.html)

Proxmox VE 7 is past vendor support. The current BPG provider excludes 7.x, so the working VM provisioning path for this host is the project’s native `qm` script. Terraform continues to define the AWS monitoring identity independently. Moving the VM lifecycle to Terraform requires a supported Proxmox/provider pairing and validation of guest import, affinity, and host NUMA memory binding. [Proxmox support lifecycle](https://forum.proxmox.com/threads/proxmox-ve-support-lifecycle.35755/) · [BPG compatibility](https://github.com/bpg/terraform-provider-proxmox#compatibility)

## 2026-11-09 — SSD-backed RKE2 guests and live NUMA verification

SSH with the operator key authenticated to the previously verified Proxmox host. `pvesm status`, `pvs --noheadings -o pv_name,vg_name`, `udevadm info --query=property --name=/dev/sda`, and `/etc/pve/storage.cfg` confirmed that `local-lvm` uses thin pool `pve/data` on SSD partition `/dev/sda3`, with SSD serial `36a4badb02ea338002a64e4f911e7223a`. The backup HDD was excluded. `/dev/kvm` was present. Linux reported `32977252 kB` on host NUMA node 0 and `32949792 kB` on node 1. The `thread_siblings_list` files confirmed the worker sibling pairs.

Used the native Proxmox `qm` and cloud-init path because the installed 7.4 release is outside the intended Terraform provider support matrix. The Ubuntu 24.04 AMD64 cloud image matched the published SHA-256 `04e8f2461a16a44e78a370284471f29616cdd9baf1893df25807b71f985b6c94`. All three guests booted with 64 GiB thin-provisioned disks and VirtIO NICs on `vmbr0`. Enabled start-on-boot in server/worker order. DHCP addresses are observations and should be reserved before relying on them across reboots.

| VM | Observed IPv4 | Allowed CPUs on every `CPU */KVM` thread | Guest RAM mapping sample |
| --- | --- | --- | --- |
| 201, server | `192.168.12.221` | `0,2,4,6` | `bind:0 N0=927232` |
| 202, worker 1 | `192.168.12.222` | `1,3,13,15` | `bind:1 N1=575488` |
| 203, worker 2 | `192.168.12.223` | `5,7,17,19` | `bind:1 N1=496640` |

Read `/proc/<qemu-pid>/task/*/status` for thread affinity and `/proc/<qemu-pid>/numa_maps` for the bound RAM mapping. Counts are resident 4 KiB pages at sampling time. Some `iou-wrk-*` threads allowed all logical CPUs on the assigned socket. These checks do not establish exclusive CPU ownership or prove locality under sustained load.

The Rancher stable channel resolved to RKE2 `v1.36.6+rke2r1`. The installer succeeded, but startup hit unavailable Docker Hub image tags. Downloaded the official release bundle and verified SHA-256 `a9e5562b2ee450fa99474640fafd8a874a8012a205d98b12a0e19fd052ae60ac` before staging it for RKE2 import. GitHub GitOps and AWS Secrets Manager wiring still require the repository and public issuer inputs.

## 2026-11-09 — Proxmox host online

The Proxmox VE 7.4-1 installer completed on the T410. The authenticated dashboard and host console report `pve-manager/7.4-3`, kernel `5.15.102-1-pve`, node `pve`, management bridge `vmbr0` at `192.168.12.168/24`, and active `local` and `local-lvm` storage. No VMs were listed. The host reports two NUMA nodes with the same even/odd logical CPU grouping as the Ubuntu survey, and `qm help set` lists affinity and NUMA options. Live guest placement still needs validation.

The Mac verified the new SSH host fingerprint against the authenticated web console. No existing key authenticated as root. VM provisioning and the RKE2 guest playbook remain pending. The current BPG Terraform provider excludes Proxmox VE 7.x, so select and validate the deployment path before provisioning. [BPG support matrix](https://github.com/bpg/terraform-provider-proxmox#compatibility)

## 2026-11-09 — Installer media failure and off-host backup

The T410 booted the Proxmox VE 9.2-1 Kingston installer. The rear-port attempt logged a USB reset and disconnect, read errors on the installer device, and SquashFS failures before disk selection. The front-port retry hung at initial ramdisk load. The front LCD showed a PERC battery failure warning during the retry.

After booting Ubuntu, read-only MegaCLI status reported the PERC battery Optimal and fully charged and both virtual disks Optimal. Both current policies reported write-back with no write cache if the battery is bad. The controller log includes pending battery relearn messages and reported normal battery temperature and capacity above threshold at initialization. The LCD warning remains unresolved. Ubuntu did not detect an optical drive.

Copied the curated HDD backup to a private, 174 MiB compressed archive on the Mac. Verified gzip integrity, checked the archive listing for both home directories and the backup status file, and created and verified a SHA-256 checksum. A GnuPG runtime socket was omitted by tar. No internal disk was formatted.

## 2026-11-09 — iDRAC discovery and LAN access

The T410 exposed the Dell iDRAC6 controller over its local IPMI interface. Temporary Ubuntu IPMI tools reported firmware 2.90, dedicated NIC mode, and MAC `84:2b:2b:46:57:3d`. The controller initially used static IPv4 `192.168.0.120`, outside the home LAN. Changed the iDRAC IPv4 source to DHCP. The router leased `192.168.12.170`. Verified the MAC and HTTPS login response from the Mac, including through a private SSH tunnel.

Authenticated console and Virtual Media access are pending. The approved Proxmox target is PERC target 0, the SSD. The HDD holds the verified file backup.

## 2026-11-09 — Curated SSD backup before Proxmox

The selected Proxmox target is the 2 TB SSD, PERC target 0, `ID_SERIAL=36a4badb02ea338002a64e4f911e7223a`. The active Ubuntu installation remains on that disk. The 698.1 GiB HDD is the backup destination and must be excluded from the installer.

Created `/t410-curated-backup-20261109-051051` on the HDD ext4 filesystem (UUID `69ea3768-c7fe-4d2b-943a-d7bc97c79f34`). It uses 386 MiB and contains selected home and root files, source projects, configuration, and package and disk inventories. The backup is root-readable and may contain private credentials. The adjacent `exclusions.txt` records the filtered paths, including old Kubernetes and Docker runtime data, caches, downloaded models and installers, and Python virtual environments. The superseded partial full-system copy was removed.

An rsync checksum comparison returned no differences for the selected files, and a sample restore matched the source. Both Docker units were stopped afterward. No active Time Machine share or configured Mac destination was found during the checks. This is a file backup on the same server. Proxmox has not been installed.

## 2026-11-09 — PERC physical disk and battery inventory

Installed Broadcom MegaCLI 8.07.14 on the T410 under `/opt/MegaRAID/MegaCli` with a wrapper at `/usr/local/sbin/MegaCli64`. Ubuntu Jammy ncurses and tinfo ABI 5 libraries were extracted from signed Ubuntu packages and kept private to the utility.

Read-only commands over SSH were `sudo MegaCli64 -PDList -aALL -NoLog`, `sudo MegaCli64 -LDInfo -Lall -aALL -NoLog`, `sudo MegaCli64 -CfgDsply -aALL -NoLog`, and `sudo MegaCli64 -AdpBbuCmd -GetBbuStatus -aALL -NoLog`. All four returned MegaCLI exit code `0x00`.

| PERC virtual disk | Physical disk | Media | Controller state |
| --- | --- | --- | --- |
| VD 0 / target 0, 1.818 TiB, Ubuntu root | Enclosure 32 slot 0, WDC WDS200T2B0A-00SM50 | SSD | Optimal, one-disk RAID 0 |
| VD 1 / target 1, 698.125 GiB, older filesystem | Enclosure 32 slot 1, Hitachi HDS721075KLA330 | HDD | Optimal, one-disk RAID 0 |

Both drives were online with zero reported media errors and predictive failures. The controller battery was Optimal and fully charged, and both virtual disks reported write-back caching. Linux marked both logical disks rotational, so the PERC inventory supersedes that flag for physical media. The drives are separate and neither virtual disk has redundancy. Boot selection and backups remain unverified.

The smaller HDD remains the proposed Proxmox target if preserving Ubuntu in place is the priority. For SSD-backed RKE2 and etcd, the larger disk is the faster candidate once the Ubuntu and Docker data have a verified off-host backup and the disk is explicitly cleared for reuse.

## 2026-11-09 — Pre-install storage survey

Read-only checks over SSH used `lsblk`, `blkid`, `sfdisk -d`, `udevadm info`, `df`, `du -x`, `findmnt`, `dumpe2fs -h`, `debugfs -R` without write mode, and `docker inspect` for mounted volumes.

| Logical disk | Stable PERC serial | Observed contents |
| --- | --- | --- |
| 1.8 TiB, currently `/dev/sda` | `36a4badb02ea338002a64e4f911e7223a` | Active Ubuntu root and EFI partition. Root uses about 80 GiB, including about 54 GiB under `/home`. Active Docker volumes are on this filesystem. |
| 698.1 GiB, currently `/dev/sdb` | `36a4badb02ea33800ff00008207f4ce48` | Unmounted disk with an EFI partition and an older ext4 system filesystem. The latter was last mounted at `/mnt/700g` and contains `/home/user` and `/home/bk`. The superblock reports approximately 81 GiB of allocated blocks, including filesystem overhead. |

Both devices are PERC H700 logical disks. Physical member count, RAID levels, and controller health remain unverified. The short udev `ID_WWN` value was identical for the two devices. Use the full `ID_SERIAL` to distinguish them and confirm the match in the installer environment.

Proposed target is the 698.1 GiB logical disk after a verified off-host backup. Use ext4/LVM and preserve the active Ubuntu logical disk as a boot fallback. A successful file restore, verified PERC health and boot configuration, and explicit selection of the intended disk are prerequisites to installation. No backup or disk changes were made during the survey.

## 2026-11-09 — Retired the legacy T410 k3s cluster

- Verified that the T410 was running Ubuntu and a single-node k3s cluster with Argo CD. Kubernetes reported no persistent volumes or claims. The custom k3s install had no bundled uninstall script.
- Stopped and removed the cluster, including Argo CD, the datastore, runtime files, pod logs, k3s configuration, and its systemd service. Removed the k3s network interfaces. Separate Docker containers were still running after removal.
- Remaining host firewall chains were left in place because deleting rules by prefix could affect unrelated Kubernetes workloads running in Docker. The legacy Argo CD tunnel became unavailable after cluster removal.
- Bare-metal Proxmox, the RKE2 VMs, and the Grafana and Argo CD endpoints are pending. Monitoring will be deployed only on RKE2.

## 2026-11-09 — Terraform-managed AWS identity for monitoring secrets

- Added a separate Terraform root for the IAM OIDC provider and role. Trust is restricted to the monitoring service account and STS audience. The role can read only the two configured Secrets Manager ARNs, with optional KMS decryption restricted to those secrets.
- Added Terraform output for the ESO service account, namespace-scoped SecretStore, and two ExternalSecrets. Argo CD syncs the generated references separately from the monitoring apps. Git and Terraform carry identifiers while AWS stores the values.
- Documented off-host OIDC discovery and state, bootstrap order, and rebuild and rotation steps. Terraform formatting, schema validation, and two mocked plan checks passed. Live federation and secret sync are pending site-specific setup.

## 2026-11-09 — GitOps monitoring for the T410

- Added manually synced Argo CD Applications for Hello World, the Proxmox VE exporter, and the pinned Prometheus/Grafana chart. The exporter uses a read-only Proxmox token provided through a Kubernetes Secret. Grafana credentials are also supplied separately.
- Added a portable CI check that renders both Kustomize apps and the Helm chart without lab credentials. Git holds the desired configuration. Argo CD owns workload delivery while Terraform and Ansible retain responsibility for provisioning and guest setup.
- The monitoring chart starts with one Prometheus replica, a 60-second Proxmox scrape interval, and ephemeral storage. The [monitoring runbook](apps/monitoring/README.md) covers bootstrap, TLS, sync order, persistence, and verification.
- Local rendering was verified. A Git repository URL, reachable Proxmox endpoint, and live RKE2/Argo CD setup are needed for deployment and metrics validation.

## 2026-11-09 — VS Code agent setup

Linked the VS Code quick start from the README and documented how to start a session, select a built-in agent, and use the shared project instructions.

## 2026-11-09 — Agent workflow and Hello World smoke test

Added shared agent instructions, Terraform and Ansible task briefs, and an optional Bedrock review example. Added a static HTTP smoke app with a Kubernetes Deployment and ClusterIP Service. Its manifests rendered locally with kubectl Kustomize. Deployment and cluster HTTP checks are pending.

## 2026-11-09 — Revised VM sizing for NUMA locality

- Kept 4 vCPU on all three VMs and 16 GiB RAM on the controller. Reduced each worker from 16 GiB to 12 GiB, bringing guest RAM from 48 GiB to 40 GiB.
- Updated the proposed placement to bind the controller to host NUMA node 0 and both workers to node 1. The workers total 24 GiB on node 1, leaving about 7.4 GiB before host and VM overhead. Each worker's proposed CPU mask uses two separate physical cores with both Hyper-Thread siblings.
- Updated the project overview, architecture diagram, and Ansible guest guide. The CPU masks and memory binding are pending Proxmox runtime validation.

## 2026-11-09 — T410 survey and RKE2 lab design

The project was renamed from `k3s-ansible` to `rke2-proxmox`. Added a project overview and a proposed Proxmox/RKE2 architecture. Reworked the former README into a guest configuration guide and kept the original text in [LEGACY-K3S.md](LEGACY-K3S.md). The existing playbooks, inventory, variables, and templates were preserved.

### SSH survey

The first network-restricted attempt returned `ssh: connect to host t410 port 22: Operation not permitted`. The authorized retry reached `t410`, and noninteractive `sudo -n` succeeded for the privileged reads below. Commands were read-only. Outputs are excerpts from the observed Ubuntu host.

```sh
ssh -o BatchMode=yes -o ConnectTimeout=7 t410 '
  hostname; grep PRETTY_NAME /etc/os-release
  lscpu
  lscpu -e=CPU,NODE,SOCKET,CORE,ONLINE
  for f in /sys/devices/system/cpu/cpu[0-9]*/topology/thread_siblings_list; do
    cat "$f"
  done | sort -Vu
  for n in /sys/devices/system/node/node[0-9]*; do
    echo "$n"; cat "$n/cpulist" "$n/distance"; grep MemTotal "$n/meminfo"
  done
  free -h
  lsblk -e7 -o NAME,SIZE,TYPE,MODEL,ROTA,FSTYPE,MOUNTPOINTS
  findmnt -n -o SOURCE,FSTYPE /
  ip -br link show eno1; ip -br link show eno2
  ip -br -4 addr show eno1; ip -4 route show default
  cat /sys/class/net/eno1/speed
  ls -l /dev/kvm; lsmod | grep "^kvm"
  command -v pveversion || echo "pveversion not found in PATH"
  systemctl is-active k3s
'
```

```text
t410
PRETTY_NAME="Ubuntu 24.04.1 LTS"
Architecture: x86_64
CPU(s): 24
On-line CPU(s) list: 0-23
Model name: Intel(R) Xeon(R) CPU X5660 @ 2.80GHz
Thread(s) per core: 2
Core(s) per socket: 6
Socket(s): 2
Virtualization: VT-x
NUMA node(s): 2
NUMA node0 CPU(s): 0,2,4,6,8,10,12,14,16,18,20,22
NUMA node1 CPU(s): 1,3,5,7,9,11,13,15,17,19,21,23
Vulnerability Itlb multihit: KVM: Mitigation: VMX disabled
/sys/devices/system/node/node0
0,2,4,6,8,10,12,14,16,18,20,22
10 20
Node 0 MemTotal:       33023384 kB
/sys/devices/system/node/node1
1,3,5,7,9,11,13,15,17,19,21,23
20 10
Node 1 MemTotal:       32903928 kB
               total        used        free      shared  buff/cache   available
Mem:            62Gi       4.0Gi        50Gi       582Mi       9.8Gi        58Gi
Swap:          2.0Gi          0B       2.0Gi
```

The CPU table mapped socket 0 to node 0 and socket 1 to node 1. The sysfs sibling lists were `0,12`, `1,13`, `2,14`, `3,15`, `4,16`, `5,17`, `6,18`, `7,19`, `8,20`, `9,21`, `10,22`, and `11,23`. The CPU flags included `vmx` and `ept`. There are 12 physical cores and 24 logical CPUs.

```text
NAME     SIZE TYPE MODEL     ROTA FSTYPE
sda      1.8T disk PERC H700    1
sdb    698.1G disk PERC H700    1
/dev/sda3 ext4
eno1: UP, LOWER_UP, 192.168.12.168/24
eno2: DOWN, NO-CARRIER
default via 192.168.12.1 dev eno1 proto dhcp src 192.168.12.168 metric 100
1000
crw-rw----+ 1 root kvm 10, 232 Nov  8 16:36 /dev/kvm
kvm_intel             487424  0
kvm                  1404928  1 kvm_intel
pveversion not found in PATH
active
```

The `1000` is the observed `eno1` link speed in Mb/s. The last line is the k3s service state. A separate `ip -4 route` read showed existing local networks `10.42.0.0/24` (CNI), `172.17.0.0/16` (Docker), and `172.19.0.0/16` (Docker bridge).

### Privileged checks

```sh
ssh -o BatchMode=yes -o ConnectTimeout=7 t410 '
  sudo -n dmidecode -s system-product-name
  sudo -n dmidecode -s bios-version
  sudo -n dmidecode -t memory |
    grep -E "Error Correction Type:|^[[:space:]]+(Size|Locator|Bank Locator|Speed|Configured Memory Speed):"
  sudo -n lspci -nn | grep -Ei "ethernet|raid"
  sudo -n dmesg | grep -E "DMAR: Intel|kvm_intel:"
  for c in perccli storcli MegaCli megacli; do command -v "$c"; done
'
```

```text
PowerEdge T410
1.4.7
Error Correction Type: Multi-bit ECC
DIMM_A1, DIMM_A2, DIMM_A3, DIMM_A4: 8 GB each
DIMM_B1, DIMM_B2, DIMM_B3, DIMM_B4: 8 GB each
Bank Locator: Not Specified
Speed: 1333 MT/s
01:00.0 Ethernet controller: Broadcom NetXtreme II BCM5716 Gigabit Ethernet [14e4:163b]
01:00.1 Ethernet controller: Broadcom NetXtreme II BCM5716 Gigabit Ethernet [14e4:163b]
05:00.0 RAID bus controller: Broadcom / LSI MegaRAID SAS 2108 [1000:0079]
DMAR: Intel(R) Virtualization Technology for Directed I/O
kvm_intel: VM_EXIT_LOAD_IA32_PERF_GLOBAL_CTRL does not work properly. Using workaround
```

The DIMM lines group identical results from the eight slots. SMBIOS reports 64 GiB of populated DIMMs in the A and B slot groups. The speed is the reported DIMM rating. Linux reported about 31.49 GiB and 31.38 GiB usable on nodes 0 and 1 respectively. Use the kernel's node and CPU map for VM placement. The firmware output did not supply DIMM bank identifiers or establish a slot-to-Linux-node mapping.

### Checks still open

| Check | Status |
| --- | --- |
| Physical drive models, RAID levels, member and battery health, write latency | The OS exposed PERC logical disks. None of the queried RAID utilities resolved on PATH. The physical layout, health and performance remain unverified. |
| Proxmox boot, drivers, and accelerated VM execution | Ubuntu was running and `pveversion` was unavailable on PATH. No Proxmox boot or VM test was performed. The ITLB status line and the loaded KVM driver warrant a runtime acceleration check. |
| Proxmox affinity, NUMA binding and guest performance | No VM settings or running QEMU threads were observed. The proposed allocation requires validation after installation. |
| Secondary NIC uplink and lab VLAN | `eno2` showed no carrier. Switch/VLAN configuration and connectivity were outside the SSH survey. |

## 2026-11-12 — Bamboo/GHCR script preparation

- Added `ci/bamboo-build.sh` and `ci/deck.Dockerfile` for optional BuildKit topic-image publishing, with separate registry credentials and explicit inputs. Existing tutorial pairs continue to deploy JSON ConfigMaps through their individual Argo Applications.
- Added `ci/ghcr_cleaner.py`: preview by default, exact package selection, conservative tag/age retention and live Kubernetes image protection. No package deletion performed.
- Python compilation, four retention/dependency tests, shell syntax checks, and Bamboo/portal manifest rendering passed. Peer review found and resolved build-output and OCI index-child retention issues. GitHub CLI repository access verified for considerable; its token still reported no package scopes. The device authorization page was reached, but its Authorize button remained disabled. Image publishing and live cleanup access are unverified.
- Added the Bamboo tutorial and ten cards as a thirteenth independent topic. Bamboo trial installation, licensing and end-to-end image promotion remain outstanding; these preparation scripts do not claim a working Bamboo server.

- Published commits `b119f47` and `c7c6456` to the private repository. Argo reported the Bamboo topic and portal Synced/Healthy; a live HTTP check returned four sections and ten cards. Prepared the worker 2 Bamboo home with Ansible, verified 53 GiB free, and applied the trial server Application; PVC bound. Added a reviewed, render-tested digest promotion helper. Bamboo subsequently reached Synced/Healthy with its PVC bound and container running. HTTP through the local port-forward returned “Bamboo setup wizard - Atlassian Bamboo” at http://127.0.0.1:18446/. Activation and an end-to-end build still require a license, build-agent configuration and scoped registry access.

### 2026-11-13 live recovery and retirement checks

Through the IPv6 link-local controller path, verified thirteen BusyBox topic Deployments and the nginx portal. Proxmox had all three VMs running, but guest IPv4 DHCP expiry left workers NotReady. Controller `ip -brief address` showed only IPv6 on eth0 while netplan still used DHCP. Restored the documented guest IPv4 addresses through verified IPv6 SSH and changed `ansible/wifi-guests.yml` to static addresses, retaining the routed gateway, DNS and rollback protection. Controller Ansible checks passed, including external HTTPS. All three nodes returned to Ready. Ansible completed on each guest with default-route and external HTTPS/DNS checks passing and rollback timers cancelled. Router DHCP exclusions/reservations for `.221–.223` remain unverified.

Applied the standard `apps/tutorials/bamboo` source to the live Argo Application. Deleted the unused Bamboo server Application, Deployment, Service, project and project-scoped repository Secret. Retained the evaluation home PVC/PV and worker directory to avoid deleting stored data. Removed the old server manifests/bootstrap playbook, generated release and special release-render script from Git. Historical Actions run records above describe the earlier experiment, not the current deployment.

Final live checks: `tutorial-bamboo`, `tutorial-github-actions` and `tutorial-portal` were Synced/Healthy. Bamboo followed `apps/tutorials/bamboo` directly. Portal HTTP routes returned five sections and fourteen paired cards with the corrected standard-deployment explanation. The `bamboo` namespace retained only its Bound evaluation-home PVC, with no server Deployment/Pod/Service. Local rendering passed for all tutorial overlays, and peer review checked the runtime documentation, source-path switch and static-address fix.

During live rollout, nginx attempted to initialize its built-in proxy temporary directory on the read-only root filesystem despite having no proxy routes. Restored its temporary-path setting under the writable /tmp volume. The previous healthy pod continued serving static assets while the new pod was corrected; Traefik topic routing and verified HTTPS remained functional.

Final ingress checks (2026-11-13): certificate-verified HTTPS on `192.168.12.135:443` returned the UI, JavaScript, CSS, catalog and correct JSON IDs for all thirteen topics; unknown API IDs and extra suffixes returned 404. HTTP returned 308 to the same HTTPS path. The corrected static portal rolled out, passed `nginx -t`, and returned 404 for a direct /api/bamboo request. All three RKE2 nodes and Traefik pods were Ready. Portal was Synced/Healthy; routing was Synced/Progressing solely because bare-metal hostPort/ClusterIP ingress status has no LoadBalancer address, as documented in the runbook. No health check was disabled. Ansible bootstrap --check passed with zero changes, and the Proxmox forwarding rerun reported zero changes. Peer review identified and resolved the check-mode guard, secret-count/lesson drift and old portal-forward instructions. No private key was committed or written to Proxmox.
