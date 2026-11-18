# Argo CD and the tutorial GitOps flow

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart TD
    Edit[Edit and validate source] --> Git[Private Git repository]
    Git --> Argo[Argo CD reconciliation]
    Argo --> Desired[Apply desired state to RKE2]
    Desired --> Health[Check sync and workload health]
    Health --> HTTP[Verify actual HTTPS response]
```

## 01 / Trace desired state

The T410 tutorial Applications read main in the private considerable/rke2-proxmox repository. Each Application points to one Kustomize path and reconciles only its component. Argo CD runs in argocd and deploys the tutorials into tutorials.

```bash
kubectl -n argocd get applications
kubectl -n argocd get appproject t410-tutorials
```

## 02 / Understand sync and health

Synced means the application matches Git’s desired manifests. Healthy means Argo CD’s resource health checks pass. Check both. The tutorial Apps enable automatic sync, prune, and self-heal.

```bash
kubectl -n argocd get application tutorial-argo-cd
kubectl -n tutorials rollout status deploy/argo-cd-tutorial
```

## 03 / Publish a deck change

Edit the deck JSON and validate its overlay. Preserve card IDs to retain browser-local progress. After a reviewed change reaches main, Argo CD renders the new ConfigMap and reconciles the Deployment. Lesson changes can roll a deck without redeploying the portal.

```bash
kubectl kustomize apps/tutorials/argo-cd
sh ci/validate-gitops.sh
```

## 04 / Respect the project boundary

The t410-tutorials AppProject limits the source repository, destination namespace, and resource kinds. The private repository uses a read-only deploy key. The monitoring Helm bootstrap has a separate, pending GitOps handoff.

```bash
kubectl -n argocd describe application tutorial-argo-cd
```

## Flash-card practice

<div class="flashcards" data-topic="argo-cd" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/argo-cd)
