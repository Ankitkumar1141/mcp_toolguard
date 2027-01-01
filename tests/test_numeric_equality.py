from mcp_orchestrator.schema import collect_validation_errors as errors


def test_large_integer_identity():
    n = 2**53
    assert errors(n + 1, {"enum": [n]})
    assert not errors([n, n + 1], {"uniqueItems": True})
    assert not errors(10**400, {"const": 10**400})
    assert not errors(1, {"const": 1.0})
