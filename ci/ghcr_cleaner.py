#!/usr/bin/env python3
"""Conservative GHCR retention through the current gh CLI login; preview by default."""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from urllib.parse import quote


def command(args):
    return subprocess.check_output(args, text=True)


def api(endpoint, method='GET'):
    args = ['gh', 'api', '--hostname', 'github.com', '-X', method, endpoint]
    if method == 'GET':
        args += ['--paginate', '--slurp']
        return json.loads(command(args))
    subprocess.run(args, check=True)


def versions(endpoint):
    return [v for page in api(endpoint) for v in page]


def references(value):
    """Include image specs and resolved image IDs, including rollback ReplicaSets."""
    found = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key in ('image', 'imageID') and isinstance(item, str):
                found.add(item.removeprefix('docker-pullable://'))
            else:
                found.update(references(item))
    elif isinstance(value, list):
        for item in value:
            found.update(references(item))
    return found


def manifest_dependencies(image, listed):
    """Protect every index child, including tagged children and nested indexes.

    skopeo uses its own registry auth store. Missing credentials/tool or malformed
    manifests aborts the run rather than guessing that a version is independent.
    """
    seen, children = set(), set()
    pending = [v['name'] for v in listed]
    while pending:
        digest = pending.pop()
        if digest in seen:
            continue
        if not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
            raise ValueError('Unexpected package digest')
        seen.add(digest)
        manifest = json.loads(command(['skopeo', 'inspect', '--raw', 'docker://' + image + '@' + digest]))
        media = manifest.get('mediaType')
        if media in ('application/vnd.oci.image.index.v1+json', 'application/vnd.docker.distribution.manifest.list.v2+json'):
            for descriptor in manifest['manifests']:
                child = descriptor['digest']
                children.add(image + '@' + child)
                pending.append(child)
        elif media not in ('application/vnd.oci.image.manifest.v1+json', 'application/vnd.docker.distribution.manifest.v2+json'):
            raise ValueError('Unsupported manifest media type; refusing cleanup')
    return children


def eligible(version, image, protected, cutoff):
    digest = version['name']
    tags = version['metadata']['container']['tags']
    created = dt.datetime.fromisoformat(version['created_at'].replace('Z', '+00:00'))
    # Untagged manifests may be children of multi-platform images or attestations.
    if not tags or not all(re.fullmatch(r'sha-[0-9a-f]{40}', tag) for tag in tags):
        return False
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
        return False
    if created >= cutoff:
        return False
    return not any(ref in protected for ref in [image + '@' + digest, *[image + ':' + t for t in tags]])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--owner', required=True)
    p.add_argument('--owner-type', choices=['user', 'org'], required=True)
    p.add_argument('--package', action='append', required=True, help='Exact container package name; repeat as needed')
    p.add_argument('--context', required=True, help='Explicit Kubernetes context whose images must survive')
    p.add_argument('--days', type=int, default=30)
    p.add_argument('--keep', type=int, default=10)
    p.add_argument('--protect-image', action='append', default=[])
    p.add_argument('--apply', action='store_true', help='Delete candidates after fresh checks')
    args = p.parse_args()
    if args.days < 1 or args.keep < 1 or not re.fullmatch(r'[A-Za-z0-9-]+', args.owner):
        p.error('Require a valid owner, days >= 1 and keep >= 1')
    if any(not re.fullmatch(r'[a-z0-9][a-z0-9._/-]*', n) for n in args.package):
        p.error('Invalid package name')
    def live_refs():
        resources = 'pods,deployments,statefulsets,daemonsets,replicasets,jobs,cronjobs'
        raw = command(['kubectl', '--context', args.context, 'get', resources, '--all-namespaces', '-o', 'json'])
        return references(json.loads(raw)) | set(args.protect_image)
    protected = live_refs()  # Fail closed on missing cluster access, even in preview.
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)
    owner_path = 'users' if args.owner_type == 'user' else 'orgs'
    candidates = []
    for package in sorted(set(args.package)):
        endpoint = f'{owner_path}/{quote(args.owner, safe="")}/packages/container/{quote(package, safe="")}/versions'
        image = f'ghcr.io/{args.owner.lower()}/{package}'
        current = sorted(versions(endpoint), key=lambda v: v['created_at'], reverse=True)
        protected.update(manifest_dependencies(image, current))
        for version in current[args.keep:]:
            if eligible(version, image, protected, cutoff):
                candidates.append((endpoint, image, version))
    print(json.dumps({'mode': 'apply' if args.apply else 'preview', 'candidates': [
        {'image': image, 'id': v['id'], 'digest': v['name'], 'tags': v['metadata']['container']['tags']}
        for _, image, v in candidates]}, indent=2))
    if args.apply:
        for endpoint, image, old in candidates:
            # Re-fetch retention order and image metadata immediately before each deletion.
            current = sorted(versions(endpoint), key=lambda v: v['created_at'], reverse=True)
            fresh = next((v for v in current[args.keep:] if v['id'] == old['id']), None)
            fresh_protected = live_refs() | manifest_dependencies(image, current)
            if fresh == old and eligible(fresh, image, fresh_protected, cutoff):
                api(endpoint + '/' + str(old['id']), 'DELETE')
                print(f'Deleted {image}@{old["name"]}', flush=True)
            else:
                print(f'Skipped changed/protected version {old["id"]}', file=sys.stderr)


if __name__ == '__main__':
    main()
