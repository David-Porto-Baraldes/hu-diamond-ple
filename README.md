# `hu-diamond-pareto` (v2) — Multimodal Pareto-Optimal Physical-Engineering Agent Harness

Open-source (`Apache-2.0`) agent harness engineered for **Physical-Engineering's Last Exam (`PLE-Bench`)** targeting both axes of the **Performance–Cost Pareto Frontier** on `google-cloud/gemini-4-neon`.

## Architecture Overview

1. **Phase 0 — Zero-Footprint Reconnaissance & Native Multimodal Sheet Vision ([`engineering_inspector.py`](engineering_inspector.py)):**
   - Captures initial workspace directory layout (deduplicating bind mounts), free disk space, and pre-installed scientific/CAD/BIM/Office Python packages (`scipy`, `numpy`, `sympy`, `openpyxl`, `ifcopenshell`, `ezdxf`, `shapely`, `pymupdf`, `pypdf`, `docx`) in `< 1.5 s` via an in-memory `python3 -c` probe creating **zero files** on disk.
   - **Pure-Stdlib Multimodal Drawing Tool (`view_image`):** Inspects `.png`/`.jpg`/`.webp` drawing sheets and renders `.pdf` sheets in memory (`pymupdf`), supporting lossless `struct`+`zlib` sub-region `crop_box` magnification without requiring `PIL`/`Pillow` or `tesseract`. Ages out historical base64 payloads after `IMAGE_RETENTION_ROUNDS = 6` turns to preserve prefix caching and keep USD cost low.
2. **Dynamic High-Capacity MCP Router ([`mcp_router.py`](mcp_router.py)):**
   - Connects concurrently to task Streamable HTTP `mcp_servers`.
   - Exposes compact tool sets (`<= 36` tools) directly as native functions, and switches automatically to a grouped category catalog + IDF-weighted lexical schema search (`mcp_find`), flexible name resolution (`mcp_call`), and bounded concurrent batch execution (`mcp_batch`, up to 6 calls/turn) for large enterprise MCP suites (`> 500 KB` schemas).
3. **Phase 1 & 2 — Principal Engineer, Plan-Keeper & Mathematical Optimizer ([`serve.py`](serve.py)):**
   - Drives `google-cloud/gemini-4-neon` over streaming Chat Completions while preserving `extra_content` (`thought_signature`) across tool-call deltas, stepping down reasoning effort on `64K` thinking-length stalls, pinning target deliverables and `G = 1` rules across context compactions (*Plan-Keeper*), and enforcing active mathematical optimization ($O' \to 1$).
   - **Adaptive Reasoning Effort (`ADAPTIVE_EFFORT=1`):** Uses `reasoning_effort="low"` on micro-tasks, context compaction checkpoints, and wrap-up summaries while reserving `reasoning_effort="high"` (`"max"` on open-weight/Claude families) for physical derivations, numerical optimization, and peer-review verification.
4. **Phase 3 & 4 — Deterministic 3D BIM/CAD Telemetry + Fresh-Context Verifier (`G = 1` Gate):**
   - Runs an in-memory container inspector (`inspect_deliverables`) checking file existence, symlink absence, `.zip` CRC & inner files, `.csv`/`.xlsx` `NaN`/`Inf`/Excel error cells, atomic `constraint_register` hygiene (`<= 1` active doc, `<= 3` clauses, `<= 8` numbers, zero superseded citations), `.dxf` entity/layer counts, and headless `IFC4` `express_rules=True` schema + 3D world AABB clash detection (`> 2 mm`).
   - Spawns an independent fresh-context Verifier with read-only container, multimodal `view_image`, and MCP inspection tools to recompute governing equations and catch constraint gaps over up to `MAX_FIX_ROUNDS = 2` targeted repair loops.

## Local Verification & Dev-Set Evaluation

```bash
# 1. Validate submission.yaml and file rules
uv run --directory ../ple python -m kit validate .

# 2. Run local unit & WebSocket protocol test suite
pytest -q

# 3. Full Docker + Vertex AI Model Proxy check (with cancellation test)
uv run --directory ../ple python -m kit check . --cancel-test
```

## License

Licensed under the **Apache License, Version 2.0** ([`LICENSE`](LICENSE)).
