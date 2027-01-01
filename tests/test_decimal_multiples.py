from mcp_orchestrator.schema import collect_validation_errors as errors


def test_multiple_boundaries():
    assert errors(2_000_000_001, {"multipleOf": 2})
    assert errors(1e-12, {"multipleOf": 1})
    assert not errors(0.3, {"multipleOf": 0.1})
    assert not errors(10**400, {"multipleOf": 2})
