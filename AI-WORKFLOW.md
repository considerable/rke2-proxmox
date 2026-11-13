# AI-assisted build workflow

Use [AGENTS.md](AGENTS.md) as the shared instructions. Codex reads it from the project. With Kiro CLI, Claude Code, Gemini CLI, or another coding agent, start in this directory and explicitly ask it to read the file. For model-only tools such as a raw Grok, Meta/Llama, or Bedrock endpoint, share a reviewed brief and relevant excerpts, then review the returned patch locally. Keep one agent responsible for each change.

## Start in VS Code

1. Use **File → Open Folder** to open `rke2-proxmox` itself. Open **Chat** and start a new session for this folder. If you use the separate **Agents** window, select this local folder and an available harness there. The editor Chat view also supports the built-in **Local** harness.
2. If the picker offers **Plan**, use it to review the approach first. Then select **Agent** when you want file edits. Paste the host provisioning assignment below, including the request to read `AGENTS.md`. Review terminal requests and the resulting changes before accepting them.
3. Start a fresh session for guest configuration or lab power if the work touches a separate playbook. A separate review session can check the changes without editing them. Keep live infrastructure and cluster commands for an operator-run deployment.

The VS Code Local and Copilot harnesses support workspace-root `AGENTS.md`. Local uses the `chat.useAgentsMdFile` setting, enabled by default. Claude uses `CLAUDE.md` for automatic project instructions, so explicitly reference `AGENTS.md` in the assignment if using that harness. The picker shows options available to your VS Code installation and account. A local session runs tools on your machine, while model inference can still use a hosted service. [VS Code agent picker](https://code.visualstudio.com/docs/agents/run/agent-harnesses) · [Instruction file support](https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference)

If your **Agents** tab is inside **Chat: Open Customizations**, it manages custom agent profiles. Start the task from Chat or the Agents window. The built-in agent can use the project instructions without a custom profile. [VS Code custom agents](https://code.visualstudio.com/docs/agent-customization/custom-agents)

## First assignment — Proxmox host provisioning

> Read AGENTS.md, ARCHITECTURE.md, and proxmox/provision-pve7-guests.sh. Work from the verified VM IDs, SSD datastore, and NUMA placement. Propose changes that preserve existing guests and check the live inventory without mutating it. If moving provisioning into Ansible, use a separate host playbook and compare against the existing VM configuration before applying changes.

## Second assignment — Ansible

> Read AGENTS.md and ANSIBLE.md. Review the existing guest and power playbooks under ansible/. Keep host and guest inventories separate. Preserve the pinned RKE2 release, protect join tokens and AWS secret output, and verify safe reruns. Validate syntax and use a read-only power check or simulation before any authorized power operation.

## Third assignment — review and smoke test

> Review the Terraform and Ansible changes against AGENTS.md. Check native Proxmox command options, inventory targeting, secret handling, and retry behavior. For AWS changes, verify that Terraform state holds metadata only. Report which checks ran. After the operator brings up the cluster and confirms the kubeconfig context, use the monitoring runbook to verify the exporter rollout and Prometheus scrape.

## GitOps validation

Run `sh ci/validate-gitops.sh` for changes to the Kubernetes apps or monitoring chart. It renders the Kustomize apps and pinned Helm chart without cluster access. For live deployment, use the [monitoring runbook](apps/monitoring/README.md) and confirm the RKE2 context before bootstrapping Argo CD Applications.

## Optional Bedrock review from the AWS CLI

Use a configured AWS profile and a Converse-compatible model ID or inference profile in your chosen region. Inference may be billed. Run this from the project root after reviewing the contents of `AGENTS.md`. The example sends that file and a static question to Bedrock and displays text for review. It uses Python 3 to construct the request.

```sh
: "${AWS_PROFILE:?Set your AWS profile}"
: "${AWS_REGION:?Set your Bedrock region}"
: "${BEDROCK_MODEL_ID:?Set a Converse-compatible model ID or inference profile}"
messages="$(python3 -c '
import json
from pathlib import Path
rules = Path("AGENTS.md").read_text()
task = "Review the Proxmox and Ansible workflow. List required inputs and validation checks."
print(json.dumps([{"role": "user", "content": [{"text": rules + "\n\n" + task}]}]))
')" &&
aws --profile "$AWS_PROFILE" --region "$AWS_REGION" bedrock-runtime converse \
  --model-id "$BEDROCK_MODEL_ID" \
  --messages "$messages" \
  --query 'output.message.content[?text].text' \
  --output text
```

The CLI call performs inference. A separate client would be needed to give the model filesystem or shell tools. [AWS CLI Converse example](https://docs.aws.amazon.com/bedrock/latest/userguide/getting-started-api-ex-cli.html)

For tutorial access and routing work, read [RUNTIME.md](RUNTIME.md) and [the Traefik ingress runbook](apps/tutorials/ingress/README.md). Keep portal nginx static-only, route topic APIs in Traefik, and fetch TLS values from AWS through the bootstrap. Do not confuse optional image/CI exercises with the deployed ConfigMap architecture.
