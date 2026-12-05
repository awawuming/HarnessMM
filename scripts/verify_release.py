"""Verify the published bytes of extracted source files without importing them."""
from pathlib import Path
import json
import sys
import hashlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from harnessmm.release_integrity import published_sha256, sha256_bytes


def main():
    root = ROOT
    manifest = json.loads((root / 'RELEASE_MANIFEST.json').read_text())
    failures = verify_current(root, manifest)
    reference = root / 'reproduction' / 'humaneval_v23'
    reference_manifest = json.loads((reference / 'SOURCE_MANIFEST.json').read_text())
    for item in reference_manifest['files']:
        path = reference / item['path']
        if not path.is_file() or published_sha256(path) != item['sha256']:
            failures.append(f"Changed archived reference: {item['path']}")
    if failures:
        raise SystemExit('\n'.join(failures))
    print(f"Verified {len(manifest['files'])} current release files; historical source manifest preserved.")
    print(f"Verified {len(reference_manifest['files'])} archived HumanEval modules.")


def verify_current(root, manifest):
    """Check an explicit new release commitment without rewriting historical evidence."""
    failures = []
    if manifest.get('schema') != 'harnessmm-current-release/v1':
        return ['Unsupported current release manifest']
    legacy = root / 'SOURCE_MANIFEST.json'
    if hashlib.sha256(legacy.read_bytes()).hexdigest() != manifest.get('historical_manifest_sha256'):
        failures.append('Historical SOURCE_MANIFEST.json changed')
    seen = set()
    for item in manifest['files']:
        name = item['path']
        path = root / name
        if name in seen or not path.resolve().is_relative_to(root.resolve()):
            failures.append(f'Invalid or duplicate release path: {name}')
            continue
        seen.add(name)
        if not path.is_file():
            failures.append(f'Missing: {name}')
        elif hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            failures.append(f'Changed: {name}')
    if not seen:
        failures.append('Empty current release manifest')
    return failures


if __name__ == '__main__':
    main()
