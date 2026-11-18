# RKE2 on three T410 guests

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart TD
    PVE[Proxmox on T410] --> Server[RKE2 server: API and embedded etcd]
    PVE --> W1[RKE2 worker 1]
    PVE --> W2[RKE2 worker 2]
    W1 -->|Registration| Server
    W2 -->|Registration| Server
    Server --> Services[Cluster workloads]
    W1 --> Services
    W2 --> Services
```

## 01 / Map the cluster

VM 201 runs the RKE2 server, Kubernetes control plane, and embedded etcd. VMs 202 and 203 run the RKE2 agent. They have separate Ubuntu installations but share a single physical host and SSD.

```bash
kubectl get nodes -o wide
kubectl get --raw=/readyz
```

## 02 / Bootstrap and register

Ansible pins v1.36.6+rke2r1 and stages a verified image bundle. Agents authenticate to the server’s registration port TCP 9345. The Kubernetes API uses TCP 6443. Run the service checks on their respective guests.

```bash
sudo systemctl status rke2-server
# On an agent guest
sudo systemctl status rke2-agent
```

## 03 / Follow traffic and readiness

Proxmox vmbr0 carries guest LAN traffic. Canal handles cluster pod networking. After iDRAC powers on the T410, the VMs can report running before the Kubernetes API or the nodes are Ready.

```bash
kubectl get pods -n kube-system -o wide
kubectl wait --for=condition=Ready nodes --all --timeout=180s
```

## 04 / Troubleshoot before changing state

Start with the guest’s systemd status, then the service journal and Kubernetes events. One control-plane VM and one physical host limit failure tolerance. An etcd snapshot and a tested restore are different checks.

```bash
sudo journalctl -u rke2-server -n 60 --no-pager
kubectl get events -A --sort-by=.metadata.creationTimestamp
```

## Flash-card practice

<div class="flashcards" data-topic="rke2" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/rke2)
