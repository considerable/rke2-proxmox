# EC2 Image Builder

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart TD
    Base[Base AMI] --> Recipe[Versioned recipe and components]
    Recipe --> Build[Temporary build instance]
    Build --> Test[Configured image tests]
    Test --> Distribution[Distribution workflow]
    Distribution --> AMI[AMI and snapshots]
```

## 01 / Start with the image pipeline

EC2 Image Builder automates creation, testing, and distribution of customized machine images. An AMI pipeline launches temporary build infrastructure, applies your image recipe, runs configured tests, and publishes output only after the configured tests succeed. The resulting AMI belongs to your AWS account; it is not a running EC2 instance.

```bash
aws imagebuilder get-image-pipeline --image-pipeline-arn "$PIPELINE_ARN" --query 'imagePipeline.{name:name,status:status}'
```

## 02 / Connect the recipe and build resources

An image recipe selects a base AMI and ordered build components, and can select test components. Components package versioned build or test instructions, commonly authored for AWSTOE. The infrastructure configuration supplies the build instance profile and types plus the subnet, security groups, and logging settings. The subnet determines VPC placement. The pipeline ties these resources together and may define a schedule.

```bash
aws imagebuilder get-image-recipe --image-recipe-arn "$RECIPE_ARN" --query 'imageRecipe.{name:name,version:version,components:components[*].componentArn}'
```

## 03 / Build, test, then distribute

A distribution configuration controls where successful output goes. For AMIs this can include target Regions, encryption, launch-template settings, and sharing permissions. Triggering a build is an AWS operation that launches billable resources; review the account, Region, pipeline, IAM permissions, and expected costs before running it. The CLI returns an image build version ARN that you can use to inspect progress.

```bash
aws imagebuilder start-image-pipeline-execution --image-pipeline-arn "$PIPELINE_ARN" --query imageBuildVersionArn --output text
```

## 04 / Operate the image lifecycle safely

Treat image creation as a release pipeline: review component versions and source AMI updates, test the produced image before rollout, and promote only approved AMIs. Give the build instance profile only the permissions the components need, restrict its network access, and keep credentials out of component scripts and logs. Track AMI copies and EBS snapshots so stale images do not accumulate. This project’s T410 tutorial services run in RKE2 on Proxmox; they do not currently build or deploy EC2 AMIs.

```bash
aws imagebuilder get-image --image-build-version-arn "$IMAGE_BUILD_VERSION_ARN" --query 'image.{status:state.status,reason:state.reason}'
```

## Flash-card practice

<div class="flashcards" data-topic="ec2-image-builder" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/ec2-image-builder)
