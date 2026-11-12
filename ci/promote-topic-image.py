#!/usr/bin/env python3
"""Prepare a topic-only Git change from a reviewed BuildKit metadata file."""
import argparse
import json
from pathlib import Path
import re

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('topic')
p.add_argument('metadata', type=Path)
p.add_argument('--owner', required=True)
a = p.parse_args()
if not re.fullmatch(r'[a-z0-9-]+', a.topic) or not re.fullmatch(r'[a-z0-9-]+', a.owner):
    p.error('Invalid topic or owner')
root = Path(__file__).resolve().parent.parent
folder = root / 'apps/tutorials' / a.topic
if not (folder / 'tutorial.json').is_file():
    p.error('Unknown topic')
digest = json.loads(a.metadata.read_text()).get('containerimage.digest', '')
if not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
    p.error('BuildKit metadata must contain a sha256 containerimage.digest')
# A topic-specific patch drops only the content mount, keeping the base probes,
# security context, labels and resources. No shared base or other topic is changed.
patch = {'apiVersion': 'apps/v1', 'kind': 'Deployment', 'metadata': {'name': 'tutorial'},
         'spec': {'template': {'spec': {
             'imagePullSecrets': [{'name': 'tutorial-ghcr-pull'}],
             'containers': [{'name': 'content', 'image': f'ghcr.io/{a.owner}/t410-tutorial-{a.topic}@{digest}',
                             'volumeMounts': [{'$patch': 'delete', 'name': 'content'}]}],
             'volumes': [{'$patch': 'delete', 'name': 'content'}]}}}}
kustomization = folder / 'kustomization.yaml'
s = kustomization.read_text()
if 'image-patch.json' not in s and '\npatches:' in s:
    p.error('Existing patches require manual review')
(folder / 'image-patch.json').write_text(json.dumps(patch, indent=2) + '\n')
if 'image-patch.json' not in s:
    kustomization.write_text(s + '\npatches:\n  - path: image-patch.json\n')
print(f'Prepared {a.topic} digest patch. Render, review and commit it; no push or deployment performed.')
