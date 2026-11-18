# Python 3 for lab inspection

> This lesson describes the lab or a learning exercise. Commands are examples; review targets before running them.

## Visual overview

```mermaid
flowchart LR
    Input[JSON input] --> Parse[Python standard-library parser]
    Parse --> Validate[Validate expected structure]
    Validate --> Report[Produce a safe report]
    Validate --> Failure[Fail visibly on invalid input]
```

## 01 / Start with the interpreter and the standard library

Run these examples on the Mac or another operator machine with Python 3 and the appropriate lab access. The portal uses browser JavaScript. Python is useful here for reading manifests and command output without adding an application dependency.

```bash
python3 --version
python3 -m json.tool apps/tutorials/python3/cards.json
```

## 02 / Parse Kubernetes JSON

kubectl can emit JSON. Python’s json.load reads it from stdin. Loop through items and print the metadata name. Confirm the kubeconfig context before querying the lab.

```bash
kubectl config current-context
kubectl get nodes -o json | python3 -c 'import json, sys; print("\n".join(n["metadata"]["name"] for n in json.load(sys.stdin)["items"]))'
```

## 03 / Filter Argo CD application health

Use dict.get for optional status fields. An Application can exist before Argo CD has filled in its health status. This example prints only names whose health status is Healthy.

```bash
kubectl -n argocd get applications -o json | python3 -c 'import json, sys; [print(a["metadata"]["name"]) for a in json.load(sys.stdin)["items"] if a.get("status", {}).get("health", {}).get("status") == "Healthy"]'
```

## 04 / Inspect a deck without a cluster

pathlib reads local files and json.loads parses their contents. Inspect the card count before committing. Keep identifiers stable and avoid pulling credential values into examples or logs.

```bash
python3 -c 'import json; from pathlib import Path; d = json.loads(Path("apps/tutorials/rke2/cards.json").read_text()); print(d["title"], len(d["cards"]))'
```

## Flash-card practice

<div class="flashcards" data-topic="python3" aria-label="Flash-card practice"><p>Loading flash cards…</p></div>

[View the raw Markdown source](/source/python3)
