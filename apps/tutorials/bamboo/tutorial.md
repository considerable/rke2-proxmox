# Bamboo ↔ GitHub Actions on the T410

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    Source[Source repository] --> Bamboo[Bamboo plan and agent]
    Source --> Actions[GitHub Actions workflow and runner]
    Bamboo --> Practice[Equivalent validation exercises]
    Actions --> Practice
    Source --> Argo[Lab deployment: Argo watches Git]
    Argo --> T410[Independent topic services on T410]
```

## 01 / Compare Bamboo and GitHub Actions

Bamboo defines plans, stages, jobs and tasks executed by agents. GitHub Actions defines workflows, jobs and steps executed by runners. This topic keeps both vocabularies side by side. Neither CI engine publishes this topic now: all tutorial topics use the same Git-to-Argo deployment path.

```bash
cat gitops/tutorials.yaml
```

## 02 / Locate the running services

The Dell T410 runs Proxmox VE, which hosts three Ubuntu RKE2 VMs. In namespace tutorials, each topic has one Deployment and Service. Its tutorial.md contains the lesson and a Mermaid diagram; cards.json holds the flash cards. Portal nginx serves the static user interface. Traefik terminates HTTPS and routes /api/bamboo directly to bamboo-tutorial, rewriting the path to /cards.json. These services do not run in Docker Desktop on the Mac.

```bash
kubectl -n tutorials get deployments,pods,services -o wide
```

## 03 / Locate images and lesson content

The topic image is docker.io/library/busybox:1.37.0; the portal image is docker.io/nginxinc/nginx-unprivileged:1.28.0-alpine. RKE2 containerd pulls and caches these on the Ubuntu nodes. Lesson JSON and portal assets come from Git through Kustomize-generated ConfigMaps. No custom tutorial image is currently published to GHCR.

```bash
kubectl -n tutorials get deployments -o wide
kubectl -n tutorials get configmaps
```

## 04 / Deploy the same way as other topics

Edit apps/tutorials/bamboo/tutorial.md or cards.json, run python3 ci/prepare-zensical.py and the validators, then commit and push to main. Argo Application tutorial-bamboo follows apps/tutorials/bamboo directly. The topic source ConfigMap rolls its own Service workload. Markdown changes also refresh the generated portal source bundle and roll its Zensical build; card-only changes do not require rebuilding the portal. No special GitHub Actions release workflow or Bamboo server is required.

```bash
python3 ci/validate-dual-tutorial.py
kubectl kustomize apps/tutorials/bamboo
```

## 05 / Practice CI concepts without changing deployment

The Bamboo Specs example and the shared rendering command are educational and write only ignored dist output. In a licensed Bamboo system this is a script task; in GitHub Actions it would be a run step. CI validation, image publishing and Argo deployment are separate operations. The optional GHCR scripts remain separate from the live tutorial architecture.

```bash
sh ci/render-tutorial.sh bamboo
kubectl -n argocd get application tutorial-bamboo
```

## Flash-card practice

<div class="flashcards" data-topic="bamboo" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/bamboo)
