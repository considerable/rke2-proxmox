# T410 Lab School

Learn the tools behind this lab, understand how they fit together, and test what you remember.

The lessons are Markdown pages built by **Zensical**. Every tutorial includes a Mermaid visualization and flash-card practice. Open a topic from the navigation, or use search to find a concept.

## The lab at a glance

```mermaid
flowchart LR
    Git[Private Git repository] --> Argo[Argo CD]
    Argo --> Portal[Zensical build and static nginx portal]
    Argo --> Topics[Independent topic services]
    Browser[Your browser] --> TLS[Traefik HTTPS]
    TLS --> Portal
    TLS --> Cards[Flash-card APIs and Markdown sources]
    Cards --> Topics
```

## How to learn

1. Read a lesson and follow its diagram.
2. Treat commands as examples: check the target before running them.
3. Reveal a card's answer, mark it learned, and revisit the cards you missed.

Your learning progress stays in this browser. Existing progress from the previous portal uses the same storage key and card IDs. Changing browser or HTTPS origin can give you a separate progress store.

## Useful lab links

- [Argo CD](/argocd/) — deployments and synchronization.
- [Headlamp](https://192.168.12.135:9443/) — inspect the cluster with a viewer token.
- [Proxmox VE](https://192.168.12.135:8006/) — the physical host and VMs.
- [Source repository](https://github.com/considerable/rke2-proxmox) — manifests, Markdown and runbooks.

The T410 hosts the learning services. Lessons about AWS and Azure describe exercises; they do not imply those cloud environments or pipelines are running.
