#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
python3 ci/validate-tutorials.py
kubectl kustomize apps/argocd/lan >/dev/null
application=gitops/monitoring-stack.yaml
chart_version=$(awk -F '"' '/^[[:space:]]*targetRevision: "[0-9]/ {print $2}' "$application")
test -n "$chart_version"

kubectl kustomize apps/monitoring/overlays/t410-pve7 >/dev/null
for component in ingress portal ansible terraform ec2-image-builder aws-elastic-beanstalk proxmox rke2 argo-cd helm python3 codex github-actions gitlab-ci jenkins observability bamboo azure-devops; do
  kubectl kustomize "apps/tutorials/$component" >/dev/null
done
helm template monitoring-stack kube-prometheus-stack --repo https://prometheus-community.github.io/helm-charts \
  --version "$chart_version" --namespace monitoring --include-crds \
  --values apps/monitoring/values.yaml >/dev/null
kubectl kustomize apps/headlamp/access >/dev/null
headlamp_version=$(awk -F '"' '/^[[:space:]]*targetRevision: "[0-9]/ {print $2}' gitops/headlamp.yaml)
test -n "$headlamp_version"
helm template headlamp headlamp --repo https://kubernetes-sigs.github.io/headlamp/ \
  --version "$headlamp_version" --namespace headlamp \
  --values apps/headlamp/values.yaml >/dev/null
printf '%s\n' 'PVE exporter, tutorials, monitoring chart, and Headlamp rendered successfully.'
