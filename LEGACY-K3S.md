# k3s-ansible

An Ansible project to configure Ubuntu hosts and run k3s consistently across an existing Ubuntu host, Ubuntu VMs provisioned locally with Multipass, and future cloud environments.

Status: Ansible configuration is implemented and applied on `t410`. The k3s node is Ready, and all Argo CD pods are Running. A trusted source repository and a private route for the agent to reach Argo CD still need to be configured before the CI/CD agent can deploy.

## Goal

Replace the startup Bash scripts used by the reference project with reusable Ansible roles. Configure the existing Ubuntu host `t410` as the first k3s target, and provide an Ubuntu VM locally instead of the rancher/k3s Docker container, so the bare-metal, local, and future cloud hosts share the same configuration workflow.

Reference: https://gitlab.com/considerable/k3s-gitlabci-golang-demo

## Passwordless sudo on t410

The `passwordless-sudo.yml` playbook manages `/etc/sudoers.d/user` on `t410`, granting only the `user` account passwordless sudo. The file is validated with `visudo` before Ansible installs it.

Run it from this directory:

```sh
ansible-playbook -i inventory.ini passwordless-sudo.yml --ask-become-pass
```

The initial run needs an existing way for Ansible to become root, such as the account's current sudo password (prompted by `--ask-become-pass`) or SSH access as root. If `t410` does not resolve to the host on your network, replace `ansible_host=t410` in `inventory.ini` with its reachable hostname or IP address.

## Ubuntu host path: configure t410 to run k3s

This path configures k3s directly on the existing Ubuntu installation at `t410`; it does not create a VM. The Mac runs Ansible over SSH, while k3s and workloads run on `t410`. The Multipass path below remains a separate option for running k3s inside a local Ubuntu VM.

Run the playbook from this directory:

```sh
ansible-playbook -i inventory.ini site-t410.yml
```

Because `user` has passwordless sudo on `t410`, this command should not need `--ask-become-pass`. It checks that the target is Ubuntu 22.04 or newer, refuses to overwrite an unmanaged existing k3s service, configures the required kernel modules and network sysctls, then installs pinned binaries and the Argo CD chart from [group_vars/t410_hosts.yml](./group_vars/t410_hosts.yml). It does not configure firewall rules; ensure TCP 6443 is reachable only from trusted clients.

The playbook writes the human administrator kubeconfig to `~/.kube/t410-admin.yaml` on the Ansible control node with mode `0600`. This is a full cluster-admin credential: protect it, do not commit it, and do not give it to the CI/CD agent. The Argo CD server remains ClusterIP-only; use port forwarding for administration rather than exposing it publicly.

### Human and CI/CD access

- **Human:** use the administrator kubeconfig at `~/.kube/t410-admin.yaml` for unlimited Kubernetes access. Argo CD's built-in `admin` account is enabled for initial administration; retrieve its generated password from the `argocd-initial-admin-secret` in the `argocd` namespace and rotate it after first login.
- **Agent:** use the separate `ci-cd-agent` Argo CD account, not the administrator kubeconfig. Its Argo CD RBAC allows it to get, create, update, and sync Applications only in the `ci-cd` project. The project allows deployments only to the `ci-cd` namespace, denies cluster-scoped resources, and blocks Secrets, ServiceAccounts, Roles, and RoleBindings. The account cannot delete Applications, change projects, or read or change applications in other projects.
- By default, the AppProject allows no source repositories because none were provided. Add the trusted Git or Helm repository URLs to `argocd_agent_source_repos` in [group_vars/t410_hosts.yml](./group_vars/t410_hosts.yml) before expecting the agent to deploy Applications.
- CI/CD workloads execute code in the `ci-cd` namespace. Keep sensitive credentials out of that namespace and restrict TCP 6443 to trusted clients. AppProject restrictions limit what Argo CD accepts; they do not make untrusted workload code safe.
- Argo CD and Helm provide continuous delivery/deployment here; this playbook does not install a CI build/test runner. Run the agent inside the cluster or provide a private, authenticated route to Argo CD. The Argo CD service is intentionally not exposed publicly.

