# Ansible guest configuration

Run Ansible from the control machine against the three provisioned Ubuntu VMs over SSH. The native Proxmox provisioning script creates the VMs. Ansible uses their verified addresses in a separate guest inventory. Cloud-init can bootstrap the SSH account, public key, and Python. CPU affinity, NUMA memory policy, disks, and the host bridge are Proxmox-side configuration. See [ARCHITECTURE.md](ARCHITECTURE.md).

## RKE2 guest workflow

The three Ubuntu 24.04 guests run RKE2 `v1.36.6+rke2r1`. The checked-in playbook staged the official checksummed release bundle to avoid missing registry tags. A repeat run reported zero changes on all three nodes.

The target inventory has one 4-vCPU, 16 GiB server and two 4-vCPU, 12 GiB agents. These allocations are set during VM provisioning.

1. Create a guest inventory with separate server and agent groups, stable addresses, unique hostnames, and an SSH account with controlled privilege escalation.
2. Verify the guest prerequisites before deployment. The playbook installs the same pinned RKE2 release and checksummed image bundle on all nodes.
3. Configure the server and its API address, including its TLS SAN. Start `rke2-server` and wait for it to write the agent token.
4. Configure the two agents with the server's registration endpoint and join token. The playbook reads the join token from the controller and suppresses sensitive task output. Start `rke2-agent` and wait for both nodes to become Ready.
5. Verify node readiness, DNS and cross-node networking, secure administrator kubeconfig access, and convergence on a second Ansible run.

The Proxmox VE 7.4 host currently uses [native VM provisioning](proxmox/provision-pve7-guests.sh). For a rebuild, stage the checksummed Ubuntu image as `noble-server-cloudimg-amd64.img` and the operator’s public SSH key as `operator.pub` under `/root/rke2-lab` on Proxmox. Run the host script with `server` and then `workers`. It verifies the SSD and datastore and refuses occupied VM IDs. The `worker-1` and `worker-2` targets can create an individual missing guest after inspecting any partial creation. The [inventory example](ansible/inventory.ini.example) reflects the observed DHCP leases. Verify or reserve the addresses before applying, especially the server address used for agent registration. From the project directory, using a private inventory and verified guest SSH host keys:

```sh
ansible-playbook -i /path/to/private-inventory.ini ansible/site.yml
```

The playbook reads the RKE2-generated agent token over privileged SSH and suppresses it in Ansible output. If the AWS monitoring identity is being enabled on a rebuild, configure the chosen public service-account issuer in an operator-managed `/etc/rancher/rke2/config.yaml.d/` drop-in before starting the server. Keep site overrides in drop-ins because Ansible manages the base file.

Use the installed release's [RKE2 quick start](https://docs.rke2.io/install/quickstart) and [requirements](https://docs.rke2.io/install/requirements) when implementing the playbooks.

## Optional AWS EC2 guests

[The separate EC2 Terraform root](terraform/rke2-ec2/README.md) is code-only and has not been applied. It requires an existing VPC/subnet, a pinned Ubuntu 24.04 x86_64 AMI, an existing key pair, and explicit server/worker instance types. It creates private addresses and no public IPs. The subnet must already provide outbound package/registry access and, if used, Systems Manager connectivity. SSH and Kubernetes API ingress remain closed unless trusted operator CIDRs are supplied.

After a reviewed Terraform apply, take the three private IPs from its output and place them in a private copy of [inventory-ec2.ini.example](ansible/inventory-ec2.ini.example). Ansible still needs a private route (such as VPN) to SSH; the attached SSM role does not automatically configure Ansible's connection plugin. The existing [RKE2 site playbook](ansible/site.yml) can then configure the same one-server/two-agent cluster. Keep the Proxmox and AWS inventories separate. See the [EC2 deployment runbook](terraform/rke2-ec2/README.md) for validation, access, and plan review.

## Start the lab

Run [start-lab.yml](ansible/start-lab.yml) from the Mac with Ansible, `ipmitool`, and an AWS CLI identity authorized to read `rke2-proxmox/t410/idrac` in `us-west-2`. Use the verified iDRAC address and Proxmox SSH key from the shutdown setup.

