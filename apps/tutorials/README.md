# T410 Lab School

The portal serves sixteen tutorials with ten cards per topic, except Bamboo and GitHub Actions with fourteen paired cards each. Learners can reveal answers, move through a deck, and mark cards learned. Progress stays in the browser. Lesson content is versioned in Git and published through Argo CD.

| Argo CD Application | Service | Content |
| --- | --- | --- |
| `tutorial-ingress` | Traefik routes | HTTPS, static UI routing and exact topic API paths |
| `tutorial-portal` | `tutorial-portal` | Catalog, lessons UI, and flash card player |
| `tutorial-ansible` | `ansible-tutorial` | RKE2 provisioning, convergence, and iDRAC power playbooks |
| `tutorial-terraform` | `terraform-tutorial` | AWS secret records, state, IAM, and provider boundaries |
| `tutorial-ec2-image-builder` | `ec2-image-builder-tutorial` | AMI recipes, components, build pipelines, testing, and distribution |
| `tutorial-aws-elastic-beanstalk` | `aws-elastic-beanstalk-tutorial` | CodePipeline and CodeBuild delivery into Elastic Beanstalk environments |
| `tutorial-proxmox` | `proxmox-tutorial` | Westmere-EP, the working 7.4 baseline, storage, networking, and NUMA |
| `tutorial-rke2` | `rke2-tutorial` | Control plane, agent registration, networking, and readiness |
| `tutorial-argo-cd` | `argo-cd-tutorial` | Git reconciliation, sync, health, and project boundaries |
| `tutorial-helm` | `helm-tutorial` | Charts, values, releases, and the monitoring handoff |
| `tutorial-python3` | `python3-tutorial` | Standard-library JSON parsing and lab inspection |
| `tutorial-codex` | `codex-tutorial` | Repository instructions, diffs, verification, and authorization |
| `tutorial-github-actions` | `github-actions-tutorial` | Paired Bamboo/Actions concepts and the standard Argo deployment |
| `tutorial-bamboo` | `bamboo-tutorial` | Paired Bamboo/Actions lesson and flash cards |
| `tutorial-azure-devops` | `azure-devops-tutorial` | YAML stages, jobs, agents, artifacts, deployment environments, and service connections |
| `tutorial-gitlab-ci` | `gitlab-ci-tutorial` | Stages, jobs, rules, and runners |
| `tutorial-jenkins` | `jenkins-tutorial` | Jenkinsfile, agents, stages, and credential boundaries |
| `tutorial-observability` | `observability-tutorial` | Proxmox metrics, PromQL, Grafana, and troubleshooting |

All services are ClusterIP in the `tutorials` namespace. Each topic serves its own `tutorial.json` and can sync independently. Traefik routes each topic at a fixed same-origin `/api/<topic>` path; portal nginx only serves static files. A missing topic displays an unavailable message while the other topics remain usable.

## Deploy and use

The T410 deployment is live and its Applications sync from the [private project repository](https://github.com/considerable/rke2-proxmox). For a rebuild, use the steps below.

1. Register the private GitHub repository in Argo CD with a read-only SSH deploy key and trusted GitHub SSH host keys.
2. Bootstrap the TLS Secret using [the ingress runbook](ingress/README.md), then apply the [project and eighteen Applications](../../gitops/tutorials.yaml) against the verified T410 RKE2 context. Argo CD then reconciles each component from `main`.
3. Run the Ansible TCP forwarding playbook from the ingress runbook and open https://192.168.12.135/ (Wi-Fi) or the reachable wired address. TLS terminates at Traefik, not Proxmox.

See [the ingress architecture and Mermaid diagram](ingress/README.md) for rebuild, certificate trust and diagnostic forwarding commands.

## Maintain a lesson

Edit the topic’s `tutorial.json`. Keep card IDs stable so the browser can retain progress. Push the reviewed change to Git. The topic Application syncs the hashed ConfigMap and rolls its own Deployment. The portal or other decks do not need redeployment for a lesson-only change. To add a topic, add a deck overlay, a portal catalog entry and Traefik ingress path, and an Argo CD Application.

```sh
sh ci/validate-gitops.sh
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/ansible
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/ec2-image-builder
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/aws-elastic-beanstalk
curl --cacert /PRIVATE/PATH/tutorial-ingress.crt https://192.168.12.135/api/azure-devops
```

## References for the Codex and CI/CD decks

- [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitLab CI/CD YAML syntax](https://docs.gitlab.com/ci/yaml/)
- [Jenkins Declarative Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)

## EC2 Image Builder references

- [What is EC2 Image Builder?](https://docs.aws.amazon.com/imagebuilder/latest/userguide/what-is-image-builder.html)
- [Start an image pipeline execution (AWS CLI)](https://docs.aws.amazon.com/cli/latest/reference/imagebuilder/start-image-pipeline-execution.html)

## AWS Elastic Beanstalk and CodePipeline references

- [Elastic Beanstalk deploy action for CodePipeline](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-Beanstalk.html)
- [Deploying application versions to Elastic Beanstalk](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/using-features.deploy-existing-version.html)

## Azure DevOps Pipelines references

- [Azure Pipelines YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/?view=azure-pipelines)
- [Stages in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)

## Observability references

- [T410 monitoring runbook](../monitoring/README.md)
- [Prometheus jobs and instances](https://prometheus.io/docs/concepts/jobs_instances/)
- [Grafana data sources](https://grafana.com/docs/grafana/latest/datasources/)

## Bamboo and image locations

Bamboo uses `apps/tutorials/bamboo` directly, exactly like the other topics. Lessons and cards are served together by its BusyBox topic microservice. [RUNTIME.md](../../RUNTIME.md) explains Docker Hub images, RKE2 containerd caches and ConfigMap content. [Paired CI teaching material](../../ci/DUAL-CI.md) does not require a CI server or special publisher.
