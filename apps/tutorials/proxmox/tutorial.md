# Proxmox 7.4 on Westmere-EP

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart TD
    Host[Dell T410: Proxmox VE] --> N0[NUMA node 0]
    Host --> N1[NUMA node 1]
    N0 --> Server[VM 201: 4 vCPU and 16 GiB]
    N1 --> Worker1[VM 202: 4 vCPU and 12 GiB]
    N1 --> Worker2[VM 203: 4 vCPU and 12 GiB]
    Server --> Check[Verify CPU affinity and memory residency]
    Worker1 --> Check
    Worker2 --> Check
```

## 01 / Establish what worked

The Dell PowerEdge T410 has two six-core Intel Xeon X5660 Westmere-EP processors with Hyper-Threading. Linux sees 12 physical cores and 24 logical CPUs. The Proxmox VE 7.4-1 ISO installed and the host reported 7.4-3 with kernel 5.15.102-1-pve. The release baseline is Debian 11.6 and Linux 5.15. The newer installer showed USB read errors, so its CPU compatibility remains untested. Proxmox VE 7 is past vendor support.

```bash
pveversion
lscpu
cat /sys/devices/system/node/node*/cpulist
```

## 02 / Trace storage and the bridge

Proxmox is installed on the SSD. The three thin-provisioned 64 GiB VM disks use local-lvm on that same SSD. The separate HDD held the curated pre-install backup. VirtIO NICs attach to vmbr0, which bridges to eno1 and carries Proxmox management at 192.168.12.168. RKE2 provides pod networking inside the guests.

```bash
pvesm status
pvs --noheadings -o pv_name,vg_name
bridge link show master vmbr0
```

## 03 / Read the NUMA layout

The controller uses 4 vCPU and 16 GiB on host node 0 with mask 0,2,4,6. Worker 202 uses 4 vCPU and 12 GiB on node 1 with mask 1,3,13,15. Worker 203 uses 4 vCPU and 12 GiB on node 1 with mask 5,7,17,19. Each worker uses both siblings of two physical cores. Guest RAM binding uses policy=bind.

```bash
qm config 201
qm config 202
qm config 203
```

## 04 / Verify and recover

Inspect every KVM vCPU thread and the bound guest-memory mapping. A CPU mask limits eligible CPUs without reserving them for exclusive use. Some QEMU I/O workers use a wider socket mask. Memory samples showed resident pages on the intended nodes. This is a single-host lab with one control-plane VM, so a host outage affects the whole cluster.

```bash
pid=$(cat /run/qemu-server/201.pid)
grep Cpus_allowed_list /proc/"$pid"/task/*/status
grep "bind:0" /proc/"$pid"/numa_maps
```

## Flash-card practice

<div class="flashcards" data-topic="proxmox" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/proxmox)
