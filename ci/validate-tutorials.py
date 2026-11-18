#!/usr/bin/env python3
"""Validate canonical Markdown/cards and their exact deployment wiring."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / 'apps/tutorials'


def validate():
    catalog = json.loads((BASE / 'portal/catalog.json').read_text())
    ids = [v['id'] for v in catalog]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate catalog ID')
    routes = [json.loads(x) for x in (BASE / 'ingress/routes.yaml').read_text().split('\n---\n')]
    applications = (ROOT / 'gitops/tutorials.yaml').read_text()
    for prefix, name in [('/api/', 'tutorial-topics'), ('/source/', 'tutorial-markdown')]:
        route = next(v for v in routes if v['kind'] == 'Ingress' and v['metadata']['name'] == name)
        paths = route['spec']['rules'][0]['http']['paths']
        if {p['path'] for p in paths} != {prefix + topic for topic in ids}:
            raise ValueError('Ingress/catalog mismatch: ' + name)
        for path in paths:
            if path['pathType'] != 'Exact' or path['backend']['service']['name'] != path['path'].removeprefix(prefix) + '-tutorial':
                raise ValueError('Unexpected topic target')
    for topic in ids:
        folder = BASE / topic
        md = (folder / 'tutorial.md').read_text()
        diagrams = re.findall(r'^```mermaid\s*\n(.+?)^```\s*$', md, re.M | re.S)
        if not diagrams or not all(d.strip() for d in diagrams):
            raise ValueError(topic + ': missing Mermaid visualization')
        if f'data-topic="{topic}"' not in md:
            raise ValueError(topic + ': flash-card widget is missing')
        data = json.loads((folder / 'cards.json').read_text())
        if (folder / 'tutorial.json').exists() or 'sections' in data:
            raise ValueError(topic + ': legacy lesson JSON is not a canonical source')
        if data['id'] != topic or len(data['cards']) < 10:
            raise ValueError(topic + ': invalid deck')
        if len({c['id'] for c in data['cards']}) != len(data['cards']):
            raise ValueError(topic + ': duplicate card IDs')
        if any(not all(isinstance(c.get(k), str) and c[k].strip() for k in ['id', 'question', 'answer']) for c in data['cards']):
            raise ValueError(topic + ': empty card field')
        if topic in ('bamboo', 'github-actions') and any('Bamboo' not in c['answer'] or 'GitHub Actions' not in c['answer'] for c in data['cards']):
            raise ValueError(topic + ': paired answers are missing')
        if f'name: tutorial-{topic}\n' not in applications or f'path: apps/tutorials/{topic}\n' not in applications:
            raise ValueError(topic + ': Argo registration missing')
    subprocess.run(['python3', str(ROOT / 'ci/prepare-zensical.py'), '--check'], check=True)
    print(f'{len(ids)} Markdown lessons with Mermaid, cards and API/source route mappings validated')


if __name__ == '__main__':
    validate()
