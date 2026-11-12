# Bamboo evaluation server

Argo CD owns the pinned Bamboo 12.0.0 / Java 21 server in namespace `bamboo`. Ansible prepares `/var/lib/t410-bamboo` on `rke2-worker-2`, then a static local PV binds its home directory there. The worker disk had 53 GiB free before deployment. The PV requests 8 GiB but a local directory does not enforce a disk quota. It is retained on deletion and tied to this worker. It is not resilient to losing the VM or T410.

```sh
ansible-playbook -i YOUR_PRIVATE_INVENTORY ansible/bamboo-storage.yml
kubectl apply -f gitops/bamboo.yaml
kubectl -n bamboo port-forward service/bamboo 18446:8085
```

Argo needs a repository credential scoped to project `t410-bamboo` for the private repository. The live bootstrap reuses the existing read-only repository deploy key in a separately project-scoped Secret; no key is committed.

Verified live on 2026-11-12: Argo reported Synced/Healthy, the PVC was Bound, and HTTP returned “Bamboo setup wizard - Atlassian Bamboo”. Open http://127.0.0.1:18446/ while the forward runs. This is an evaluation installation: the server cannot be activated without a valid license. Atlassian ended self-service Data Center trial generation on March 30, 2026; existing customers can request evaluation access through support. See the [dual CI learning path](../../ci/DUAL-CI.md) for practice that runs through GitHub Actions. Keep any eventual credentials in AWS Secrets Manager. H2 is for evaluation only. The server has a 1–2 GiB JVM heap, 2 GiB memory request and 4 GiB container limit. A TCP readiness probe confirms a listening server, not license activation or successful builds.

The server has no GitHub credential or build agent injected. [Build scripts and GHCR retention](../../ci/BAMBOO.md) describe the next integration steps. Do not enable untrusted builds with broad host or GitHub access.

References: [Bamboo pricing/trial](https://www.atlassian.com/software/bamboo/pricing), [supported platforms](https://confluence.atlassian.com/bamboo1200/supported-platforms-1680480372.html), [Atlassian container setup](https://support.atlassian.com/bamboo/kb/how-to-configure-bamboo-docker-container-to-avoid-first-time-setup-pages/).
