# Paired Bamboo / GitHub Actions learning

The Bamboo and GitHub Actions topics each retain Markdown lessons with Mermaid and fourteen paired Q&A cards. Each answer compares both systems. Both card/raw-source services deploy like every other topic: Argo follows source overlays on main directly. Lesson HTML is built centrally by the Zensical portal, so Markdown edits also require regenerating its source bundle. See [runtime and image locations](../RUNTIME.md).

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