After the playbook succeeds, install the Argo CD CLI on the control node and use the admin login to generate an agent token. The token is printed once; store it in the CI/CD platform's secret store, not in this repository:

```sh
brew install argocd
kubectl --kubeconfig ~/.kube/t410-admin.yaml -n argocd get secret argocd-initial-admin-secret \
  -o jsonpath='{.data.password}' | base64 -D
```

In one terminal, start port forwarding and leave it running:

```sh
kubectl --kubeconfig ~/.kube/t410-admin.yaml -n argocd port-forward svc/argo-cd-argocd-server 8080:443
```

In another terminal, log in as the Argo CD administrator and issue the CI/CD token:

```sh
argocd login localhost:8080 --username admin --insecure
argocd account generate-token --account ci-cd-agent
```

The playbook configures a single-node k3s server, not a highly available cluster. Swap is left enabled if already configured; kubelet is explicitly told not to fail solely because swap is on.

What the playbook does:

1. Validate Ubuntu version and architecture; stop rather than replacing an unmanaged k3s service.
2. Load k3s-required kernel modules and apply the needed network sysctls without changing unrelated sysctl settings.
3. Install checksum-verified, pinned k3s and Helm binaries, configure the k3s systemd service, and wait for node readiness.
4. Install the pinned Argo CD Helm chart; configure the human administrator kubeconfig and restricted agent account/project.
5. Re-run the playbook to converge configuration; separately test workloads, network access, and agent allowed/denied actions.

### Kubernetes access and RBAC

Human and agent access use distinct identities and credentials; do not distribute the k3s administrator kubeconfig as a general-purpose credential.

- **Human access:** the playbook retrieves the k3s administrator kubeconfig for the human operator. This identity has full cluster access; its private key material must remain protected.
- **Agent access:** the playbook creates a separate Argo CD account with RBAC to create, update, and sync Applications only in the `ci-cd` project. An AppProject restricts those deployments to the `ci-cd` namespace and blocks cluster-scoped resources and selected sensitive namespace resource types.
- **Credential handling:** keep tokens, private keys, and kubeconfig material out of Git and logs; store the generated agent token in the CI/CD platform's secret store and rotate or revoke it when needed.
- **Limitations:** Kubernetes RBAC cannot constrain what code a workload executes. Keep sensitive data out of the agent's target namespace, limit trusted source repositories, and validate both allowed and denied agent actions before relying on the boundary.

The deployment uses a single human administrator and one CI/CD agent identity. External human identity providers, multiple operator groups, and additional agent workloads are not configured.

## Architecture

Recommended architecture: use Terraform for cloud infrastructure, Multipass for local Ubuntu VM provisioning, and shared Ansible roles over SSH for Ubuntu and k3s configuration everywhere. Treat the existing `t410` Ubuntu host as the first direct-to-host deployment path. Ansible can invoke the Multipass CLI through localhost tasks to provide a repeatable entry point for the separate local VM workflow.

Each environment hosts its own independent single-node k3s cluster. The Mac is the initial Ansible control host; it configures `t410` over SSH and can separately create a local Ubuntu VM that runs its own k3s cluster. Local and cloud guests share roles and an Ubuntu release, with architecture-specific images and binaries where needed.

### Why Multipass

Multipass is the recommended local default for this Ubuntu server automation project. Canonical provides command-line VM creation, Ubuntu image retrieval, and cloud-init support, which closely match the cloud VM provisioning workflow. On macOS it uses Apple's virtualization framework. Use Ubuntu ARM64 on the M2 Mac mini.

- Repeatable provisioning: define the Ubuntu release, CPU, memory, disk, and minimal cloud-init bootstrap as repository inputs instead of maintaining a manually prepared VM template.
- Consistent configuration: Multipass creates the machine; shared Ansible roles configure Ubuntu and install/manage k3s over SSH, just as they do for cloud VMs.
- Minimal bootstrap: use cloud-init only for the SSH user, authorized key, sudo access, and Python prerequisites. Keep k3s installation and ongoing configuration in Ansible.
- Simpler local integration: invoke the Multipass CLI from Ansible localhost tasks and use its instance information to build inventory. This integration must check existing instances and avoid recreating them on every run.

