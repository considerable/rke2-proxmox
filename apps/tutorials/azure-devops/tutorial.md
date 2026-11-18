# Azure DevOps Pipelines

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    YAML[azure-pipelines YAML] --> Stages[Stages and job dependencies]
    Stages --> Agent[Agent pool executes steps]
    Agent --> Artifact[Tested artifact]
    Artifact --> Environment[Deployment environment and checks]
    Environment --> Target[Target application]
    Connection[Scoped service connection] --> Environment
```

## 01 / Keep the pipeline with the code

Azure Pipelines can define CI/CD as YAML in the repository, commonly in azure-pipelines.yml or another path selected by the project. Triggers decide when runs start. The YAML describes work; agents in an agent pool execute it. Azure DevOps is not configured as a publisher for this repository.

```bash
trigger:
- main

pool:
  vmImage: ubuntu-latest

stages:
- stage: Validate
  jobs:
  - job: Render
    steps:
    - checkout: self
    - script: sh ci/validate-gitops.sh
      displayName: Render and validate manifests
```

## 02 / Organize work into stages, jobs, and steps

Stages form major boundaries such as validate, build, and deploy. Each stage contains one or more jobs; each job runs steps on an eligible agent. Use dependencies and conditions to control order and whether later work runs. A hosted agent is convenient, while a self-hosted pool is useful when jobs need maintained tools or private-network access.

```bash
stages:
- stage: Build
  jobs:
  - job: Package
    steps:
    - script: ./build.sh
- stage: Deploy
  dependsOn: Build
  jobs:
  - deployment: DeployTest
    environment: test
    strategy:
      runOnce:
        deploy:
          steps:
          - script: ./deploy.sh
```

## 03 / Promote artifacts through environments

Build once and publish an artifact when later stages need the same tested output. A deployment job can target an Azure DevOps environment to record deployment history. Environments can have approval and check policies configured by their owners. Separate build validation from production deployment, and verify the target application after rollout.

```bash
az pipelines runs list --project "$PROJECT" --pipeline-ids "$PIPELINE_ID" --top 5 --query '[].{id:id,state:state,result:result}'
```

## 04 / Protect agent and service access

Use service connections only in the stages that need them and restrict which pipelines may use them. Prefer federated identity where supported instead of long-lived credentials. Keep secrets in protected pipeline variables or an approved secret store, never print them, and isolate self-hosted agents that process untrusted changes. In Bamboo terms, Azure stages/jobs/steps and agent pools are similar concepts to plans/stages/jobs/tasks and agents, but they are not exact one-to-one mappings.

```bash
az pipelines show --project "$PROJECT" --id "$PIPELINE_ID" --query '{name:name,folder:path}'
```

## Flash-card practice

<div class="flashcards" data-topic="azure-devops" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/azure-devops)
