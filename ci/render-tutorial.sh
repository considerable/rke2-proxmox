#!/bin/sh
# Educational rendering only; live Argo applications follow source overlays.
set -eu
cd "$(git rev-parse --show-toplevel)"
topic=${1:?Usage: sh ci/render-tutorial.sh TOPIC}
case "$topic" in ''|*[!a-z0-9-]*) echo 'Invalid topic' >&2; exit 2;; esac
test -f "apps/tutorials/$topic/tutorial.json"
python3 ci/validate-dual-tutorial.py
mkdir -p "dist/$topic"
kubectl kustomize "apps/tutorials/$topic" > "dist/$topic/resources.yaml"
printf 'Rendered dist/%s/resources.yaml; no deployment performed\n' "$topic"
