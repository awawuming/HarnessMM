"""New release commitments must reject tampering; historical manifests stay exact."""
import hashlib
from scripts.verify_release import verify_current


def test_current_release_rejects_changed_source_and_history(tmp_path):
    legacy = tmp_path / 'SOURCE_MANIFEST.json'
    legacy.write_bytes(b'{"historical":true}\n')
    source = tmp_path / 'source.py'
    source.write_bytes(b'value = 1\n')
    manifest = {'schema': 'harnessmm-current-release/v1',
                'historical_manifest_sha256': hashlib.sha256(legacy.read_bytes()).hexdigest(),
                'files': [{'path': 'source.py', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}]}
    assert verify_current(tmp_path, manifest) == []
    source.write_bytes(b'value = 2\n')
    assert verify_current(tmp_path, manifest) == ['Changed: source.py']
    legacy.write_bytes(b'{}')
    assert 'Historical SOURCE_MANIFEST.json changed' in verify_current(tmp_path, manifest)


def test_current_release_rejects_empty_duplicate_and_escaping_paths(tmp_path):
    legacy = tmp_path / 'SOURCE_MANIFEST.json'
    legacy.write_bytes(b'{}')
    manifest = {'schema': 'harnessmm-current-release/v1',
                'historical_manifest_sha256': hashlib.sha256(legacy.read_bytes()).hexdigest(), 'files': []}
    assert verify_current(tmp_path, manifest) == ['Empty current release manifest']
    item = {'path': 'SOURCE_MANIFEST.json', 'sha256': manifest['historical_manifest_sha256']}
    manifest['files'] = [item, item, {'path': '../escape.py', 'sha256': '0' * 64}]
    assert len(verify_current(tmp_path, manifest)) == 2