| Alternative | When to choose it |
| --- | --- |
| Lima | Prefer it when declarative VM configuration and support for multiple Linux distributions are priorities. |
| UTM | Keep it as an optional alternative when a graphical VM console and interactive VM management are useful. Automating creation/cloning requires integration with AppleScript and utmctl. |
| Parallels | Consider it for an interactive Ubuntu desktop; those desktop conveniences are less relevant to this server automation project. |

This recommendation prioritizes repeatable Ubuntu provisioning and Ansible integration, rather than claiming a performance advantage. Terraform remains the cloud provisioning tool; no local Terraform provider is required.

### Why Ansible

Ansible lets us describe how each Ubuntu machine should be configured and apply that configuration repeatedly. The Mac runs Ansible, connects to the VMs over SSH, and uses reusable instructions to prepare Ubuntu and manage k3s. For this project, the guests need SSH access and usually Python; they do not need a continuously running Ansible agent.

The main benefit is sharing the same configuration across local and cloud machines. Environment-specific details stay in variables, while common work stays in reusable roles. Well-written tasks check the current state before changing it: if a package is already installed or a configuration file is already correct, they leave it alone. This is called **idempotence**. It depends on how the tasks are written; Ansible does not automatically make every command safe to repeat.

| Term | In basic terms | Example in this project |
| --- | --- | --- |
| Control node | The computer running Ansible. | The M2 Mac mini. |
| Managed host | A machine Ansible configures. | An Ubuntu VM in Multipass or a cloud. |
| Inventory | The list of machines, their groups, and how to connect to them. | Group the VMs as local, AWS, Azure, GCP, and OCI; record their addresses and SSH users. |
| Facts | Information Ansible discovers about a machine, usually at the start of a play. | Ubuntu version, CPU architecture, memory, and network addresses. Facts help select the ARM64 or AMD64 k3s binary. |
| Variables | Values supplied to customize the instructions. | The desired k3s version, node name, and API address. Facts describe what exists; these variables can describe what we want. |
| Module | A tool Ansible uses to do one kind of work. | Manage packages, copy a file, or control a systemd service. |
| Task | One instruction that usually calls a module. | Ensure a required Ubuntu package is installed. |
| Role | A reusable bundle of tasks, defaults, templates, and related files for one responsibility. | An Ubuntu preparation role and a k3s installation/configuration role, reused across environments. |
| Play | A plan that selects a group of hosts and says which roles or tasks to run on them. | Apply the Ubuntu and k3s roles to every host in the k3s inventory group. |
| Playbook | A YAML file containing one or more plays. | First provision a local VM through tasks on the Mac, then configure the reachable Ubuntu guest. |
| Handler | A task triggered by a change, commonly used for restarts. | Restart k3s when its configuration changes, rather than on every run. |

A run works like this: **read inventory → select hosts in a play → connect and gather facts → apply roles and tasks using variables → run any notified handlers → report changes and failures**. A playbook can contain several plays, and facts can be disabled when they are not needed.

For example, inventory identifies the local Ubuntu VM, a play targets it, facts report that it is ARM64, and the shared k3s role uses the requested version plus those facts to install the correct binary and manage its service. The same role can configure an AMD64 cloud VM using a different binary.

Terraform and Multipass still create the machines. Ansible handles their ongoing configuration, validation, and controlled upgrades. GitOps CI/CD handles application delivery after the cluster is ready.

### Immutable infrastructure and golden AMI pipelines in regulated environments

**FedRAMP does not prescribe a blanket ban on managing running VMs with Ansible, nor does it mandate AMIs or AWS GovCloud.** Its configuration management controls address approved baselines, controlled changes, inventories, and related evidence. Whether in-place changes are permitted depends on the system's documented implementation, authorization boundary, and organizational policies. A particular organization may require image-based replacement, but that is not a universal FedRAMP rule. GovCloud deployment alone does not make a system FedRAMP authorized.

