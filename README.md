# `hu-diamond-pareto` — Physical-Engineering Multi-Phase Harness for PLE-Bench

Open-source (`Apache-2.0`) agent harness engineered for **Physical-Engineering's Last Exam (`PLE-Bench`)** targeting both axes of the **Performance–Cost Pareto Frontier** on `google-cloud/gemini-4-neon`.

## Architecture Overview

1. **Phase 0 — Zero-Token Container & Stack Reconnaissance ([`engineering_inspector.py`](engineering_inspector.py)):**
   - Captures initial workspace directory layout, free disk space, and available scientific/CAD/Office Python packages (`scipy`, `numpy`, `sympy`, `openpyxl`, `ifcopenshell`, `ezdxf`, `shapely`, `pypdf`, `docx`) in `< 1.5 s` via an in-memory `python3 -c` probe creating **zero files** on disk.
2. **Dynamic High-Capacity MCP Router ([`mcp_router.py`](mcp_router.py)):**
   - Connects concurrently to task Streamable HTTP `mcp_servers`.
   - Exposes compact tool sets (`<= 36` tools) directly as native functions, and switches automatically to a grouped category catalog + IDF-weighted lexical schema search (`mcp_find`), flexible name resolution (`mcp_call`), and bounded concurrent batch execution (`mcp_batch`, up to 6 calls/turn) for large enterprise MCP suites (`> 500 KB` schemas).
3. **Phase 1 & 2 — Principal Engineer & Mathematical Optimizer ([`serve.py`](serve.py)):**
   - Drives `google-cloud/gemini-4-neon` over streaming Chat Completions while preserving `extra_content` (`thought_signature`) across tool-call deltas, handling context compaction, and enforcing active mathematical optimization ($O' \to 1$) alongside strict safety/feasibility margins ($G = 1$).
   - **Adaptive Reasoning Effort (`ADAPTIVE_EFFORT=1`):** Uses `reasoning_effort="low"` on micro-tasks, context compaction checkpoints, and wrap-up summaries while reserving `reasoning_effort="high"` for physical derivations, numerical optimization, and peer-review verification.
4. **Phase 3 & 4 — Deterministic Deliverable Telemetry + Fresh-Context Verifier (`G = 1` Gate):**
   - Runs an in-memory container inspector (`inspect_deliverables`) checking file existence, symlink absence, `.zip` CRC & member sizes, `.csv`/`.xlsx` `NaN`/`Inf`/Excel error cells (`#REF!`, `#DIV/0!`, `#VALUE!`), `.json`/`.py` syntax, and `.pdf`/`.docx`/`.ifc` binary headers.
   - Spawns an independent fresh-context Verifier with read-only container & MCP inspection tools to recompute governing equations and catch constraint gaps over up to `MAX_FIX_ROUNDS = 2` targeted repair loops.

## Local Verification & Dev-Set Evaluation

```bash
# 1. Validate submission.yaml and file rules (no Docker needed)
uv run --directory ../ple-workspace/ple python -m kit validate /Users/davidportobaraldes/hu-diamond-ple

# 2. Run local unit & WebSocket protocol test suite
pytest -q

# 3. Full Docker + Vertex AI Model Proxy check (with cancellation test)
uv run --directory ../ple-workspace/ple python -m kit check /Users/davidportobaraldes/hu-diamond-ple --cancel-test
```

## License

Licensed under the **Apache License, Version 2.0** ([`LICENSE`](LICENSE)).
