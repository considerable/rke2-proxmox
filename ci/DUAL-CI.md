# Bamboo practice with a live GitHub Actions deployment

Both [Bamboo](../apps/tutorials/bamboo/tutorial.json) and [GitHub Actions](../apps/tutorials/github-actions/tutorial.json) topics teach the same lab through five lesson sections and fourteen paired Q&A cards. Every card explains both systems. The topics remain independently deployed services.

| Bamboo concept | GitHub Actions translation | This repository |
| --- | --- | --- |
| Plan / Specs | Workflow YAML | `bamboo-specs/bamboo.yaml` / `.github/workflows/tutorial-bamboo.yml` |
| Stage sequencing | Job dependencies (`needs`) | One release job; no artificial stage split |
| Agent | Runner | GitHub-hosted `ubuntu-24.04` |
| Script task | `run` step | `sh ci/release-bamboo.sh` |
| Shared artifact | Generated release files | `gitops/releases/bamboo` |
| Repository trigger / manual run | `push` / `workflow_dispatch` | Source paths on `main`, or `gh workflow run tutorial-bamboo.yml` |
| Publication credential | Repository-scoped job token | `GITHUB_TOKEN`, `contents: write` |

```mermaid
flowchart LR
    edit[Edit paired tutorial or cards] --> git[Push source to main]
    git --> gha[GitHub Actions: validate and render]
    gha --> release[Bot commits generated release to Git]
    release --> argo[Argo CD tutorial-bamboo]
    argo --> rke2[T410 RKE2: ConfigMap + BusyBox service]
    specs[Bamboo Specs: practice translation] -. same script, no license .-> artifact[Render-only artifact]
```

GitHub Actions is the sole live publisher for the Bamboo topic. Its job validates both JSON documents, installs checksummed kubectl `v1.36.0`, renders the Bamboo overlay and commits the release with source-revision/engine annotations. Argo follows that generated directory. The companion GitHub Actions topic retains its existing source overlay; its content is updated through ordinary Argo reconciliation. Other topics are unchanged.

The workflow contains no cluster, AWS or registry credential. GitHub runners do not need LAN access. Argo holds its existing private Git read key and cluster access. This deploys the existing ConfigMap-based application; it does not publish a GHCR image. The [optional image-build exercise](BAMBOO.md) remains separate.

A successful Actions run proves the release commit was published. Verify Argo Synced/Healthy, the Deployment rollout and the returned tutorial JSON to establish that the release reached the lab. The single-host T410 can be off while CI publishes; Argo reconciles when the cluster returns.

## Practice

1. Compare the Specs task with the workflow step, then run `python3 ci/validate-dual-tutorial.py` locally.
2. Change a card, commit and push to `main`. Inspect `gh run list --workflow tutorial-bamboo.yml`, then `gh run view RUN_ID --log-failed` if needed.
3. Confirm `kubectl -n argocd get application tutorial-bamboo` and `kubectl -n tutorials rollout status deployment/bamboo-tutorial`.
4. Break a required field only on a practice branch and run local validation; restore it before merging. The live workflow runs only on `main`.
5. Revert the source change to roll back; the workflow publishes a new desired state. Avoid hand-editing generated release files.

Release jobs are serialized. Concurrent human pushes can reject the bot's ordinary push; rerun the workflow against latest main. The workflow never force-pushes or rebases generated output. Bot commits use `[skip ci]`; the job token also prevents recursive push-triggered workflows. Private-repository hosted-runner usage is subject to the account's Actions allowance/billing. No paid allowance or spending limit is changed by this setup.

The Bamboo Specs example requires a licensed instance, linked repository and agent tools. It has not run in Bamboo. Atlassian ended self-service Data Center trial generation on March 30, 2026; the installed server remains at its setup wizard without a license. The example deliberately archives its result without publishing, so two CI systems cannot race the live release directory.

References: [Bamboo 12 Specs format](https://confluence.atlassian.com/bamboo1200/bamboo-specs-yaml-format-1680481857.html), [GitHub job token](https://docs.github.com/en/actions/concepts/security/github_token), [Bamboo trial restrictions](https://confluence.atlassian.com/bamboo/get-a-bamboo-data-center-trial-license-1189482375.html).

## Verified on the T410

The [first Actions run](https://github.com/considerable/rke2-proxmox/actions/runs/43304828071) published release commit `7d1102e`. Argo reported the Bamboo release, companion Actions topic and portal Synced/Healthy. Live HTTP checks confirmed five sections and fourteen paired cards; the Bamboo pod template identifies `github-actions` as its release engine. The [manual rerun](https://github.com/considerable/rke2-proxmox/actions/runs/43305041449) passed with “Release already current”. A deliberately malformed card in a temporary copy failed validation.
