<section class="lab-hero" markdown="1">
<div class="lab-hero-layout" markdown="1">
<div class="lab-hero-copy" markdown="1">

<p class="lab-eyebrow"><span class="lab-eyebrow-mark" aria-hidden="true"></span> HANDS-ON INFRASTRUCTURE · T410 / RKE2</p>

# Learn the systems behind your lab

<p class="lab-hero-lead">Explore how the T410 lab fits together, from Proxmox and RKE2 to GitOps, automation, and observability.</p>

<p class="lab-hero-actions"><a class="lab-button lab-button--primary" href="#learning-paths">Explore learning paths <span aria-hidden="true">→</span></a><a class="lab-button" href="tutorials/proxmox/">See the lab architecture</a></p>

<div class="lab-hero-stats" aria-label="Portal overview">
  <div><strong>16</strong><span>focused tutorials</span></div>
  <div><strong>Mermaid</strong><span>visual explanations</span></div>
  <div><strong>Cards</strong><span>practice as you learn</span></div>
</div>
</div>
<div class="lab-hero-art" aria-hidden="true">
<svg viewBox="0 0 440 340" role="presentation">
  <defs>
    <linearGradient id="lab-art-wash" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#e4e9ff"/>
      <stop offset="1" stop-color="#d9f4ed"/>
    </linearGradient>
    <linearGradient id="lab-art-node" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#6677e8"/>
      <stop offset="1" stop-color="#4356c9"/>
    </linearGradient>
  </defs>
  <circle class="lab-art-orbit" cx="220" cy="170" r="151"/>
  <circle class="lab-art-wash" cx="220" cy="170" r="121" fill="url(#lab-art-wash)"/>
  <path class="lab-art-link" d="M142 111 178 203m124-91-38 91M220 141v52"/>
  <rect class="lab-art-card" x="48" y="58" width="166" height="82" rx="18"/>
  <circle class="lab-art-icon-blue" cx="76" cy="86" r="13"/>
  <path class="lab-art-icon-line" d="M76 78v16m-7-8h14m-12-5 10 10m0-10-10 10"/>
  <text class="lab-art-label" x="98" y="88">Git repository</text>
  <text class="lab-art-detail" x="68" y="119">lessons · manifests · code</text>
  <rect class="lab-art-card" x="226" y="58" width="166" height="82" rx="18"/>
  <circle class="lab-art-icon-teal" cx="254" cy="86" r="13"/>
  <path class="lab-art-icon-line" d="M248 87h12m-6-6v12m-5-9 10 6m0-6-10 6"/>
  <text class="lab-art-label" x="276" y="88">Argo CD</text>
  <text class="lab-art-detail" x="246" y="119">sync · health · delivery</text>
  <rect class="lab-art-core" x="118" y="190" width="204" height="104" rx="23"/>
  <text class="lab-art-core-title" x="220" y="222" text-anchor="middle">RKE2 ON PROXMOX</text>
  <rect class="lab-art-vm" x="141" y="239" width="69" height="34" rx="10"/>
  <rect class="lab-art-vm" x="230" y="239" width="69" height="34" rx="10"/>
  <circle class="lab-art-status" cx="155" cy="256" r="4"/>
  <circle class="lab-art-status" cx="244" cy="256" r="4"/>
  <text class="lab-art-vm-label" x="175" y="260">server</text>
  <text class="lab-art-vm-label" x="264" y="260">agents</text>
</svg>
</div>
</div>
</section>

<section id="learning-paths" class="lab-learning" markdown="1">
## Choose a place to begin

<p class="lab-section-lead">Short, visual lessons connect the tools to the real T410 deployment.</p>

<div class="lab-feature-grid">
  <a class="lab-feature-card" href="tutorials/proxmox/">
    <span class="lab-feature-icon lab-feature-icon--blue" aria-hidden="true">
      <svg viewBox="0 0 32 32"><rect x="5" y="6" width="22" height="8" rx="2"/><rect x="5" y="18" width="22" height="8" rx="2"/><path d="M9 10h.01M9 22h.01M14 10h10M14 22h10"/></svg>
    </span>
    <span class="lab-feature-copy"><span class="lab-feature-kicker">01 · UNDERSTAND</span><strong>Trace the lab architecture</strong><span>Follow Proxmox, VM placement, RKE2, and the network that connects them.</span></span>
    <span class="lab-feature-arrow" aria-hidden="true">↗</span>
  </a>
  <a class="lab-feature-card" href="tutorials/argo-cd/">
    <span class="lab-feature-icon lab-feature-icon--teal" aria-hidden="true">
      <svg viewBox="0 0 32 32"><path d="M7 8h7l3 4h8M25 12l-3-3m3 3-3 3M7 24h7l3-4h8M25 20l-3-3m3 3-3 3"/><circle cx="7" cy="8" r="2"/><circle cx="7" cy="24" r="2"/><circle cx="25" cy="12" r="2"/><circle cx="25" cy="20" r="2"/></svg>
    </span>
    <span class="lab-feature-copy"><span class="lab-feature-kicker">02 · CONNECT</span><strong>See how Git becomes running apps</strong><span>Explore Argo CD, Helm, and the independent services in the cluster.</span></span>
    <span class="lab-feature-arrow" aria-hidden="true">↗</span>
  </a>
  <a class="lab-feature-card" href="tutorials/ansible/">
    <span class="lab-feature-icon lab-feature-icon--violet" aria-hidden="true">
      <svg viewBox="0 0 32 32"><rect x="6" y="5" width="20" height="22" rx="4"/><path d="M11 12h10M11 17h6m-6 5 2 2 5-5"/></svg>
    </span>
    <span class="lab-feature-copy"><span class="lab-feature-kicker">03 · PRACTICE</span><strong>Test what you remember</strong><span>Reveal answers, revisit tricky cards, and keep progress in this browser.</span></span>
    <span class="lab-feature-arrow" aria-hidden="true">↗</span>
  </a>
</div>
</section>

## The lab at a glance

This is a hands-on learning portal for the T410 RKE2 lab. Each lesson pairs a practical walkthrough with a Mermaid diagram and flash-card practice.

```mermaid
flowchart LR
    Git[Private Git repository] --> Argo[Argo CD]
    Argo --> Portal[Zensical build and static nginx portal]
    Argo --> Topics[Independent topic services]
    Browser[Your browser] --> TLS[Traefik HTTPS]
    TLS --> Portal
    TLS --> Cards[Flash-card APIs and raw Markdown]
    Cards --> Topics
```

## How to learn

1. Read a lesson and follow its diagram.
2. Treat commands as examples: check the target before running them.
3. Reveal a card's answer, mark it learned, and revisit the cards you missed.

Your learning progress stays in this browser. Existing progress from the previous portal uses the same storage key and card IDs. Changing browser or HTTPS origin can give you a separate progress store.

## Useful lab links

- [Argo CD](/argocd/) — deployments and synchronization.
- [Headlamp](https://192.168.12.135:9443/) — inspect the cluster with a viewer token.
- [Proxmox VE](https://192.168.12.135:8006/) — the physical host and VMs.
- [Source repository](https://github.com/considerable/rke2-proxmox) — manifests, Markdown and runbooks.

The T410 hosts the learning services. Lessons about AWS and Azure describe exercises; they do not imply those cloud environments or pipelines are running.
