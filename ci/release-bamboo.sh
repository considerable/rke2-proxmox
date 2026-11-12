#!/bin/sh
# Shared release task: callable from either a Bamboo agent or GitHub runner.
set -eu
cd "$(git rev-parse --show-toplevel)"
python3 ci/validate-dual-tutorial.py
revision=$(git log -1 --format=%H -- apps/tutorials/bamboo apps/tutorials/github-actions apps/tutorials/deck-base ci/release-bamboo.sh ci/validate-dual-tutorial.py .github/workflows/tutorial-bamboo.yml)
test -n "$revision"
mkdir -p gitops/releases/bamboo
kubectl kustomize apps/tutorials/bamboo > gitops/releases/bamboo/resources.yaml
cat > gitops/releases/bamboo/kustomization.yaml <<EOF
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - resources.yaml
commonAnnotations:
  tutorial.t410/source-revision: "$revision"
  tutorial.t410/release-engine: "${RELEASE_ENGINE:-local}"
EOF
kubectl kustomize gitops/releases/bamboo >/dev/null
