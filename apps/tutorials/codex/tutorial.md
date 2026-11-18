# Codex for safe lab changes

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart TD
    Request[User task] --> Context[Read AGENTS and project docs]
    Context --> Change[Make scoped changes]
    Change --> Checks[Validate and peer review]
    Checks --> Publish[Authorized commit and deployment]
    Publish --> Evidence[Verify and report evidence]
```

## 01 / Start in the project

Open rke2-proxmox as the workspace. Codex uses AGENTS.md for repository instructions. Here those instructions describe the VM placement, the review process, and which operations require authorization.

```bash
cat AGENTS.md
```

## 02 / Write a task with a checkable outcome

Name the files to change, the behavior to preserve, and how to verify success. For a tutorial edit, ask Codex to keep card IDs stable, render the deck overlay, and show the diff before any live sync.

```bash
git diff -- apps/tutorials
kubectl kustomize apps/tutorials/codex
```

## 03 / Review changes and verification

Ask Codex to explain the diff and report which checks actually ran. A rendered manifest checks composition. The live Argo CD sync and portal route check establish whether deployment worked.

```bash
sh ci/validate-gitops.sh
git diff --check
```

## 04 / Keep privileged work separate

Give Codex only the access needed for the task. Keep kubeconfigs, iDRAC passwords, SSH private keys, and Terraform state out of prompts and Git. For lab power, use the checked-in Ansible playbooks and verify the target and authorization.

```bash
ansible-playbook -i ansible/power.ini.example ansible/start-lab.yml --syntax-check
```

## Flash-card practice

<div class="flashcards" data-topic="codex" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/codex)
