# T410 Lab School

The portal serves thirteen tutorials with ten flash cards each. Learners can reveal answers, move through a deck, and mark cards learned. Progress stays in the browser. Lesson content is versioned in Git and published through Argo CD.

| Argo CD Application | Service | Content |
| --- | --- | --- |
| `tutorial-portal` | `tutorial-portal` | Catalog, lessons UI, and flash card player |
| `tutorial-ansible` | `ansible-tutorial` | RKE2 provisioning, convergence, and iDRAC power playbooks |
| `tutorial-terraform` | `terraform-tutorial` | AWS secret records, state, IAM, and provider boundaries |
| `tutorial-proxmox` | `proxmox-tutorial` | Westmere-EP, the working 7.4 baseline, storage, networking, and NUMA |
| `tutorial-rke2` | `rke2-tutorial` | Control plane, agent registration, networking, and readiness |
| `tutorial-argo-cd` | `argo-cd-tutorial` | Git reconciliation, sync, health, and project boundaries |
| `tutorial-helm` | `helm-tutorial` | Charts, values, releases, and the monitoring handoff |
| `tutorial-python3` | `python3-tutorial` | Standard-library JSON parsing and lab inspection |
| `tutorial-codex` | `codex-tutorial` | Repository instructions, diffs, verification, and authorization |
| `tutorial-github-actions` | `github-actions-tutorial` | Pull-request triggers, jobs, and runner permissions |
| `tutorial-gitlab-ci` | `gitlab-ci-tutorial` | Stages, jobs, rules, and runners |
| `tutorial-jenkins` | `jenkins-tutorial` | Jenkinsfile, agents, stages, and credential boundaries |
| `tutorial-observability` | `observability-tutorial` | Proxmox metrics, PromQL, Grafana, and troubleshooting |

All services are ClusterIP in the `tutorials` namespace. Each topic serves its own `tutorial.json` and can sync independently. The portal proxies each topic at a fixed same-origin route. A missing topic displays an unavailable message while the other topics remain usable.

## Deploy and use

The T410 deployment is live and its Applications sync from the [private project repository](https://github.com/considerable/rke2-proxmox). For a rebuild, use the steps below.

1. Register the private GitHub repository in Argo CD with a read-only SSH deploy key and trusted GitHub SSH host keys.
2. Apply the [project and fourteen Applications](../../gitops/tutorials.yaml) against the verified T410 RKE2 context. Argo CD then reconciles each component from `main`.
3. Open a local forward and visit `http://127.0.0.1:13080/`.

```sh
kubectl apply -f gitops/tutorials.yaml
kubectl -n tutorials port-forward svc/tutorial-portal 13080:80
```

## Maintain a lesson

Edit the topic’s `tutorial.json`. Keep card IDs stable so the browser can retain progress. Push the reviewed change to Git. The topic Application syncs the hashed ConfigMap and rolls its own Deployment. The portal or other decks do not need redeployment for a lesson-only change. To add a topic, add a deck overlay, a portal catalog entry and proxy route, and an Argo CD Application.

```sh
sh ci/validate-gitops.sh
curl -fsS http://127.0.0.1:13080/api/ansible
```

## References for the Codex and CI/CD decks

- [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitLab CI/CD YAML syntax](https://docs.gitlab.com/ci/yaml/)
- [Jenkins Declarative Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)

## Observability references

- [T410 monitoring runbook](../monitoring/README.md)
- [Prometheus jobs and instances](https://prometheus.io/docs/concepts/jobs_instances/)
- [Grafana data sources](https://grafana.com/docs/grafana/latest/datasources/)

The Bamboo topic covers the current ConfigMap deployment and optional image pipeline preparation. See [Bamboo/GHCR](../../ci/BAMBOO.md) for the uncompleted server and promotion steps.

## Paired Bamboo and GitHub Actions practice

Both topics now offer five lesson sections and fourteen dual Q&A cards. See [the shared release pipeline](../../ci/DUAL-CI.md): GitHub Actions publishes the Bamboo release to Git and Argo applies it. Bamboo Specs provides the corresponding unexecuted teaching example.
