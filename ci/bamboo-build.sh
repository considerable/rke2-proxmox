#!/bin/sh
# Run inside a checked-out repository on an agent with buildctl and gh installed.
set -eu
: "${GHCR_OWNER:?Set GHCR_OWNER explicitly}"
: "${BUILDKIT_HOST:?Set the authenticated or pod-local BuildKit endpoint}"
topic=${1:?Usage: bamboo-build.sh TOPIC}
case "$topic" in ''|*[!a-z0-9-]*) echo 'Invalid topic' >&2; exit 2;; esac
repo_root=$(git rev-parse --show-toplevel)
cd "$repo_root"
test -f "apps/tutorials/$topic/tutorial.json"
test -z "$(git status --porcelain)" || { echo 'Build requires a clean checkout' >&2; exit 2; }
revision=$(git rev-parse HEAD)
image="ghcr.io/$GHCR_OWNER/t410-tutorial-$topic"
# gh auth setup-git does not authenticate a container registry. BuildKit reads
# Docker credentials from DOCKER_CONFIG; provision a narrowly scoped credential.
: "${DOCKER_CONFIG:?Set DOCKER_CONFIG to a private GHCR registry credential directory}"
umask 077
mkdir -p dist
buildctl --addr "$BUILDKIT_HOST" build --frontend dockerfile.v0 \
  --local "context=apps/tutorials/$topic" --local dockerfile=ci \
  --opt filename=deck.Dockerfile --opt platform=linux/amd64 \
  --output "type=image,name=$image:sha-$revision,push=true" \
  --metadata-file "dist/$topic-image.json"
printf 'Published metadata: dist/%s-image.json\n' "$topic"
# Git promotion is a separate reviewed step. Argo CD follows a committed digest,
# rather than discovering new registry tags on its own.
