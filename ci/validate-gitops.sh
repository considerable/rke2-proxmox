#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
application=gitops/monitoring-stack.yaml
chart_version=$(awk -F '"' '/^[[:space:]]*targetRevision: "[0-9]/ {print $2}' "$application")
test -n "$chart_version"

kubectl kustomize apps/monitoring/overlays/t410-pve7 >/dev/null
for component in portal ansible terraform proxmox rke2 argo-cd helm python3 codex github-actions gitlab-ci jenkins observability; do
  kubectl kustomize "apps/tutorials/$component" >/dev/null
done
helm template monitoring-stack kube-prometheus-stack --repo https://prometheus-community.github.io/helm-charts \
  --version "$chart_version" --namespace monitoring --include-crds \
  --values apps/monitoring/values.yaml >/dev/null
printf '%s\n' 'PVE exporter, tutorials, and monitoring chart rendered successfully.'
