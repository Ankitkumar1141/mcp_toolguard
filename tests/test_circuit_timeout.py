import pytest

from mcp_orchestrator.resilience import CircuitBreakerConfig


@pytest.mark.parametrize("delay", [float("nan"), float("inf"), 0, -1])
def test_invalid_recovery_delay(delay):
    with pytest.raises(ValueError, match="recovery_timeout_seconds"):
        CircuitBreakerConfig(recovery_timeout_seconds=delay)
