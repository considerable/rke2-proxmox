# Optional Bamboo and GHCR image exercises

**Current deployment:** all tutorials, including Bamboo, follow direct Argo source overlays and ConfigMaps. No custom GHCR topic images or special GitHub Actions publisher are active. See [RUNTIME.md](../RUNTIME.md). The code below is optional practice, not the running deployment.

The current topic pairs each deploy as one independent Argo CD Application: a BusyBox HTTP Deployment, Service and generated ConfigMap. Its `tutorial.md` is canonical lesson source and `cards.json` contains flash cards. Zensical builds the lesson HTML centrally in the portal. Traefik routes API requests directly to each topic Service; nginx serves the portal static files. Topic content currently ships through Git/ConfigMaps, not custom images.

`bamboo-build.sh TOPIC` builds an optional linux/amd64 topic image with BuildKit and publishes a commit-SHA tag to `ghcr.io/OWNER/t410-tutorial-TOPIC`. It requires a clean checkout, `GHCR_OWNER`, `BUILDKIT_HOST`, and a private `DOCKER_CONFIG` with package-write credentials. Do not copy the broadly scoped local GitHub CLI credential into the lab. Registry authentication and Git checkout authentication are separate.

The script produces a BuildKit metadata file. Promotion must commit the resulting digest into the topic Deployment and remove that topic's ConfigMap content mount; merely publishing an image does not change an Argo deployment. Existing ConfigMap deployments remain operational until that migration is tested. The Bamboo server experiment is retired. A licensed Bamboo instance and build agent would be required to execute this optional image exercise.

## GHCR retention

`ghcr_cleaner.py` uses `gh api` with the current CLI login and `skopeo inspect --raw` with its own GHCR registry authentication. Both tools and credentials must be present; missing access aborts the run. It requires exact package names and an explicit Kubernetes context. For example, after package authorization:

```sh
python3 ci/ghcr_cleaner.py --owner considerable --owner-type user \
  --package t410-tutorial-ansible --context YOUR_VERIFIED_LAB_CONTEXT
```

Preview is the default. `--apply` enables deletion and must be chosen explicitly. No live deletions have been run. It preserves ten newest versions, versions younger than 30 days, all untagged manifests, and every version with a tag outside the `sha-<40 hexadecimal characters>` scheme. It recursively inspects OCI indexes and protects their child digests, including tagged children. It protects images found in live pods and workload templates, including old ReplicaSets, and rechecks both retention and cluster references before deletion. Cluster/API errors abort processing.

Add `--protect-image` for manifests referenced elsewhere. Only the specified cluster is inspected. Pause deployments and registry publishing/tag updates during cleanup: GitHub deletion and Kubernetes rollout cannot be made atomic. Untagged preservation deliberately retains multi-platform child manifests and attestations, so this tool does not promise to reclaim all unused registry storage. Package administration and read/delete package permissions are required for apply; GitHub scope grants alone do not confer package ownership.

This implements a conservative retention workflow inspired by the prior S3 exercise; the actual S3 cleaner source was not available in the linked chat.

## Prepare a digest promotion

After a successful build, run `python3 ci/promote-topic-image.py TOPIC dist/TOPIC-image.json --owner considerable`. This prepares a topic-only Kustomize patch selecting the digest, removing the ConfigMap content mount and referencing `tutorial-ghcr-pull`. Provision that namespace registry Secret with a read-only package credential before promotion. Render `kubectl kustomize apps/tutorials/TOPIC`, review and commit the patch, then push through the normal repository workflow. The helper does not push, provision credentials or claim the image was built; supply metadata from a verified build. The ConfigMap remains generated but is no longer mounted after promotion.
