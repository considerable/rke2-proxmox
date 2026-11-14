# rke2-proxmox agent instructions

Read [ARCHITECTURE.md](ARCHITECTURE.md) for the target layout, [CHANGELOG.md](CHANGELOG.md) for measured hardware, and [ANSIBLE.md](ANSIBLE.md) for guest configuration. Keep those docs and the README consistent with implementation changes.

## Runtime facts: read before answering infrastructure questions

Read [RUNTIME.md](RUNTIME.md). Tutorial workloads run in RKE2 Ubuntu VMs on T410/Proxmox (`pve.lan`), not Mac Docker Desktop. Topics use Docker Hub BusyBox; the portal uses Docker Hub nginx. Lesson/card JSON is deployed through ConfigMaps, not custom GHCR images. Check `gitops/tutorials.yaml`, `apps/tutorials/deck-base/resources.yaml`, and `apps/tutorials/portal/resources.yaml` before answering image/deployment questions. Use the remote kubeconfig to inspect live state; a missing localhost tunnel is not evidence that the cluster is local or absent. Bamboo uses its direct topic overlay, like all other tutorials. Traefik terminates tutorial TLS and routes /api/<topic> directly to topic Services. Portal nginx serves static files only; never restore its old proxy map. Read apps/tutorials/ingress/README.md before changing routes or access instructions. Forward Traefik for full-app diagnostics; a portal-only port-forward has no API routing. Argo CD is exposed through the same HTTPS endpoint at /argocd/; its Helm overlay and ingress are owned by ansible/argocd-lan.yml, not an Argo self-management Application. The root README access table is the entry point for user URLs. The CI examples and optional GHCR scripts are not active publishers.

## Lab contract

- Use one Dell T410 running Proxmox VE, three Ubuntu x86-64 guests, one RKE2 server with embedded etcd, and two RKE2 agents. Each VM has 4 vCPU. The server has 16 GiB on host NUMA node 0. Each agent has 12 GiB on host NUMA node 1.
- Keep each worker's Hyper-Thread sibling pairs together. Use the live Proxmox placement map in ARCHITECTURE.md and reverify it after changes to firmware or CPU topology. Check host CPU affinity and memory binding separately.
- Use the native `qm` provisioning script on Proxmox VE 7.4. Ansible owns guest configuration and lab power operations. Terraform manages AWS secret records and defines monitoring IAM. Keep secret values in AWS and outside Terraform state.
- Preserve `inventory.ini`, `site-t410.yml`, `passwordless-sudo.yml`, `group_vars/`, and `templates/` as the existing bare-metal k3s automation. Use a separate inventory for RKE2.

The tutorial portal and decks live under `apps/tutorials/`. Keep each topic independently deployable. Keep lesson and flash-card claims aligned with verified lab behavior.

## Working rules

- Keep one writer per work item. Give another agent the diff and ask it to review specific risks. Treat model output as proposed code.
- Use pinned tool, provider, and RKE2 versions and verify provider fields against the selected provider's schema. Document any gap in CPU affinity or host NUMA binding. Avoid hidden provisioning via shell hooks.
- Supply site-specific inputs explicitly. Keep API tokens, SSH keys, kubeconfigs, join tokens, Terraform state, and local inventory out of shared prompts and version control.
- Draft and validate locally. Run Terraform formatting and validation, Ansible syntax checks, and Kubernetes manifest rendering as applicable. Review the Terraform plan separately before applying it.
- Get operator authorization before changing Proxmox, the existing Ubuntu/k3s host, or a Kubernetes cluster. Review and confirm the target inventory and Kubernetes context before deployment. Keep remote credentials out of the AI author's environment where practical.
- Record what passed and what still needs a live check. Keep a claim of NUMA locality conditional on measured QEMU CPU placement and memory residency.

See [AI-WORKFLOW.md](AI-WORKFLOW.md) for task briefs and a provider-neutral handoff.
