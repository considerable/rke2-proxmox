# AWS CodePipeline to Elastic Beanstalk

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart TD
    Source[Source revision] --> Pipeline[CodePipeline]
    Pipeline --> Build[CodeBuild: test and package]
    Build --> Artifact[Versioned source artifact]
    Artifact --> Deploy[Elastic Beanstalk deploy action]
    Deploy --> Environment[Beanstalk environment]
    Environment --> Health[Health verification]
```

## 01 / Separate the pipeline from the platform

Elastic Beanstalk deploys and operates an application environment on AWS. A CodePipeline pipeline can orchestrate delivery to it, but Beanstalk is not the pipeline engine. An Elastic Beanstalk application groups versions; an application version identifies a source bundle; an environment runs one application version on a selected platform.

```bash
aws elasticbeanstalk describe-environments --application-name "$APP_NAME" --query 'Environments[].{environment:EnvironmentName,status:Status,health:Health}'
```

## 02 / Follow the artifact through delivery

A common flow is a source action, an optional CodeBuild action for tests and packaging, and an Elastic Beanstalk deploy action. The deploy action consumes one input artifact and names the existing Beanstalk application and environment. CodePipeline coordinates the stages; Beanstalk applies the resulting application version to its environment.

```bash
aws codepipeline get-pipeline-state --name "$PIPELINE_NAME" --query 'stageStates[].{stage:stageName,status:latestExecution.status}'
```

## 03 / Choose rollout and verification steps

Use separate development and production environments when you need staged promotion. Select a Beanstalk deployment policy that fits the environment and availability needs; supported policies differ by environment type. Add tests and, when needed, an approval before production. A green pipeline stage is not a substitute for checking Beanstalk environment health.

```bash
aws elasticbeanstalk describe-environments --environment-names "$ENVIRONMENT_NAME" --query 'Environments[].{status:Status,health:Health,version:VersionLabel}'
```

## 04 / Scope identities and account for resources

CodePipeline, CodeBuild, Elastic Beanstalk, and the application instances use distinct roles for their respective tasks. Grant each role only the access it needs; keep credentials out of source bundles and logs. Beanstalk environments can create billable resources such as EC2 instances and load balancers, so include cleanup and cost review. This project has no active AWS application pipeline; the T410 tutorials remain GitOps-managed in RKE2 on Proxmox.

```bash
aws codepipeline get-pipeline --name "$PIPELINE_NAME" --query 'pipeline.{name:name,roleArn:roleArn}'
```

## Flash-card practice

<div class="flashcards" data-topic="aws-elastic-beanstalk" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/aws-elastic-beanstalk)
