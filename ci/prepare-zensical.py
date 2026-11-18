#!/usr/bin/env python3
"""Generate the deterministic, bounded ConfigMap input from canonical Markdown."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTAL = ROOT / 'apps/tutorials/portal'


def bundle():
    catalog = json.loads((PORTAL / 'catalog.json').read_text())
    group_order = ['IaC', 'Infrastructure', 'CI/CD', 'AI/SI', 'Languages', 'Observability']
    if any(v.get('group') not in group_order for v in catalog):
        raise ValueError('Every topic must have a supported navigation group')
    nav = [{'Home': 'index.md'}]
    for group in group_order:
        topics = [{v['title']: 'tutorials/' + v['id'] + '.md'} for v in catalog if v['group'] == group]
        if topics:
            nav.append({group: topics})
    config = (PORTAL / 'zensical.toml').read_text()
    config = config.replace('# Navigation is generated from catalog.json by ci/prepare-zensical.py.',
                            'nav = ' + toml_nav(nav))
    files = {'zensical.toml': config, 'docs/index.md': (PORTAL / 'index.md').read_text(),
             'docs/catalog.json': (PORTAL / 'catalog.json').read_text(),
             'overrides/main.html': (PORTAL / 'overrides/main.html').read_text()}
    for name in ['portal.css', 'flashcards.js', 'flashcards.css', 'mermaid.LICENSE.txt']:
        files['docs/assets/' + name] = (PORTAL / 'assets' / name).read_text()
    for topic in catalog:
        files['docs/tutorials/' + topic['id'] + '.md'] = (ROOT / 'apps/tutorials' / topic['id'] / 'tutorial.md').read_text()
    return json.dumps({'engine': 'zensical==0.1.2', 'files': files}, indent=2, ensure_ascii=False) + '\n'


def toml_nav(value):
    if isinstance(value, list):
        return '[' + ', '.join(toml_nav(v) for v in value) + ']'
    if isinstance(value, dict):
        return '{ ' + ', '.join(json.dumps(k) + ' = ' + toml_nav(v) for k, v in value.items()) + ' }'
    return json.dumps(value)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    content = bundle()
    if len(content.encode()) > 700_000:
        raise SystemExit('Source bundle approaches the Kubernetes ConfigMap limit; use an image build instead')
    target = PORTAL / 'site-source.json'
    if args.check:
        if not target.exists() or target.read_text() != content:
            raise SystemExit('Run python3 ci/prepare-zensical.py and commit the refreshed source bundle')
        print('Zensical source bundle is current')
    else:
        target.write_text(content)
        print('Generated Zensical source bundle (' + str(len(content.encode())) + ' bytes)')


if __name__ == '__main__':
    main()