```sh
ansible-playbook -i ansible/power.ini.example ansible/start-lab.yml --check
ansible-playbook -i ansible/power.ini.example ansible/start-lab.yml
```

The playbook reads chassis state, powers on an off chassis, waits for authenticated Proxmox SSH, and gives the existing VM autostart configuration time to run. It starts any remaining stopped lab VMs with the controller first, then verifies all three are running. Check mode reads iDRAC status and inspects Proxmox if it is already on. It skips power changes. To check Kubernetes readiness separately, use `kubectl get nodes` with the lab kubeconfig.

IPMI over LAN is enabled on the T410. The AWS-backed read-only iDRAC check and the complete shutdown sequence passed on the live host. Live cold startup passed with Proxmox autostarting all three VMs. The manual VM start fallback was verified in simulation.

## After-hours shutdown

Run [shutdown-lab.yml](ansible/shutdown-lab.yml) from the Mac or another machine that will stay on. It uses SSH and native Proxmox commands for a graceful shutdown, with iDRAC IPMI used for status checks before and after. It stops workers 203 and 202 before controller 201, checks that all VMs and containers are stopped, schedules host poweroff, and waits for iDRAC to report the chassis off. A guest shutdown failure blocks host poweroff.

The control machine needs Ansible, `ipmitool`, and an AWS CLI identity authorized to read `rke2-proxmox/t410/idrac` in `us-west-2`. The private inventory should be based on [power.ini.example](ansible/power.ini.example). Verify or reserve the dedicated iDRAC address before use, enable IPMI over LAN if necessary, and use the verified Proxmox SSH host key. The play retrieves the iDRAC login from AWS before checking chassis status. The example uses configurable IPMI cipher suite 3 on the management LAN.

From the project root:

```sh
ansible-playbook -i ansible/power.ini.example ansible/shutdown-lab.yml --check
ansible-playbook -i ansible/power.ini.example ansible/shutdown-lab.yml
```

Use your private inventory path if the example addresses or accounts differ. Run the second command only when ready to power down. If iDRAC status fails, fix management access and rerun the check. The VMs are configured to start automatically on the next host boot.

## Bootstrap Headlamp

[headlamp.yml](ansible/headlamp.yml) targets the local control machine, verifies the T410 kubeconfig, registers the private repository when supplied a read-only deploy key, and bootstraps the Headlamp Argo CD Application. [headlamp-lan.yml](ansible/headlamp-lan.yml) adds HTTPS forwarding on Proxmox TCP 9443. [headlamp-login.yml](ansible/headlamp-login.yml) requests a temporary viewer token and copies it to the Mac clipboard. See [the dashboard runbook](apps/headlamp/README.md) for the commands.

## Existing automation

The legacy k3s cluster was removed from the T410. The files below are historical and would recreate the legacy deployment if run.

The checked-in [inventory](inventory.ini) points at the physical `t410`. The [site playbook](site-t410.yml), [variables](group_vars/t410_hosts.yml), and templates configure k3s and Argo CD. [The sudo playbook](passwordless-sudo.yml) manages privilege escalation for that legacy host. Keep that inventory separate from any RKE2 guest inventory. Use [the RKE2 playbook](ansible/site.yml) for the Proxmox guests and keep the site-specific inventory outside version control.

The [original README](LEGACY-K3S.md) preserves the previous k3s runbook and design discussion verbatim, including historical status, access instructions, and Multipass and cloud plans.

## Whole-lab Wi-Fi backup

The Panda AC600 uses the MT7610U driver on `wlx9cefd5f8f4e7`. Systemd services installed by Ansible manage the wireless station and DHCP. Ethernet is preferred. Wi-Fi associates with the home router and currently has DHCP address `192.168.12.135`. Ansible reads `rke2-proxmox/t410/wifi` from AWS Secrets Manager. Terraform owns the secret record and the AWS CLI owns its value.

From the project root, using verified SSH host keys and your AWS CLI identity:

