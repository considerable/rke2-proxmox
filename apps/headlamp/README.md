# Headlamp cluster overview

Headlamp shows RKE2 nodes, namespaces, workloads, logs, events, storage, and current node and pod metrics when the metrics API is available. The chart is pinned to 0.46.0 and runs as a single ClusterIP service in `headlamp`. The chart's default administrator binding is disabled. Login uses an expiring token for the dedicated read-only `headlamp-viewer` account.

Argo CD owns the chart and viewer RBAC through [the project and Application](../../gitops/headlamp.yaml). The separate `t410-headlamp` project accepts the official chart repository and this private Git repository. It uses a project-scoped read-only repository credential.

## Bootstrap with Ansible

Set an explicit kubeconfig for the T410. Pass the existing read-only GitHub deploy key file when registering the repository for the first time. The key stays outside Git.

```sh
export KUBECONFIG=/path/to/private/lab-kubeconfig
ansible-playbook -i localhost, ansible/headlamp.yml \
  -e headlamp_repo_key_file=/path/to/private/read-only-deploy-key
```

Ansible registers the private repository and applies the Argo CD project and Application, then waits for sync and health. Argo CD performs the installation and reconciles later Git changes. Once repository access exists, the key-file argument can be omitted. Check mode verifies the target API address and skips deployment.

## Open the dashboard

```sh
kubectl -n headlamp port-forward --address 127.0.0.1 svc/headlamp 14466:80
```

Open `http://127.0.0.1:14466/`. On the Mac, copy a temporary login token to the clipboard with:

```sh
ansible-playbook -i localhost, ansible/headlamp-login.yml
```

Paste the token into Headlamp. It is requested for eight hours and can be renewed with the same command. The token is kept out of Ansible output and Git. Kubernetes permissions allow viewing resources and logs, with no Secret access or workload changes.

For a cluster operation, use the appropriate Ansible, Terraform, or GitOps workflow. Live metrics provide a current view, while Grafana and Prometheus hold the available time-series history. [Headlamp installation and authentication](https://headlamp.dev/docs/latest/installation/)
