# Paired Bamboo / GitHub Actions learning

The Bamboo and GitHub Actions topics each retain five lesson sections and fourteen paired Q&A cards. Each answer compares both systems. Both services deploy like every other tutorial: Argo follows their source overlays on `main` directly. See [runtime and image locations](../RUNTIME.md).

| Bamboo | GitHub Actions |
| --- | --- |
| Plan / Specs | Workflow YAML |
| Agent | Runner |
| Script task | `run` step |
| Stage ordering | Jobs with `needs` dependencies |
| Archived build artifact | Uploaded workflow artifact |

`bamboo-specs/bamboo.yaml` remains an unexecuted teaching example. Its task calls `sh ci/render-tutorial.sh bamboo`, which validates the paired documents and writes ignored `dist/bamboo/resources.yaml`. A GitHub Actions `run` step could call the same command. Neither this command nor the example publishes or deploys anything.

The special Actions publisher, generated Git release directory and release-annotation mechanism were retired on 2026-11-13. The earlier successful Actions runs are historical experiments, recorded in CHANGELOG.md. Do not use their logs as evidence of the current deployment path. Optional GHCR image exercises remain separate.

To update the live Bamboo topic:

```sh
python3 ci/validate-dual-tutorial.py
kubectl kustomize apps/tutorials/bamboo
# Review, commit, then push the source change to main.
# Argo CD reconciles tutorial-bamboo automatically.
kubectl -n argocd get application tutorial-bamboo
```
