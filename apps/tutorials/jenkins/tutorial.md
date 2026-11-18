# Jenkins Pipeline for lab validation

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    Git[Jenkinsfile in Git] --> Controller[Jenkins controller]
    Controller --> Agent[Agent runs stages]
    Agent --> Test[Test and package]
    Test --> Artifact[Versioned artifact]
    Artifact --> Deploy[Authorized deployment]
    Deploy --> Verify[Verify target application]
```

## 01 / Describe CI as code

A Jenkinsfile defines Pipeline steps in version control. A multibranch job can discover branches containing it. This is a learning example. Jenkins is not part of the live T410 deployment.

```bash
sh ci/validate-gitops.sh
```

## 02 / Use an agent with the right tools

The Declarative Pipeline example selects an agent labeled lab-validation. Configure a matching agent with Git, Helm, kubectl, and chart access. A Pipeline from SCM or Multibranch job normally checks out the repository automatically with this agent configuration.

```bash
pipeline {
  agent { label 'lab-validation' }
  stages {
    stage('Validate manifests') {
      steps {
        sh 'sh ci/validate-gitops.sh'
      }
    }
  }
}
```

## 03 / Keep credentials out of validation

The pipeline renders manifests without cluster access. If a separate job needs a credential, use a scoped Jenkins credential binding and avoid echoing its value. Keep untrusted branch jobs away from privileged agents.

```bash
git diff --check
sh ci/validate-gitops.sh
```

## 04 / Use Argo CD for deployment

A green Jenkins build means the commands in the job passed. Argo CD still reconciles the live tutorial services from main. Verify the deployment’s revision and health separately.

```bash
kubectl -n argocd get application tutorial-jenkins
kubectl -n tutorials rollout status deployment/jenkins-tutorial
```

## Flash-card practice

<div class="flashcards" data-topic="jenkins" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/jenkins)
