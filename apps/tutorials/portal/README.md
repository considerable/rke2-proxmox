# Zensical tutorial portal

The portal is a **Zensical 0.1.2 documentation site** built from canonical Markdown lessons. Each tutorial has a topic-specific Mermaid diagram and an embedded flash-card component. The page HTML/navigation/search come from Zensical; the small card component is project JavaScript, not a frontend framework.

Open https://192.168.12.135/ (Wi-Fi) or https://192.168.12.168/ over a working Ethernet link. Traefik terminates HTTPS with the existing AWS-backed certificate. Argo CD remains at `/argocd/`.

```mermaid
flowchart LR
    Markdown[Each topic: tutorial.md] --> Bundle[Generated site-source.json]
    Assets[Zensical config and card UI] --> Bundle
    Bundle --> Init[Pinned Zensical init container]
    Init --> Files[Static HTML and local JS/CSS on emptyDir]
    Files --> Nginx[Unprivileged nginx]
    Browser[Browser] --> TLS[Traefik HTTPS]
    TLS -->|Lesson pages and assets| Nginx
    TLS -->|/api/topic to /cards.json| Topics[Independent BusyBox topic services]
    TLS -->|/source/topic to /tutorial.md| Topics
    JSON[Each topic: cards.json] --> Topics
    Markdown --> Topics
```

## Sources and authoring

- `apps/tutorials/<topic>/tutorial.md`: the authored lesson, at least one Mermaid fence, and its card-widget placeholder.
- `apps/tutorials/<topic>/cards.json`: topic ID/title and question/answer cards. Keep card IDs stable to preserve progress.
- `catalog.json`: navigation metadata for every topic, including its `group`. The sidebar has two levels: collapsible groups (IaC, Infrastructure, CI/CD, AI/SI, Languages, Observability) and topic links. There is no extra Tutorials nesting level. Assign one of these groups when adding a topic; the generator rejects unknown/missing groups.
- `zensical.toml`, `index.md`, `assets/`, `overrides/`: site configuration, repository link/name in the header, responsive homepage artwork and colors, and custom card UI.
- `site-source.json`: **generated**, deterministic build input for GitOps. Do not edit it manually.

```sh
python3 ci/prepare-zensical.py
python3 ci/validate-tutorials.py
sh ci/validate-gitops.sh
# Review and commit the canonical files and refreshed source bundle together.
```

The generator packages all Markdown into a bounded source ConfigMap without loading files across Kustomize roots. CI rejects stale generated input and requires a nonempty Mermaid diagram in every tutorial. It is not a substitute for testing the diagrams in a browser.

**Markdown changes roll the portal build and that topic's raw-source service. Card-only changes roll only that topic service.** Other topic services retain independent Argo Applications. Compiled lesson HTML is centralized in the portal, so independent card/raw-source deployment does not mean each topic has its own Zensical renderer.

## Build and runtime

The init image is the official `zensical/zensical:0.1.2`, pinned by OCI digest. It unpacks the source bundle into a writable build volume and runs a strict Zensical build. It requests 100m CPU / 128 MiB RAM and is limited to 1 CPU / 512 MiB. These init requests contribute to the pod's scheduling reservation even after the build completes. The nginx serving container retains its 24 MiB request / 64 MiB limit. No Zensical preview server stays running.

Mermaid 12.3.0 is fetched during the build from a pinned URL and verified against a checked-in SHA-256. It and its MIT license are served locally in the generated site; the browser does not need a Mermaid CDN or Google Fonts. The homepage artwork uses inline SVG and the local stylesheet, so it adds no external runtime asset. A cold/restarted portal build needs outbound HTTPS for this dependency (and the builder image when uncached). A failed build keeps the new pod unready; the rolling Deployment keeps the previous healthy pod available during an ordinary update. EmptyDir output is rebuilt after pod replacement, not backed up.

The source bundle is currently well below the Kubernetes ConfigMap limit; generation fails above 700 KB. The build/output volume is bounded to 128 MiB. If the site outgrows this model, move generation to CI and ship a static image rather than growing ConfigMaps indefinitely. No custom image or GHCR credential is introduced by this implementation.

A local build uses an isolated Python 3.11+ environment:

```sh
python3 -m venv /PRIVATE/PATH/zensical-venv
/PRIVATE/PATH/zensical-venv/bin/pip install zensical==0.1.2
/PRIVATE/PATH/zensical-venv/bin/python apps/tutorials/portal/build-site.py \
  --work /PRIVATE/PATH/zensical-preview
# Output: /PRIVATE/PATH/zensical-preview/site
```

## Browser behavior

Lesson HTML is rendered at build time; it is not fetched from a lesson JSON API. Zensical renders Mermaid in the browser using the local pinned runtime. The custom widget fetches `/api/<topic>` card JSON, uses textContent for question/answer text, supports reveal/previous/next/learned state, and retains the `t410-lab-learned-v1` localStorage key. Progress is per browser origin; switching between IPs gives separate storage.

CSP stays same-origin for scripts, connections and assets, with inline script/style support required by the generated theme and Mermaid. Markdown is trusted, reviewed repository content, not an untrusted upload feature. Raw Markdown is available at `/source/<topic>`; pages are `/tutorials/<topic>/`.

See [ingress](../ingress/README.md), [runtime map](../../../RUNTIME.md) and [Zensical diagrams](https://zensical.org/docs/authoring/diagrams/).

## Verified deployment

On 2026-11-18 the official builder completed on T410 and the portal reported Synced/Healthy. All sixteen HTTPS lesson pages, card APIs and raw Markdown endpoints passed, with card/source content matching the repository exactly. Browser checks confirmed diagrams and loaded card widgets on every topic, live search results, reveal/next behavior and saved-progress reload in the preview. The retired tutorial.json files and legacy section fields were removed after the compatible cutover.
