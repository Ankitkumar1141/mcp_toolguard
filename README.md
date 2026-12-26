# mcp_toolguard

Route Model Context Protocol (MCP) tool calls to Python functions in your application.
The router checks arguments, applies call limits, and records traces. Use qualified
names such as `docs.search` and `web.search` to distinguish tools with the same name.

## Try the simulation

With Python 3.10 or newer, run this from the directory containing `pyproject.toml`.

```sh
python -m mcp_orchestrator.cli --turns 50
```

The simulation uses local tools and needs no API keys, environment variables, or
third-party packages. It deliberately triggers invalid calls and tool failures.
The Markdown report shows which calls succeeded, retried, used a fallback, or
were blocked.

For a JSON report on standard output and a separate OTLP/JSON trace file, run
the following command. The default seed is 42.

```sh
python -m mcp_orchestrator.cli --turns 50 --seed 42 --json --otlp-out traces.json
```

## Install the SDK

From a fresh checkout of [mcp_toolguard](https://github.com/Ankitkumar1141/mcp_toolguard),
create a virtual environment.

```sh
git clone https://github.com/Ankitkumar1141/mcp_toolguard.git
cd mcp_toolguard
python -m venv .venv
```

Activate it with `.\.venv\Scripts\Activate.ps1` in PowerShell or
`source .venv/bin/activate` in Bash. Then install the package in editable mode.

```sh
python -m pip install -e .
mcp-orchestrator --help
```

The distribution name is `mcp-agent-orchestrator-sdk`. Import it as
`mcp_orchestrator`. For optional Pydantic v2 support, install with
`python -m pip install -e ".[pydantic]"`.

## Register and call a tool

This tool accepts a positive integer. The router checks the input schema
before calling the function.

```python
from mcp_orchestrator import MCPAgentRouter

router = MCPAgentRouter()


@router.tool(
    server="math",
    name="double",
    description="Double a positive integer",
    input_schema={
        "type": "object",
        "properties": {"value": {"type": "integer", "minimum": 1}},
        "required": ["value"],
        "additionalProperties": False,
    },
)
def double(value: int) -> str:
    return str(value * 2)


result = router.call_tool("math.double", {"value": 7})
print(result.content[0]["text"])  # 14
```

In an async application, use `await router.call_tool_async("math.double", {"value": 7})`.

## How calls are handled

The router resolves a registered tool, checks the request, then invokes the
handler. You can configure timeouts, retries, circuit breakers, and a fallback
tool. To share a budget across calls in one turn, pass the same
`TurnBudgetTracker` as `budget` to each call.

| File or directory | Role |
| --- | --- |
| [protocol.py](mcp_orchestrator/protocol.py) | Handles JSON-RPC requests for initialization, ping, tool listing and calls, and resource listing and reads. |
| [router.py](mcp_orchestrator/router.py) | Registers tools and resources, ranks tools with BM25, and dispatches sync and async calls. |
| [schema.py](mcp_orchestrator/schema.py) | Checks arguments against supported JSON Schema keywords and reports error locations. |
| [resilience.py](mcp_orchestrator/resilience.py) | Filters arguments and enforces rate limits, circuit breakers, and per-turn budgets. |
| [tracing.py](mcp_orchestrator/tracing.py) | Records spans, summarizes latency and errors, and exports OTLP/JSON. |
| [cli.py](mcp_orchestrator/cli.py) | Runs the local simulation and generates reports. |
| [tests/](tests/) | Exercises the SDK and CLI. |

## Development

```sh
python -m pip install -e ".[dev]"
python -m pytest
ruff check .
ruff format --check .
```

## Status and limits

- Version 0.1.0 is marked beta in [pyproject.toml](pyproject.toml).
- The JSON-RPC handler runs in process. Applications supply their own transport.
- Simulation results describe local sample tools. Measure your own handlers to
  estimate real latency and reliability.

## License and maintenance

The project declares the MIT License. The referenced `LICENSE` file is missing
from this checkout.

Maintained by [Ankit kumar](https://github.com/Ankitkumar1141).
