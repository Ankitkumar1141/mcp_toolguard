# SPDX-License-Identifier: MIT
"""Run the local simulation and save a checked report and trace export."""

import asyncio
import json
from datetime import datetime
from pathlib import Path

from mcp_orchestrator.cli import run_simulation_async


async def main() -> None:
    output = Path(__file__).resolve().parent / "reports" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    output.mkdir(parents=True)
    traces = output / "traces.json"
    report = await run_simulation_async(turns=50, seed=42, otlp_out=traces)
    data = report.to_dict()
    (output / "report.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Saved report.json and traces.json in {output}")
    for key in ("turns", "total_tool_dispatches", "unhandled_failures", "jsonrpc_checks_passed"):
        print(f"{key}: {data[key]}")
    if report.turns != 50 or report.unhandled_failures or report.jsonrpc_checks_passed != 3:
        raise SystemExit("Simulation checks failed. Inspect report.json.")
    trace_data = json.loads(traces.read_text(encoding="utf-8"))
    span_count = sum(
        len(scope.get("spans", []))
        for resource in trace_data.get("resourceSpans", [])
        for scope in resource.get("scopeSpans", [])
    )
    if not span_count or span_count != report.otlp_span_count:
        raise SystemExit("Trace count does not match the report. Inspect traces.json.")
    print(f"Verified {span_count} exported spans.")


if __name__ == "__main__":
    asyncio.run(main())
