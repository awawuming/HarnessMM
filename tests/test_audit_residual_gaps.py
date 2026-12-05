"""Residual error-contract regressions, using synthetic inputs only."""
from pathlib import Path
import pytest
from harnessmm.evaluation.deployment_token_accounting import usage_fields
from scripts import run_searchqa_residual_meta_campaign as searchqa


def test_usage_fields_keeps_runtime_error_for_inconsistent_totals():
    assert usage_fields({'usage': {'prompt_tokens': 10, 'completion_tokens': 7, 'total_tokens': 17}}) == (10, 7, 17)
    with pytest.raises(RuntimeError):
        usage_fields({'usage': {'prompt_tokens': 10, 'completion_tokens': 7, 'total_tokens': 18}})


@pytest.mark.parametrize('execution, message', [
    (None, 'execution'),
    ({'runner_sha256': searchqa.file_sha256(Path(searchqa.__file__))}, 'provenance'),
])
def test_protocol_rejects_missing_source_contract(tmp_path, execution, message):
    protocol = {'schema_version': searchqa.PROTOCOL_SCHEMA, 'execution': execution,
                'response_matrix': {'prompts': {}}, 'partition': {'splits': {}}}
    protocol['canonical_sha256'] = searchqa.canonical_hash(protocol)
    searchqa.write_json(tmp_path / 'protocol.json', protocol)
    with pytest.raises(RuntimeError, match=message):
        searchqa.load_protocol(tmp_path)
