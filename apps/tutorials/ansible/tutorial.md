# Ansible on the T410 lab

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    Inventory[Private inventory] --> Playbook[Ansible playbook]
    Playbook --> Server[RKE2 server VM]
    Playbook --> Workers[Two RKE2 worker VMs]
    Server --> Verify[Readiness and convergence checks]
    Workers --> Verify
```

## 01 / Choose the right inventory

The guest inventory points at the Ubuntu VMs. The power inventory points at the Proxmox host and its iDRAC. The old root inventory belongs to the retired bare-metal k3s setup. Verify the documented static guest addresses and SSH host keys before connecting.

```bash
ansible-inventory -i ansible/inventory.ini.example --graph
ansible-playbook -i ansible/inventory.ini.example ansible/site.yml --syntax-check
```

## 02 / Bootstrap the controller and agents

The guest play pins RKE2 v1.36.6+rke2r1 and stages its checksummed image bundle. It starts one server with embedded etcd, reads the generated agent token over privileged SSH, and configures both agents to join on TCP 9345. Kubernetes API access is on TCP 6443. The join-token tasks suppress their output.

```bash
ansible-playbook -i /path/to/private-guest-inventory.ini ansible/site.yml
kubectl --kubeconfig /path/to/lab-kubeconfig get nodes
```

## 03 / Check convergence

A second run on this lab reported zero changes. That tests whether the same inputs converge. It does not prove that the control plane or workloads are healthy. Use Kubernetes readiness and rollout checks separately.

```bash
kubectl --kubeconfig /path/to/lab-kubeconfig -n argocd get deployments
```

## 04 / Operate lab power

The Mac reads the iDRAC login from AWS. A shutdown stops both workers before VM 201, verifies all guests are stopped, then powers off Proxmox and checks the chassis through iDRAC. Startup powers on the chassis, waits for Proxmox, and starts any guests missed by autostart. Both flows were verified on this T410.

```bash
ansible-playbook -i ansible/power.ini.example ansible/shutdown-lab.yml --check
ansible-playbook -i ansible/power.ini.example ansible/start-lab.yml --check
```

## Flash-card practice

<div class="flashcards" data-topic="ansible" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/ansible)