```sh
ansible-playbook -i ansible/network.ini.example -i ansible/inventory.ini.example ansible/wifi.yml
```

The workflow prepares Debian wireless tools, configures the host, and routes the guests through `192.168.12.168` one at a time. Each guest network change has a timed rollback which is cancelled after its gateway and IPv4 HTTPS checks pass. The first host setup can additionally arm a four-minute rollback with `-e arm_wifi_rollback=true`. The host cancels that rollback after Wi-Fi association, DHCP, and an explicit Wi-Fi HTTPS check succeed.

The host selector checks the wired carrier and public reachability about every ten seconds. Three failed checks select a healthy Wi-Fi path, and three successful wired checks restore Ethernet. Source routing separates the two interfaces on the same subnet. NAT is restricted to the three documented guest IPv4 addresses. Their router/DNS host route also goes through Proxmox during fallback.

```sh
# On Proxmox
cat /run/t410-wifi/mode.json
cat /run/t410-wifi/lease.json
systemctl status t410-wifi-routing.timer
```

The live test disabled `eno1` with automatic restoration armed, verified IPv4 HTTPS and DNS from Proxmox and all three guests through Wi-Fi, and then restored Ethernet. The manual test playbook is [test-wifi-failover.yml](ansible/test-wifi-failover.yml). Run it only with a private test inventory that targets Proxmox’s current Wi-Fi address and reaches the guests through an SSH proxy on that host.

This backs up the Ethernet path through the same home router and ISP. The implemented fallback routes IPv4. Direct LAN access to the guests and the wired Proxmox address can be interrupted while Ethernet is down. Use the current Wi-Fi address for Proxmox management during an outage. Existing network sessions may need to reconnect after the egress path changes.

The security mirror advertised WPA packages that returned HTTP 404. Bootstrap used the available signed Bullseye `wpasupplicant` package `2:2.9.0-21+deb11u2`. The preparation playbook accepts `wifi_wpa_package` for an explicit package choice. It normally requests the installed distribution package by name, allowing future security updates through normal package management.

## Tutorial deployment

All tutorial topics, including Bamboo, are reconciled directly by Argo from their source overlays. Ansible owns infrastructure configuration, not content releases. See [RUNTIME.md](RUNTIME.md) for image storage and live inspection. The earlier Bamboo server storage playbook was an evaluation experiment and is retired.

The Wi-Fi guest playbook now pins the three documented `/24` addresses and DNS server `192.168.12.1` while retaining the Proxmox gateway and automatic rollback. It previously left DHCP enabled; expiry during Wi-Fi-only operation removed guest IPv4 addresses and broke cluster communication. Reserve/exclude `.221–.223` in the router DHCP pool; this repository does not manage those router reservations.

## Tutorial ingress bootstrap

[ansible/tutorial-ingress.yml](ansible/tutorial-ingress.yml) reads or creates the dedicated certificate value in the Terraform-managed AWS secret record, applies the runtime TLS Secret, saves a public certificate for verification and registers tutorial Argo Applications. It suppresses secret output and removes temporary keys. [ansible/tutorial-ingress-lan.yml](ansible/tutorial-ingress-lan.yml) configures Proxmox native TCP sockets on 80/443 forwarding to Traefik on VM 201; it performs no TLS termination. See [the ingress runbook](apps/tutorials/ingress/README.md). Use an explicit expected API override for private tunnels. Ordinary content deployments still use Argo directly.

## Argo CD LAN access

`ansible/argocd-lan.yml` configures the existing pinned Argo Helm release for `/argocd` behind Traefik and applies its Ingress. It reuses existing values and the shared AWS-backed TLS store. See [the Argo runbook](apps/argocd/README.md); no browser port-forward is needed.

## Zensical portal

The portal init build is declarative Kubernetes configuration owned by Argo, not an Ansible shell provisioning hook. Author lessons as Markdown with Mermaid and regenerate the source bundle before pushing. Existing Ansible TLS/Proxmox forwarding remains the ingress bootstrap. See [the portal runbook](apps/tutorials/portal/README.md).
