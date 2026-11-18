# GitLab CI/CD for the same render check

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart TD
    YAML[GitLab CI YAML] --> Rules[Evaluate rules and dependencies]
    Rules --> Runner[Runner executes jobs]
    Runner --> Artifact[Publish tested artifacts]
    Artifact --> Deploy[Authorized deployment job]
    Deploy --> Verify[Application verification]
```

## 01 / Define a pipeline in the repo

GitLab CI/CD reads .gitlab-ci.yml by default. Jobs run on GitLab runners. The T410 repository is hosted on GitHub, so this is a portability example. Running it requires a GitLab project or integration and a registered runner.

```bash
sh ci/validate-gitops.sh
```

## 02 / Describe a validation job

Stages group jobs in execution order. A runner tag selects eligible runners. This example assumes a configured lab-validation runner whose execution environment has Git, Helm, kubectl, and chart access.

```bash
stages: [validate]
validate-manifests:
  stage: validate
  tags: [lab-validation]
  script:
    - sh ci/validate-gitops.sh
```

## 03 / Choose when it runs

Job rules can include a job in merge request pipelines. GitLab evaluates rules in order and uses the first match. Add this fragment under the validation job when targeting merge requests.

```bash
rules:
  - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
```

## 04 / Understand CI versus Argo CD

A GitLab runner can render the same overlays. Argo CD currently tracks the private GitHub repository. Moving the deployment source to GitLab would require updating and validating Argo CD’s repository credentials and Application source.

```bash
kubectl -n argocd get application tutorial-gitlab-ci -o jsonpath='{.spec.source.repoURL}'
```

## Flash-card practice

<div class="flashcards" data-topic="gitlab-ci" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/gitlab-ci)
