#!/usr/bin/env python3
"""Build the same pinned Zensical source bundle locally or in the init container."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request

MERMAID_URL = 'https://cdn.jsdelivr.net/npm/mermaid@12.3.0/dist/mermaid.min.js'
MERMAID_SHA256 = '336df803d87a38b70a01e736e666c8f7601d2ce42f5e47c8fafe5d721074b9a3'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, default=Path(__file__).with_name('site-source.json'))
    p.add_argument('--work', type=Path, required=True)
    args = p.parse_args()
    if importlib.metadata.version('zensical') != '0.1.2':
        raise RuntimeError('Install zensical==0.1.2 for this build')
    source = json.loads(args.source.read_text())
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for name, content in source['files'].items():
        rel = Path(name)
        if rel.is_absolute() or '..' in rel.parts:
            raise ValueError('Unsafe source path')
        target = work / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    asset = work / 'docs/assets/vendor/mermaid.min.js'
    asset.parent.mkdir(parents=True, exist_ok=True)
    if not asset.exists() or hashlib.sha256(asset.read_bytes()).hexdigest() != MERMAID_SHA256:
        with urllib.request.urlopen(MERMAID_URL, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != MERMAID_SHA256:
            raise RuntimeError('Mermaid dependency checksum mismatch')
        asset.write_bytes(data)
    env = dict(os.environ)
    env['PATH'] = str(Path(sys.executable).parent) + os.pathsep + env.get('PATH', '')
    subprocess.run(['zensical', 'build', '--strict', '--config-file', str(work / 'zensical.toml')],
                   cwd=work, env=env, check=True)


if __name__ == '__main__':
    main()