The industry terms for the proposed approach are **immutable infrastructure**, **image-based provisioning**, and a **golden image pipeline** (also called an **AMI baking pipeline**). Configuration changes and patches are applied to a new versioned image; running production instances are replaced through a controlled rollout rather than routinely modified in place. This can reduce configuration drift and provide reproducible builds and traceable release evidence. It still requires continuous monitoring, vulnerability management, and timely image rebuilds and deployments.

Ansible is **configuration as code**, commonly included within the broader Infrastructure as Code (IaC) practice. It can operate in two modes:

| Mode | Where Ansible runs its configuration tasks | How changes reach production |
| --- | --- | --- |
| In-place configuration management (mutable infrastructure) | Existing Ubuntu VMs | Reviewed playbooks update the running hosts under change control. |
| Image provisioning (immutable infrastructure) | Temporary image-build instances | Rebuild, test, and approve an image, then replace production instances with that image. |

For the AWS image-based variant, **Packer builds the AMI and uses Ansible as a provisioner** to configure a temporary Ubuntu instance. Ansible does not itself capture the AMI in this division of responsibilities. EC2 Image Builder is an alternative image pipeline service; its build components and any Ansible integration would need a separate design.

Proposed image pipeline for an AWS GovCloud deployment:

1. A reviewed source change or scheduled patch cycle triggers the image build in the target GovCloud account and Region, using approved source images and package sources.
2. Packer creates a temporary build instance. Shared Ansible roles install packages, apply the approved hardening baseline, and stage the pinned k3s binaries and service definitions.
3. Validate the image with functional tests, vulnerability scans, and applicable baseline checks. Remove build credentials and machine-specific state before capturing the AMI.
4. Record the AMI ID, source revision, versions, test results, and approval evidence. Promote the exact approved image through the release process.
5. Terraform manages a versioned EC2 launch template referencing that AMI and, where appropriate, an Auto Scaling group. An instance refresh or another controlled replacement strategy deploys the new image.
6. Monitor readiness and rollout health. Retain an approved previous image for rollback, subject to data and cluster-version compatibility.

```mermaid
flowchart TD
    Source["Reviewed configuration change / patch cycle"] --> Build["Packer: temporary Ubuntu build instance"]
    Build --> Ansible["Ansible provisioner: shared roles and approved baseline"]
    Ansible --> Tests["Functional tests, vulnerability scans, baseline checks"]
    Tests --> Image["Versioned golden AMI and build evidence"]
    Image --> Approval["Approve and promote exact AMI"]
    Approval --> TF["Terraform: versioned EC2 launch template"]
    TF --> Rollout["Controlled instance replacement / ASG instance refresh"]
    Rollout --> Nodes["New instances: runtime identity and cluster join"]
    Nodes --> Delivery["GitOps CI/CD: application delivery"]
```

**Build-time versus runtime configuration:** bake reusable packages and baseline settings into the image. Supply instance identity, environment-specific values, and secrets securely at runtime. Never bake k3s cluster tokens, node identity, certificates, or an initialized cluster datastore into a reusable AMI. Ansible still configures a running machine during image construction; immutable infrastructure moves that configuration to build time.

**k3s scaling needs a separate design:** an Auto Scaling group changes VM capacity; it does not by itself safely scale Kubernetes membership. Worker replacement needs secure cluster joining, readiness checks, draining, and node cleanup. Control-plane replacement must preserve datastore state and quorum. The initial single-node cluster cannot be treated as a disposable stateless instance or scaled down without planning for state and availability. Backups, persistent storage, lifecycle coordination, and recovery procedures are prerequisites for this variant.

This is a proposed production extension. The initial local/cloud lab continues to use Ansible over SSH for in-place configuration. The shared roles should allow later reuse in an image pipeline; AMIs apply to AWS, while other clouds and Multipass require their own image formats and provisioning workflows.

Sources:

- [FedRAMP configuration management controls](https://www.fedramp.gov/2026/providers/rev5/controls/configuration-management/)
- [Packer Amazon EBS builder](https://docs.hashicorp.com/packer/integrations/hashicorp/amazon/latest/components/builder/ebs)
- [Packer Ansible integration](https://developer.hashicorp.com/packer/integrations/hashicorp/ansible)
- [AWS Auto Scaling instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html)
- [AWS GovCloud service endpoint reference, including EC2 Image Builder](https://docs.aws.amazon.com/govcloud-us/latest/UserGuide/using-govcloud-vpc-endpoints.html)

### Provisioning and configuration

```mermaid
flowchart TD
    Operator["Operator on Mac"] --> TF["Terraform: cloud infrastructure"]
    Operator --> Local["Ansible: localhost Multipass tasks"]
    TF --> AWS["AWS EC2: Ubuntu VM"]
    TF --> Azure["Azure: Ubuntu VM"]
    TF --> GCP["GCP: Ubuntu VM"]
    TF --> OCI["Oracle Cloud: Ubuntu VM"]
    Local --> MP["Multipass: launch Ubuntu ARM64"]
    Bootstrap["Minimal cloud-init: SSH and Python"] --> MP
    MP --> MacVM["Local Ubuntu VM"]
    TF --> Inventory["Inventory: addresses, SSH users, environment variables"]
    MP --> Inventory
    Inventory --> Roles["Shared Ansible roles on Mac"]
    Roles -->|"SSH: Ubuntu preparation and k3s configuration"| AWS
    Roles -->|"SSH"| Azure
    Roles -->|"SSH"| GCP
    Roles -->|"SSH"| OCI
    Roles -->|"SSH"| MacVM
```

Terraform outputs and Multipass instance information feed inventory. Ansible configures each guest independently; the diagram does not represent a cluster stretched across clouds. Minimal first-boot bootstrap supplies SSH access and Python before the shared roles run.

### Local VM lifecycle and application delivery

```mermaid
flowchart TD
    Spec["Ubuntu release, VM sizing, minimal cloud-init"] --> Launch["Ansible on Mac invokes Multipass launch if absent"]
    Launch --> Boot["Start VM and discover reachable address"]
    Boot --> SSH["Wait for SSH and gather facts"]
    SSH --> Ubuntu["Shared role: prepare Ubuntu"]
    Ubuntu --> K3s["Shared role: pinned k3s, configuration, systemd"]
    K3s --> Verify["Validate node, system pods, DNS, and ingress"]
    Verify --> Config["Retrieve kubeconfig securely"]
    Config --> Delivery["GitOps CI/CD"]
    Delivery --> App["Application running on k3s"]
    K3s --> Rerun["Re-run roles for convergence and managed upgrades"]
    Rerun --> K3s
```

Cloud VMs join the same configuration flow at SSH readiness. Application delivery requires network access to the target Kubernetes API; a local Multipass guest may require a local runner or explicitly configured connectivity. Cloud infrastructure teardown remains Terraform's responsibility; local VM deletion is a separate explicit action.

### Responsibility split

- Terraform: provision cloud VMs, disks, networks, public IPs, security rules, and identities using the cloud providers.
- Minimal Ubuntu image bootstrap: establish an SSH user, authorized key, sudo access, and Python when not already available. Cloud-init may provide this declarative bootstrap; it must not install k3s through a Bash startup script.
- Ansible on the Mac: orchestrate local Ubuntu VM creation, startup, address discovery, and SSH readiness through the Multipass CLI.
- Ansible over SSH: configure `t410` directly or configure Ubuntu guests; prepare Ubuntu, install a pinned k3s release, configure systemd and k3s, manage upgrades, set up distinct human/agent Kubernetes RBAC, handle credentials securely, and validate cluster health.
- GitOps CI/CD: deliver applications after cluster readiness.

Multipass owns the local VM lifecycle. Terraform owns cloud infrastructure; Ansible owns guest configuration in both cases.

## Target environments

| Environment | VM provisioning | Guest configuration |
| --- | --- | --- |
| Existing Ubuntu host `t410` | None; existing host | Shared Ubuntu/k3s roles over SSH |
| AWS EC2 | Terraform AWS provider | Shared Ubuntu/k3s Ansible roles |
| Azure VM | Terraform AzureRM provider | Shared Ubuntu/k3s Ansible roles |
| GCP Compute Engine | Terraform Google provider | Shared Ubuntu/k3s Ansible roles |
| Oracle Cloud Compute | Terraform OCI provider | Shared Ubuntu/k3s Ansible roles |
| Local M2 Mac mini / Multipass | Ansible invokes Multipass CLI | Same roles over SSH |

Use Ubuntu 24.04 LTS initially, subject to supported-version checks at implementation time. On Apple Silicon use ARM64 Ubuntu with native virtualization; on Intel use AMD64 Ubuntu. Keep roles architecture-aware, including k3s binary selection and application images. The same OS configuration does not require identical VM images across architectures.

Start with one independent single-node cluster per environment. Multi-node clusters and high availability are later scope.

## Proposed workflow

1. Select the target path: configure existing Ubuntu `t410`, provision a cloud VM with Terraform, or create the local Ubuntu VM through Multipass.
2. Ensure SSH/Python prerequisites; for new VMs discover their reachable addresses. `t410` is already represented in `inventory.ini`.
3. Wait for SSH and gather Ubuntu/architecture facts.
4. Apply shared Ubuntu preparation and k3s roles with target-specific variables.
5. Configure the API address and TLS SANs, ingress, and required network access.
6. Configure separate human and agent identities and least-privilege RBAC; securely distribute only the credentials each needs.
7. Validate node readiness, system pods, DNS, ingress, access permissions, and application connectivity.
8. Re-run Ansible to verify convergence without unnecessary changes or restarts.

## Planned Ansible concerns

- Idempotent package, file, service, and configuration management using modules and handlers.
- Version-pinned k3s installation with verified artifacts; avoid shell-based curl-pipe-shell installation.
- Explicit systemd service setup and upgrade/restart handling.
- Documented, k3s-required Ubuntu kernel/network tuning with checks for existing host configuration and services; avoid unvalidated generic tuning.
- Separate Kubernetes RBAC and credential handling for humans and agents, with least-privilege roles and explicit permission tests.
- Inventory groups for the existing `t410` host, cloud/local differences, and ARM64/AMD64 differences.
- Secure SSH credentials, kubeconfig, and cluster tokens; do not commit secrets.
- Explicit network exposure appropriate to the environment, rather than copying broad demo firewall rules.
- Documented teardown ownership: Terraform destroys cloud infrastructure; local Multipass deletion is an explicit lifecycle action.

## Local Multipass approach

Launch a named Ubuntu ARM64 instance with explicit CPU, memory, disk, and minimal cloud-init inputs. Discover its address, wait for SSH, and apply the same Ubuntu/k3s roles used for cloud VMs. Check for an existing named instance before launch and define how configuration changes requiring VM recreation are handled.

Choose networking that permits SSH and Kubernetes API access from the Mac. Document any additional connectivity required by GitOps CI/CD. Treat instance deletion as an explicit lifecycle action.

UTM remains an optional future backend. If implemented, validate the installed UTM version/backend and provide creation or template-cloning automation through its supported interfaces; clones need unique guest identity and SSH host keys.

## Reference-project caveats

The reference repository's current AWS Terraform installs nginx rather than k3s, despite its README describing EC2 Spot plus k3s. Its GCP code specifies e2-small while parts of the documentation describe e2-medium. Implement this repository from reviewed requirements rather than copying those inconsistencies.

## Acceptance criteria

- `t410` converges through Ansible without requiring a VM; shared roles for local Multipass and cloud Ubuntu hosts remain future work.
- Infrastructure provisioning and guest configuration have separate, documented entry points.
- k3s survives a VM reboot and its node returns to Ready.
- Ubuntu host preparation applies only reviewed k3s prerequisites and tuning, is idempotent, and does not silently overwrite conflicting host configuration.
- Human and agent identities are distinct; permission tests prove each has its intended access and the agent lacks unapproved cluster-wide privileges.
- Ansible reruns do not reinstall k3s or restart services unnecessarily.
- A small application deployed through GitOps is reachable through ingress (not yet configured).
- Documentation distinguishes implemented and validated environments from planned ones.

## References

- https://canonical.com/multipass
- https://lima-vm.io/docs/config/vmtype/
- https://kb.parallels.com/en/128445
- https://docs.getutm.app/scripting/scripting/
- https://docs.getutm.app/scripting/reference/
