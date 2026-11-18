# Helm for the T410 bootstrap

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    Chart[Pinned Helm chart] --> Render[Render templates]
    Values[Reviewed values] --> Render
    Render --> Manifests[Kubernetes manifests]
    Manifests --> Release[Helm release or Argo reconciliation]
    Release --> Verify[Verify rollout and services]
```

## 01 / Separate chart, release, and values

A chart packages templates and defaults. A release is an installed instance, scoped to a namespace. On the T410, argocd and monitoring are direct Helm releases. The tutorial services use Kustomize through Argo CD.

```bash
helm list -A
helm status monitoring -n monitoring
```

## 02 / Render before touching the cluster

The validation script renders the pinned monitoring chart with the repo’s example values. helm template produces manifests locally and does not install a release. This lab bootstrapped kube-prometheus-stack chart 89.2.0.

```bash
helm template monitoring kube-prometheus-stack --repo https://prometheus-community.github.io/helm-charts --version 89.2.0 -n monitoring -f apps/monitoring/values.yaml
```

## 03 / Inspect an existing release

Use helm history to inspect revisions. The live monitoring install used site-specific configuration and references precreated Kubernetes Secrets. Never put passwords in values committed to Git.

```bash
helm history monitoring -n monitoring
kubectl -n monitoring get deploy,svc
```

## 04 / Plan ownership before a handoff

Argo CD can use a Helm chart as a manifest source and reconcile the rendered resources. That differs from Helm tracking a release. Plan the monitoring handoff before pointing both controllers at the same resources.

```bash
kubectl -n argocd get applications
helm list -n monitoring
```

## Flash-card practice

<div class="flashcards" data-topic="helm" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/helm)
