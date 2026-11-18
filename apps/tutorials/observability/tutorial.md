# Observability on the T410 lab

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    PVE[Proxmox API] --> Exporter[Read-only PVE exporter]
    Exporter --> Prometheus[Prometheus scrape and storage]
    Prometheus --> Grafana[Grafana dashboard]
    Grafana --> Operator[Investigate resource health]
    Operator --> Check[Compare scrape health and resource state]
```

## 01 / Follow a metric from the host to the dashboard

The Proxmox exporter reads the T410 API using a read-only PVEAuditor token and verifies the host certificate. Prometheus scrapes its /pve endpoint every 60 seconds. Grafana queries Prometheus to visualize host, guest, and datastore signals. Use the monitoring namespace to check whether the components are ready.

```bash
kubectl -n monitoring get deploy,pods,svc
```

## 02 / Distinguish scrape health from resource state

In Grafana Explore, select Prometheus and run these as separate queries. up reports whether the most recent scrape succeeded. pve_up reports Proxmox resource state. A successful scrape can include a powered-off VM. A missing series alone does not establish that a VM is off.

```bash
up{job="proxmox"}
pve_up{job="proxmox"}
```

## 03 / Read utilization in context

The Dell T410 / Proxmox dashboard converts CPU ratios and used-to-total memory or storage ratios to percentages. Compare the host and guests over the same time window. A busy VM can contribute to host CPU usage. A dashboard percentage alone cannot verify NUMA locality. Paste each expression separately into Explore.

```bash
100 * pve_cpu_usage_ratio{job="proxmox"}
100 * pve_memory_usage_bytes{job="proxmox"} / pve_memory_size_bytes{job="proxmox"}
100 * pve_disk_usage_bytes{job="proxmox",id=~"storage/.*"} / pve_disk_size_bytes{job="proxmox",id=~"storage/.*"}
```

## 04 / Investigate gaps and know the limits

If panels show no data, check the time range, then scrape health, exporter logs, and Proxmox API reachability and authentication. A T410 outage also removes its in-cluster monitoring. Prometheus uses ephemeral storage with configured limits of three days and 2 GB. This deployment collects Proxmox metrics. Alertmanager, centralized logs, and tracing are outside the current setup.

```bash
kubectl -n monitoring logs deployment/pve-exporter --tail=50
kubectl -n monitoring port-forward svc/monitoring-grafana 13000:80
```

## Flash-card practice

<div class="flashcards" data-topic="observability" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/observability)
