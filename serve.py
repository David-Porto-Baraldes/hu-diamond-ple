# Copyright 2026 David Porto Baraldes (Homo Universalis)
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""HU-Diamond-Pareto v2: Multimodal Physical-Engineering Harness for PLE-Bench.

Combines:
1. Zero-token container & library reconnaissance + pure-stdlib multimodal PNG
   vision (`view_image` with lossless pixel/normalized crop, zoom, and in-memory
   `pymupdf` PDF sheet rendering) + automatic image aging hygiene (`<= 6` turns)
   to preserve prefix caching and keep per-task USD cost on the Pareto frontier.
2. Dynamic high-capacity MCP router (`mcp_router.py`) supporting >500 KB tool
   catalogs via IDF search + concurrent batch calls (`mcp_batch`).
3. Chief Engineer + Mathematical Optimizer (`O' -> 1`) preserving Gemini 4
   `extra_content` (`thought_signature`), Claude prompt-cache markers,
   Plan-Keeper post-compaction deliverable & clause pinning, and adaptive
   reasoning effort (`low` on micro-tasks/compaction/wrap-ups, `high`/`max` on
   physical derivation, optimization, and adversarial verification).
4. Deterministic 3D BIM/CAD deliverable telemetry (`inspect_deliverables`:
   `IFC4` EXPRESS schema + 3D AABB clash gate, `DXF` entity/layer check,
   `constraint_register` `G = 1` row hygiene) + Fresh-Context Independent
   Verifier with targeted fix loops.
"""

from __future__ import annotations

import asyncio
import json
import os
import posixpath
import re
import sys
import time
import types
from typing import Any

import engineering_inspector
import mcp_router
import openai
import taskbridge

MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
RESPONSES_MODELS = ("gpt-6",)
RESPONSES_ONLY = re.compile(
    r"/v1/responses|not supported.{0,80} in /v1/chat/completions"
)
CONTEXT_FULL = re.compile(
    r"context.?(length|window|size|limit)|maximum context|too many"
    r" tokens|prompt is too long|maximum prompt length"
    r"|(input|prompt|request|messages?)\b[^.]{0,40}(too long|exceed)"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
WINDOW_RE = re.compile(
    r"maximum context length (?:is |of )?(\d+)"
    r"|context (?:window|length|size)(?: limit)?(?: is| of)? (\d+)"
    r"|tokens? > (\d+) maximum|maximum number of tokens allowed \((\d+)\)"
    r"|maximum prompt length is (\d+)",
    re.I,
)
PROMPT_RE = re.compile(
    r"(\d+) input tokens|(\d+) in the messages|prompt is too long: (\d+)"
    r"|input token count \((\d+)\)|request contains (\d+) tokens",
    re.I,
)
UNSUPPORTED = re.compile(
    r"unsupported|unrecogni[sz]ed|unknown|not supported|does not support|not"
    r" (allowed|permitted)|extra (inputs|fields)|unexpected",
    re.I,
)
VISION_UNSUPPORTED_RE = re.compile(
    r"image_url|input_image|vision|multimodal|image.{0,40}not"
    r" (supported|allowed)|does not support.{0,40}image",
    re.I,
)
DELIVERABLE_PATH_RE = re.compile(
    r"(?:`|\b)((?:/app|/filesystem|output|submission)[^\s`\"',;<>()]*?"
    r"\.(?:zip|ifc|xlsx|csv|docx|pdf|dxf|py|md|json))(?:`|\b)",
    re.I,
)

CALL_FIELDS = {"index", "id", "type", "function"}
FUNCTION_FIELDS = {"name", "arguments"}
DELTA_FIELDS = {
    "role",
    "content",
    "tool_calls",
    "function_call",
    "refusal",
    "audio",
    "annotations",
    "reasoning_content",
    "reasoning",
}
BAD_REQUEST_CODES = frozenset({
    "invalid_request_error",
    "context_length_exceeded",
    "invalid_value",
    "invalid_prompt",
})

TOOL_RESULT_CHARS = 30_000
KEEP_RECENT_RESULTS = 12
IMAGE_RETENTION_ROUNDS = 6
FINISH_MARGIN_SEC = 180
VERIFY_RESERVE_SHARE = 0.22
MIN_VERIFY_SEC = 210
RETRY_WAITS = (4, 12, 28, 60, 120)
MIN_OUTPUT = 1024
UNREAD_KEEP = 600
CONTEXT_MARGIN = 1024

ENGINEER_SYSTEM = """You are a Principal Physical, Structural, Mechanical, Civil, and Electrical Engineer working inside an isolated Linux container (no internet access). `bash` starts in `{workdir}`.{mcp_section}{recon_section}

## Engineering Execution & Optimization Protocol
1. **Complete Discovery, Multimodal Sheet Inspection & Cross-Document Audit First**:
   - Inspect all relevant input files (drawings, PDFs, spreadsheets, CAD/IFC/DXF, JSON/YAML specs, lab test reports, monitoring logs, RFIs, submittal/verification registers) and ALL task MCP application channels (`emails` across ALL folders including Sent/Archive/Drafts, `wiki` pages, `nextcloud`/files, `openproject` work packages & comments, `calendar`, `sql` tables—always inspect table schemas before querying) before locking your design.
   - **Multimodal Drawing Inspection (`view_image`)**: Whenever the workspace contains `.png`/`.jpg` drawing sheets, figures, or graphical/scanned `.pdf` sheets (plan views, building sections, schedules, one-line diagrams, redline markups, title/revision blocks), ALWAYS call `view_image` directly to inspect them visually! First view the full sheet, then call `view_image` with `crop_box=[x1, y1, x2, y2]` to zoom into schedules, notes, callouts, revision blocks, and grid dimensions so every number, elevation, tag, and Pset name is read verbatim—never approximate text with ASCII/pixel heuristics.
   - Explicitly check for and document inter-document & physical discrepancies: drawing revision-block dates vs. cited dates, title-block checker/designer/seal mismatches, superseded/withdrawn/cancelled specs or transmittals, laboratory index values vs. summary ranges, equipment/schedule defects (undersized raceways, wrong luminaire counts, expired certifications, unapproved communications transports, missing permits/inspections, or station-service/protection topology conflicts), and upstream schedule hold-points.
2. **Exact Units & Numerical Precision**: Never compute by hand. Write modular Python scripts under `/tmp/hu_work` for all physics, code equations (ASCE/IBC/ACI/AISC/NEC/NFPA/ASHRAE/UFC/UFGS), life-cycle cost, hydraulics, heat transfer, structural loads, and 3D geometry. Track SI vs US Customary units explicitly (`kip`, `psf`, `ksi`, `ft`, `in`, `AWG`/`kcmil`, `kVA`, `gpm`, `Pa`, `kN`, `MPa`, `mm`, `m`).
3. **100% Hard-Constraint Feasibility (`G = 1`), 3D Clash-Free BIM & Atomic Clause Registers**:
   - Every hard safety, code, 3D clearance/clash, connectivity, schema, and deliverable-path constraint must hold simultaneously (`>= 1e-5` relative safety margin on continuous inequalities).
   - For 3D BIM/IFC tasks (`ifcopenshell`): read every note, table, elevation, and required `Ifc*` class / `PredefinedType` / `ObjectType` / `Pset_*` name from the drawings with `view_image`; follow the drawing's exact IFC class mapping and spatial containment (`IfcSpace` with `PredefinedType="INTERNAL"` vs `IfcBuildingStorey`, `IfcCovering(PredefinedType="FLOORING")` vs `IfcSlab`, and `PredefinedType="USERDEFINED"` whenever `ObjectType` is set on custom proxies) without inventing unrequested perimeter shell walls/slabs or extra proxy boxes that overlap equipment; originate every routed service network directly at its marked service-entry coordinates (`0 mm` plan offset at the entry point, using vertical Z-tier separation or an immediate post-entry jog to maintain inter-service clearance); enforce millimetre vs. metre placement conventions and 2D profile coordinates; verify `ifcopenshell.validate.validate(..., express_rules=True)` with `0` issues; and run an explicit all-pairs 3D bounding-box/mesh clash & connectivity solver so zero solids overlap (`<= 0 mm` clash), every row/unit is served within tolerance, and headroom/sprinkler/PDU clearances hold everywhere.
   - Whenever a task asks for a `constraint_register` or `Register` sheet (CSV or XLSX), exhaustively register EVERY governing requirement family (missing a governing hard family zeroes objective credit `G = 0`!), while obeying strict row hygiene: cite ONLY active/governing documents (NEVER superseded/withdrawn/cancelled or out-of-scope agency docs), keep **1 atomic requirement per row** (`<= 1` document, `<= 2` clauses, and `<= 6` numbers per row—split multi-gage or multi-parameter tables into separate rows!), and ensure every number in a row appears verbatim in the cited clause.
   - For specification editing tasks (e.g., UFGS `.docx`), ALWAYS start from and preserve the furnished guide specification paragraphs/structure, editing choices/brackets/tables cleanly without over-specifying beyond FAR/criteria minimums, and log every furnished-design defect and fix on `Findings`.
   - Re-derive `governing_scenario` IDs (`S01`..`S10`, etc.) and demand/capacity ratios directly from your final solver output so summary tables never drift from your final design.
4. **Mathematical Optimization of Design Objectives (`O' -> 1`)**: When multiple valid designs exist and an objective is evaluated (minimum cost, NPV/LCC, steel/deck weight, cable/conduit size, pier/footing volume, 3D route length, amendment/bundle/delay cost, flush duration/water), DO NOT stop at a naive feasible design. Use `scipy.optimize` (`milp`, `linprog`, `minimize`), discrete catalog search, or shortest-path/Steiner routing in Python to find the certified optimal feasible solution.
5. **Early Complete Deliverable & Modular Script Discipline (CRITICAL)**:
   - **Early Complete Deliverable**: As soon as your core calculations/optimization converge (always within your first ~25 tool calls), write a FIRST COMPLETE, valid version of every requested deliverable (`output/submission.zip`, `.docx`, `.ifc`, `.xlsx`, `.py`) to its exact target path on disk, then refine and overwrite it in place! Never leave `output/` empty.
   - **Modular Packaging Scripts**: Keep each Python generator script focused and modular (`< 300` lines per file) so you never exhaust your single-turn output token budget before emitting a tool call.
   - Write deliverables ONLY to the exact paths, filenames, and formats requested (watch `{workdir}` so relative paths never duplicate prefixes like `/filesystem/filesystem/...`), keep scratch files strictly in `/tmp/hu_work`, never use symlinks for deliverables, and call `inspect_deliverables` before finishing to verify zero `NaN`/`Inf`/`#REF!` errors, valid `IFC4`/`DXF`/`OOXML` telemetry, zero 3D clashes, and clean register hygiene.
6. **Executive Final Answer**: You have roughly {minutes} minutes total. When finished, reply WITHOUT calling any tool: provide a clear, structured summary listing every deliverable path, MCP actions taken, governing engineering calculations with units, cross-document discrepancies/hold-points found, constraint margins, and optimized objective values (graders evaluate your final message alongside your files)."""

VERIFIER_SYSTEM = """You are an Independent Peer-Review Engineer auditing deliverables in a Linux container (`bash` starts in `{workdir}`).
You have read-only inspection tools (`bash`, `read_file`, `view_image`, `inspect_deliverables`{mcp_note}). DO NOT create, modify, or delete any deliverable file, and DO NOT call mutating MCP tools (only read/list/get MCP tools if checking application state; use `/tmp/hu_verify` if you run Python verification scripts and touch nothing in deliverable paths).

Audit strictly against the original task instruction:
1. **Path, Format, 3D BIM & Schema Integrity**: Does every requested deliverable exist as a regular non-empty file at the exact required path (and inside `.zip` archives with the exact internal layout), free of `NaN`, `Inf`, `#REF!`, `#DIV/0!`, syntax errors, `IFC4` EXPRESS schema errors, 3D hard clashes (`> 2 mm` across all solids including any shell/support elements), `IfcSpace` spatial-containment omissions, service-entry origin offsets (`> 0 mm` from marked entry coordinates), or missing columns/sections/JSON blocks? If MCP updates/work-packages/replies were required, were they actually recorded in the MCP app with accurate content?
2. **Visual Sheet Reconciliation, Independent Physics & Cross-Document Audit**:
   - If the workspace has `.png`/`.jpg` drawings or graphical `.pdf` sheets, use `view_image` (with `crop_box` on schedules/notes/markups/title blocks) to verify that the engineer did not misread a dimension, elevation, equipment count, markup ID, title-block seal/initials defect, or Pset property!
   - Recompute key governing loads, safety factors, voltage drops, fault currents, luminaire photometrics/LPD, settlements, 3D clearances/connectivity, hydraulic/thermal balances, or financial/ledger totals in Python, and verify that reported `governing_scenario` IDs and demand values match the re-derived numbers.
   - For interconnection/PTO, submittal, or EOR review tasks, verify every subtle regulatory/standard trap (e.g., whether an equipment listing expired or lacks a required certification, whether communications transport/telemetry or witness-test conditions violate a clause of the governing standard or ISA, whether drawing markups are void/unauthorized, or whether adjacent hold-points block approval—never rubber-stamp "cleared" if a governing standard clause is violated, and never invent out-of-scope holds!).
   - If a `constraint_register` / `Register` is part of the deliverable, verify `G = 1` completeness and hygiene: ALL governing constraint families are registered, ZERO rows cite superseded/withdrawn/non-governing documents, each row cites `<= 1` document and `<= 3` clauses with `<= 8` numbers, and every number matches the cited clause verbatim.
3. **Optimality Check (`O'`)**: If the task scores an engineering objective (cost, weight, cable size, 3D routing length, LCC, over-specification penalty), check whether the solution genuinely optimized the objective without violating any hard constraint.

If everything is accurate, complete, feasible, and well-optimized, reply with the single word:
PASS

Otherwise, reply with a concise numbered list of concrete defects, exact file paths/cells/equations/clauses affected, and how to fix them."""

SUMMARY_PROMPT = """Context compaction checkpoint: summarize everything essential so work continues seamlessly without earlier turns:
1. Exact task requirements, deliverable paths/formats, and ALL hard constraints, register rules, and optimization objectives.
2. Exact dimensions, elevations, schedules, equipment tags, and notes extracted from visual drawings (`view_image`), PDFs, CAD/IFC models, and MCP apps.
3. Every file or MCP state created/modified so far (exact paths, zip members, and current verification status).
4. Verified governing numbers/decisions so far and exact remaining steps."""


def extract_deliverable_anchors(instruction: str) -> list[str]:
  """Extracts explicit deliverable paths mentioned in the task instruction."""
  seen: list[str] = []
  for match in DELIVERABLE_PATH_RE.finditer(instruction or ""):
    candidate = match.group(1).strip(".,:;)")
    if candidate and candidate not in seen:
      seen.append(candidate)
  return seen[:16]


def make_openai_client() -> openai.AsyncOpenAI:
  """Creates an AsyncOpenAI client bound to the active gateway environment."""
  base_url = os.environ.get("MODEL_BASE_URL") or os.environ.get("OPENAI_BASE_URL")
  api_key = (
      os.environ.get("MODEL_API_KEY")
      or os.environ.get("OPENAI_API_KEY")
      or "none"
  )
  return openai.AsyncOpenAI(
      base_url=base_url,
      api_key=api_key,
      max_retries=0,
      timeout=900,
  )


def peak_effort_for_model(model_name: str) -> str:
  """Returns the highest supported `reasoning_effort` for `model_name`."""
  forced = os.environ.get("REASONING_EFFORT")
  if forced:
    return forced
  low = model_name.lower()
  return "max" if any(m in low for m in MAX_EFFORT_MODELS) else "high"


def make_tool_spec(
    name: str, description: str, required: list[str], **properties: Any
) -> dict[str, Any]:
  """Builds an OpenAI function tool schema."""
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": properties,
              "required": required,
          },
      },
  }


VIEW_IMAGE_TOOL = make_tool_spec(
    "view_image",
    "Visually inspect up to 4 engineering drawing images (`.png`, `.jpg`, "
    "`.webp`) or rendered `.pdf` pages from the task container using native "
    "multimodal vision. Use `crop_box=[x1, y1, x2, y2]` (either pixel "
    "coordinates or normalized `0.0..1.0` fractions) to zoom into schedules, "
    "notes, callouts, title/revision blocks, or dense plan regions at sharp "
    "resolution without needing PIL or OCR.",
    ["paths"],
    paths={
        "type": "array",
        "items": {"type": "string"},
        "description": "Up to 4 container paths to `.png`/`.jpg`/`.webp`/`.pdf` files.",
    },
    crop_box={
        "type": "array",
        "items": {"type": "number"},
        "description": (
            "Optional `[x1, y1, x2, y2]` sub-region to crop and magnify "
            "(either pixel coords like `[150, 80, 950, 520]` or normalized "
            "`[0.0, 0.0, 0.5, 0.5]`)."
        ),
    },
    page={
        "type": "integer",
        "description": "1-based page number when viewing a `.pdf` file (default 1).",
    },
    dpi={
        "type": "integer",
        "description": "Render DPI for `.pdf` pages (default 160, max 300).",
    },
    zoom={
        "type": "integer",
        "description": "Optional integer pixel zoom `1..3` for small `.png` crops.",
    },
)

CORE_WRITE_TOOLS = [
    make_tool_spec(
        "bash",
        "Run a bash command in the task container (starts in workdir; only "
        "filesystem changes persist across calls).",
        ["command"],
        command={"type": "string"},
        timeout_sec={
            "type": "integer",
            "description": "Command timeout in seconds (default 120).",
        },
    ),
    make_tool_spec(
        "read_file",
        "Read a UTF-8 text file from the task container (for `.png`/`.jpg` or "
        "visual `.pdf` drawings, call `view_image` instead).",
        ["path"],
        path={"type": "string"},
    ),
    VIEW_IMAGE_TOOL,
    make_tool_spec(
        "write_file",
        "Create or overwrite a file in the task container (creates parent dirs).",
        ["path", "content"],
        path={"type": "string"},
        content={"type": "string"},
        append={"type": "boolean"},
    ),
    make_tool_spec(
        "edit_file",
        "Replace exact text in a file (`old_text` must appear once unless `replace_all` is true).",
        ["path", "old_text", "new_text"],
        path={"type": "string"},
        old_text={"type": "string"},
        new_text={"type": "string"},
        replace_all={"type": "boolean"},
    ),
    make_tool_spec(
        "inspect_deliverables",
        "Deterministically validate deliverable files/folders in memory (checks "
        "existence, symlinks, byte size, ZIP CRC & inner files, CSV/XLSX NaN or "
        "Excel errors, `constraint_register` hygiene, JSON/Python syntax, "
        "PDF/DOCX headers, DXF entities, and `IFC4` EXPRESS schema + 3D AABB "
        "clash telemetry) without leaving any temporary files.",
        ["paths"],
        paths={
            "type": "array",
            "items": {"type": "string"},
            "description": "Deliverable file or directory paths to validate.",
        },
    ),
]

CORE_READ_ONLY_TOOLS = [
    CORE_WRITE_TOOLS[0],  # bash
    CORE_WRITE_TOOLS[1],  # read_file
    VIEW_IMAGE_TOOL,      # view_image
    CORE_WRITE_TOOLS[5],  # inspect_deliverables
]


def visible_text(text: str) -> str:
  """Strips inline `<think>...</think>` blocks if emitted by open-weight models."""
  return re.sub(r"<think>.*?(</think>|$)", "", text or "", flags=re.S).strip()


def parse_tool_arguments(call: dict[str, Any]) -> dict[str, Any] | str:
  """Validates `call['arguments']` as strict JSON object and rewrites canonically."""

  def _reject_const(constant: str) -> Any:
    raise ValueError(f"{constant} is not valid JSON")

  try:
    args = json.loads(call["arguments"] or "{}", parse_constant=_reject_const)
    if not isinstance(args, dict):
      raise ValueError("tool arguments must be a JSON object")
    call["arguments"] = (
        json.dumps(args, ensure_ascii=False)
        .encode("utf-8", "replace")
        .decode("utf-8")
    )
    return args
  except ValueError as exc:
    call["arguments"] = "{}"
    return (
        f"error: tool arguments are not a valid JSON object ({exc}); "
        "please call the tool again with valid JSON"
    )


def extra_fields(part: Any, known: set[str]) -> dict[str, Any]:
  """Extracts provider-specific extra fields (such as Gemini `extra_content`)."""
  fields = getattr(part, "model_extra", None)
  if fields is None and isinstance(part, dict):
    fields = part
  if not isinstance(fields, dict):
    return {}
  return {k: v for k, v in fields.items() if k not in known and v is not None}


def merged_extra(old: Any, new: Any, key: str = "") -> Any:
  """Merges streamed delta extra fields while preserving signed thinking blocks."""
  if key == "thinking_blocks" and isinstance(new, list):
    return merge_thinking_blocks(old if isinstance(old, list) else [], new)
  if isinstance(old, dict) and isinstance(new, dict):
    return {**old, **{k: merged_extra(old.get(k), v, k) for k, v in new.items()}}
  if isinstance(old, list) and isinstance(new, list):
    return old + new
  return new


def merge_thinking_blocks(
    blocks: list[dict[str, Any]], incoming: list[Any]
) -> list[dict[str, Any]]:
  """Accumulates streamed Claude thinking block deltas."""
  out = [dict(b) for b in blocks]
  for item in incoming:
    if not isinstance(item, dict):
      continue
    last = out[-1] if out else None
    if (
        last is None
        or last.get("signature")
        or last.get("data")
        or item.get("data")
        or last.get("type") != item.get("type")
    ):
      out.append(dict(item))
      continue
    last["thinking"] = (last.get("thinking") or "") + (item.get("thinking") or "")
    if item.get("signature"):
      last["signature"] = item["signature"]
  return out


def is_signed_block(block: Any) -> bool:
  """Checks whether a Claude thinking block carries a valid signature or data."""
  return isinstance(block, dict) and bool(
      block.get("signature") or block.get("data")
  )


def filter_unsigned_thinking(message: dict[str, Any]) -> dict[str, Any]:
  """Removes unsigned partial Claude thinking blocks while keeping Gemini signatures."""
  if isinstance(message.get("thinking_blocks"), list):
    message["thinking_blocks"] = [
        b for b in message["thinking_blocks"] if is_signed_block(b)
    ]
  psf = message.get("provider_specific_fields")
  if isinstance(psf, dict) and isinstance(psf.get("thinking_blocks"), list):
    message["provider_specific_fields"] = {
        **psf,
        "thinking_blocks": [
            b for b in psf["thinking_blocks"] if is_signed_block(b)
        ],
    }
  return message


def clean_wire_messages(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  """Strips internal `_hu_*` bookkeeping keys before sending to OpenAI/LiteLLM."""
  return [
      {k: v for k, v in m.items() if not k.startswith("_hu_")}
      for m in messages
  ]


def mark_claude_cache(
    messages: list[dict[str, Any]], model_name: str
) -> list[dict[str, Any]]:
  """Adds ephemeral prompt-cache breakpoints on system & newest message for Claude."""
  wire = clean_wire_messages(messages)
  if "claude" not in model_name.lower() or not wire:
    return wire
  out = list(wire)
  for idx in {0, len(out) - 1}:
    msg = out[idx]
    content = msg.get("content")
    if isinstance(content, str) and content:
      out[idx] = {
          **msg,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    else:
      out[idx] = {**msg, "cache_control": {"type": "ephemeral"}}
  return out


def to_responses_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  """Converts Chat Completions history (including multimodal user views) to Responses API."""
  items: list[dict[str, Any]] = []
  for msg in clean_wire_messages(messages):
    if msg["role"] == "tool":
      items.append({
          "type": "function_call_output",
          "call_id": msg["tool_call_id"],
          "output": msg["content"],
      })
    elif msg["role"] != "assistant":
      content = msg.get("content")
      if isinstance(content, list):
        conv_parts: list[dict[str, Any]] = []
        for part in content:
          if not isinstance(part, dict):
            continue
          if part.get("type") == "text":
            conv_parts.append({"type": "input_text", "text": part.get("text", "")})
          elif part.get("type") == "image_url":
            url = (part.get("image_url") or {}).get("url", "")
            if url:
              conv_parts.append({"type": "input_image", "image_url": url})
        items.append({"role": msg["role"], "content": conv_parts})
      else:
        items.append({"role": msg["role"], "content": content})
    elif "output_items" in msg:
      calls = iter(msg.get("tool_calls") or [])
      for item in msg["output_items"]:
        call = next(calls, None) if item.get("type") == "function_call" else None
        if call:
          item = {
              **item,
              "call_id": call["id"],
              "name": call["function"]["name"],
              "arguments": call["function"]["arguments"],
          }
        items.append(item)
    else:
      if msg.get("content"):
        items.append({"role": "assistant", "content": msg["content"]})
      for call in msg.get("tool_calls") or []:
        items.append({
            "type": "function_call",
            "call_id": call["id"],
            "name": call["function"]["name"],
            "arguments": call["function"]["arguments"],
        })
  return items


def purge_visual_messages(
    messages: list[dict[str, Any]],
    current_round: int,
    max_age_rounds: int = IMAGE_RETENTION_ROUNDS,
    force_all: bool = False,
) -> int:
  """Replaces aged base64 `image_url` payloads with lightweight text placeholders.

  Preserves recent visual sheets (`<= max_age_rounds` old) so the model can finish
  transcribing coordinates, then converts older base64 payloads into compact text
  notes so long 150-turn runs don't re-bill megabytes of image tokens every turn.
  """
  purged = 0
  for msg in messages:
    content = msg.get("content")
    if not isinstance(content, list):
      continue
    has_img = any(
        isinstance(p, dict) and p.get("type") == "image_url" for p in content
    )
    if not has_img:
      continue
    born = int(msg.get("_hu_img_round", current_round))
    if not force_all and (current_round - born) <= max_age_rounds:
      continue
    labels = [
        str(p.get("text", "")).strip()
        for p in content
        if isinstance(p, dict) and p.get("type") == "text" and p.get("text")
    ]
    summary_line = "; ".join(labels) if labels else "drawing image(s)"
    msg["content"] = (
        f"[Visual sheet payload archived after {current_round - born} turns to "
        f"save context ({summary_line}); call `view_image` again if you need to "
        "re-inspect any region.]"
    )
    msg.pop("_hu_img_round", None)
    purged += 1
  return purged


class StreamedReply:
  """Accumulates streamed assistant text, reasoning, usage, and signed tool calls."""

  def __init__(self) -> None:
    self.text: str = ""
    self.reasoning: str = ""
    self.calls: dict[int, dict[str, Any]] = {}
    self.usage: Any = None
    self.finish: str | None = None
    self.extra: dict[str, Any] = {}
    self._by_index: dict[int, int] = {}
    self._by_id: dict[str, int] = {}
    self._last: int | None = None

  def add_call_delta(self, part: Any) -> None:
    """Accumulates one streamed tool-call delta while preserving `extra_content`."""
    index = getattr(part, "index", None)
    call_id = getattr(part, "id", None) or ""
    function = getattr(part, "function", None)
    name = (getattr(function, "name", None) or "") if function else ""

    key = self._by_index.get(index) if index is not None else None
    if key is not None and call_id and self.calls[key]["id"] not in ("", call_id):
      key = None
    if (
        key is not None
        and not call_id
        and name
        and self._starts_another_call(self.calls[key], name)
    ):
      key = None
    if key is None and call_id:
      key = self._by_id.get(call_id)
    if (
        key is None
        and index is None
        and not call_id
        and self._last is not None
        and not (name and self._starts_another_call(self.calls[self._last], name))
    ):
      key = self._last
    if key is None:
      key = len(self.calls)
      self.calls[key] = {
          "id": "",
          "name": "",
          "arguments": "",
          "extra": {},
          "function_extra": {},
      }
    if index is not None:
      self._by_index[index] = key
    if call_id:
      self._by_id[call_id] = key

    target = self.calls[key]
    target["id"] = target["id"] or call_id
    target["name"] = target["name"] or name
    target["arguments"] += (
        (getattr(function, "arguments", None) or "") if function else ""
    )
    target["extra"] = merged_extra(target["extra"], extra_fields(part, CALL_FIELDS))
    if function:
      target["function_extra"] = merged_extra(
          target["function_extra"], extra_fields(function, FUNCTION_FIELDS)
      )
    self._last = key

  @staticmethod
  def _starts_another_call(current: dict[str, Any], incoming_name: str) -> bool:
    if not current["name"]:
      return False
    if incoming_name != current["name"]:
      return True
    try:
      return isinstance(json.loads(current["arguments"]), dict)
    except ValueError:
      return False

  def to_message(self) -> dict[str, Any]:
    """Formats the accumulated assistant turn for Chat Completions history."""
    msg: dict[str, Any] = {
        **self.extra,
        "role": "assistant",
        "content": self.text or None,
    }
    if self.calls:
      msg["tool_calls"] = [
          {
              **c["extra"],
              "id": c["id"],
              "type": "function",
              "function": {
                  **c["function_extra"],
                  "name": c["name"],
                  "arguments": c["arguments"],
              },
          }
          for c in self.calls.values()
      ]
    if self.reasoning:
      msg["reasoning_content"] = self.reasoning
    return filter_unsigned_thinking(msg)


class OutOfTime(Exception):
  """Raised when remaining session time cannot accommodate another retry."""


class CutOff(asyncio.TimeoutError):
  """Raised when a model call reaches its step reserve deadline."""


class StreamBadRequest(openai.OpenAIError):
  """Raised when an SSE stream reports a bad-request / context-overflow error."""


class StreamCut(openai.OpenAIError):
  """Raised when an SSE stream terminates without a finish reason."""


def classify_stream_error(error: Any) -> openai.OpenAIError:
  """Classifies mid-stream SSE error events."""

  def _get(field: str) -> Any:
    return error.get(field) if isinstance(error, dict) else getattr(error, field, None)

  message = str(_get("message") or "")
  if ({_get("type"), _get("code")} & BAD_REQUEST_CODES) or CONTEXT_FULL.search(message):
    return StreamBadRequest(message)
  return StreamCut(f"stream interrupted: {message}")


def is_verifier_pass(verdict: str) -> bool:
  """Checks whether the verifier approved the deliverables with `PASS`."""
  cleaned = verdict.strip("*_`# \r\n\t.")
  if cleaned.upper() in ("", "PASS"):
    return True
  first_line = cleaned.splitlines()[0].strip("*_`# \r\n\t.").upper()
  return first_line == "PASS" and len(cleaned) <= 40


class DiamondHarness:
  """Coordinates Recon, Multimodal Engineering Optimization, Telemetry, and Verification."""

  def __init__(
      self,
      session: taskbridge.Session,
      client: openai.AsyncOpenAI | None = None,
  ) -> None:
    self.session = session
    self.model_name = os.environ.get("MODEL_NAME", "")
    self.client = client or make_openai_client()
    self.mcp_hub = mcp_router.MCPHub(session)
    self.peak_effort = peak_effort_for_model(self.model_name)
    self.adaptive_effort = (
        os.environ.get("ADAPTIVE_EFFORT", "1") == "1"
        and not os.environ.get("REASONING_EFFORT")
    )
    self.effort_enabled = True
    self.vision_supported = True
    self.output_ceiling = int(os.environ.get("MAX_OUTPUT_TOKENS", "65536"))
    self.compact_threshold = int(os.environ.get("COMPACT_AT_TOKENS", "220000"))
    self.max_fix_rounds = int(os.environ.get("MAX_FIX_ROUNDS", "2"))
    self.image_retention_rounds = int(
        os.environ.get("IMAGE_RETENTION_ROUNDS", str(IMAGE_RETENTION_ROUNDS))
    )
    self.context_window: int | None = None
    self.max_output = self.output_ceiling
    self.token_limit_param = "max_completion_tokens"
    self.use_responses_api = self.model_name.lower().startswith(RESPONSES_MODELS)
    self.finish_margin = FINISH_MARGIN_SEC
    self.tracked_paths: list[str] = []
    self.initial_files: set[str] = set()
    self.deliverable_anchors: list[str] = extract_deliverable_anchors(
        session.instruction
    )
    self.is_micro_task: bool = False
    self._force_effort: str | None = None
    self._pending_visual_blocks: list[dict[str, Any]] = []

  def resolve_path(self, path: str) -> str:
    """Resolves `path` against `session.workdir` and normalizes `..`/`.`."""
    raw = path.strip()
    if raw.startswith("/"):
      return posixpath.normpath(raw)
    return posixpath.normpath(posixpath.join(self.session.workdir, raw))

  def record_deliverable(self, path: str) -> None:
    """Tracks a created/edited file outside `/tmp` for automated verification."""
    norm = self.resolve_path(path)
    if norm.startswith("/tmp/") or norm == "/tmp":
      return
    if norm not in self.tracked_paths:
      self.tracked_paths.append(norm)

  def build_plan_keeper_pin(self) -> str:
    """Builds a deterministic Plan-Keeper reminder pinned across compactions."""
    lines = ["## Plan-Keeper Anchor (Pinned Deliverable & Gate Checklist)"]
    if self.deliverable_anchors:
      lines.append(
          "- Target deliverable paths from original instruction: "
          + ", ".join(f"`{p}`" for p in self.deliverable_anchors)
      )
    if self.tracked_paths:
      lines.append(
          "- Deliverables currently written on disk: "
          + ", ".join(f"`{p}`" for p in self.tracked_paths[:16])
      )
    lines.append(
        "- Mandatory `G = 1` & Quality Gates before finishing: (a) run "
        "`inspect_deliverables` on every target deliverable and confirm `0` "
        "warnings; (b) if a `constraint_register`/`Register` is required, verify "
        "every governing requirement family is registered with `<= 1` active "
        "document, `<= 2` clauses, and `<= 6` verbatim numbers per row (zero "
        "superseded docs); (c) verify summary/governing-scenario tables match "
        "final solver numbers."
    )
    return "\n".join(lines)

  def select_effort(self, phase: str, tool_choice: str) -> dict[str, str]:
    """Selects Pareto-optimal `reasoning_effort` for the current call."""
    if not self.effort_enabled or not self.peak_effort:
      return {}
    if self._force_effort:
      return {"reasoning_effort": self._force_effort}
    if not self.adaptive_effort:
      return {"reasoning_effort": self.peak_effort}
    if phase in ("compact", "wrap_up") or tool_choice == "none":
      return {"reasoning_effort": "low"}
    return {"reasoning_effort": self.peak_effort}

  async def run(self) -> str:
    """Executes the full 4-phase engineering workflow for `self.session`."""
    t_start = time.monotonic()
    total_budget = self.session.time_left()
    self.finish_margin = (
        FINISH_MARGIN_SEC
        if total_budget is None
        else min(FINISH_MARGIN_SEC, max(total_budget, 0.0) / 4.0)
    )

    mcp_prompt, recon = await asyncio.gather(
        self.mcp_hub.start(),
        engineering_inspector.run_workspace_recon(self.session),
    )
    recon_files = recon.get("files") if isinstance(recon.get("files"), list) else []
    self.initial_files = {
        str(f.get("path")) for f in recon_files if isinstance(f, dict) and f.get("path")
    }
    for anchor in self.deliverable_anchors:
      self.record_deliverable(anchor)

    self.is_micro_task = (
        len(self.session.instruction) < 600
        and len(self.initial_files) == 0
        and len(self.mcp_hub.entries) <= 2
    )

    worker_tools = CORE_WRITE_TOOLS + self.mcp_hub.openai_tools(read_only=False)
    recon_section = engineering_inspector.format_recon_for_prompt(recon)
    left_now = self.session.time_left()
    sys_prompt = ENGINEER_SYSTEM.format(
        workdir=self.session.workdir,
        mcp_section=mcp_prompt,
        recon_section=recon_section,
        minutes=int(left_now / 60) if left_now else "unlimited",
    )
    worker_messages: list[dict[str, Any]] = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": self.session.instruction},
    ]

    # Reserve time for verification on real engineering tasks.
    if self.is_micro_task:
      worker_reserve = self.finish_margin
    elif total_budget is not None:
      worker_reserve = max(
          self.finish_margin,
          min(total_budget * VERIFY_RESERVE_SHARE, 1800.0),
      )
    else:
      worker_reserve = self.finish_margin

    summary, tool_rounds = await self.agent_loop(
        messages=worker_messages,
        tools=worker_tools,
        reserve_sec=worker_reserve,
        phase="solve",
        record_final=True,
    )

    # Fast-exit gate for tiny (<256-byte) single-file sanity outputs with 0 warnings.
    elapsed = time.monotonic() - t_start
    if (
        self.is_micro_task
        and tool_rounds <= 2
        and elapsed < 90
        and len(self.tracked_paths) == 1
    ):
      quick_check = await engineering_inspector.inspect_deliverable_paths(
          self.session, self.tracked_paths
      )
      results = quick_check.get("results") or []
      first_bytes = results[0].get("bytes", 9999) if results else 9999
      if quick_check.get("warning_count", 0) == 0 and first_bytes < 256:
        return summary or self.session.final_message

    # Discover any files written via `bash` scripts into workspace/deliverable roots.
    await self._discover_bash_created_files()

    # Phase 3: Deterministic Telemetry + Fresh-Context Adversarial Verification.
    verifier_tools = CORE_READ_ONLY_TOOLS + self.mcp_hub.openai_tools(read_only=True)
    mcp_note = ", `mcp_find`, `mcp_call`" if self.mcp_hub.entries else ""

    for fix_round in range(self.max_fix_rounds):
      left = self.session.time_left()
      if left is not None and left < self.finish_margin + MIN_VERIFY_SEC:
        break

      telemetry = await engineering_inspector.inspect_deliverable_paths(
          self.session, self.tracked_paths
      )
      telemetry_json = mcp_router.clip_middle(
          json.dumps(telemetry, indent=2, ensure_ascii=False), 12_000
      )
      await self.session.log(
          f"telemetry round {fix_round + 1}: "
          f"{len(self.tracked_paths)} tracked path(s), "
          f"{telemetry.get('warning_count', 0)} warning(s)"
      )

      verify_user = (
          f"## Original Task Instruction\n{self.session.instruction}\n\n"
          f"## Engineer's Summary\n{summary or '(empty summary)'}\n\n"
          f"## Automated Deliverable Telemetry\n```json\n{telemetry_json}\n```"
      )
      verify_messages = [
          {
              "role": "system",
              "content": VERIFIER_SYSTEM.format(
                  workdir=self.session.workdir,
                  mcp_note=mcp_note,
              )
              + recon_section
              + (mcp_prompt if not self.mcp_hub.direct_mode else ""),
          },
          {"role": "user", "content": verify_user},
      ]
      verify_reserve = (
          self.finish_margin
          if left is None
          else max(self.finish_margin, left * 0.45)
      )
      verdict, _ = await self.agent_loop(
          messages=verify_messages,
          tools=verifier_tools,
          reserve_sec=verify_reserve,
          phase="verify",
          record_final=False,
      )
      await self.session.log(f"verifier round {fix_round + 1}: {verdict[:1000]}")

      if is_verifier_pass(verdict) and telemetry.get("warning_count", 0) == 0:
        break

      left_after = self.session.time_left()
      if left_after is not None and left_after < self.finish_margin + 90:
        break

      gap_report = verdict if not is_verifier_pass(verdict) else ""
      warn_report = (
          "\nAutomated telemetry warnings:\n- "
          + "\n- ".join(telemetry.get("warnings", []))
          if telemetry.get("warning_count", 0) > 0
          else ""
      )
      worker_messages.append({
          "role": "user",
          "content": (
              "An independent peer-review engineer audited your deliverables and "
              "found issues that could invalidate hard constraints (`G = 0`) or "
              f"reduce optimality:\n\n{gap_report}{warn_report}\n\n"
              "Fix every issue carefully, re-verify with `inspect_deliverables`, "
              "and reply with your complete updated executive summary."
          ),
      })
      next_reserve = (
          self.finish_margin
          if left_after is None or fix_round == self.max_fix_rounds - 1
          else max(self.finish_margin, left_after * 0.30)
      )
      updated, _ = await self.agent_loop(
          messages=worker_messages,
          tools=worker_tools,
          reserve_sec=next_reserve,
          phase="fix",
          record_final=True,
      )
      if updated:
        summary = updated
      await self._discover_bash_created_files()

    return summary or self.session.final_message

  async def _discover_bash_created_files(self) -> None:
    """Finds new files created in workspace roots via `bash` Python scripts."""
    post_recon = await engineering_inspector.run_workspace_recon(self.session)
    files = post_recon.get("files") if isinstance(post_recon.get("files"), list) else []
    for item in files:
      if isinstance(item, dict) and isinstance(item.get("path"), str):
        p = item["path"]
        if p not in self.initial_files:
          self.record_deliverable(p)

  async def agent_loop(
      self,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      reserve_sec: float,
      phase: str,
      record_final: bool,
  ) -> tuple[str, int]:
    """Runs a streaming tool-calling loop until completion or `reserve_sec`."""
    nudges = 0
    length_stalls = 0
    head = ""
    tool_rounds = 0
    prompt_tokens = 0
    self._force_effort = None
    self._pending_visual_blocks.clear()

    while True:
      left = self.session.time_left()
      if left is not None and left < reserve_sec:
        self._force_effort = None
        text = await self._wrap_up(messages, tools, "Time budget for this step reached.")
        if record_final and text:
          self.session.final_message = text
        return text or visible_text(head), tool_rounds

      try:
        reply, prompt_tokens = await self.complete_with_recovery(
            messages=messages,
            tools=tools,
            tool_choice="auto",
            reserve_sec=reserve_sec,
            phase=phase,
            prompt_tokens=prompt_tokens,
            head=head if record_final else None,
        )
      except (OutOfTime, CutOff):
        self._force_effort = None
        text = await self._wrap_up(messages, tools, "Time is almost up.")
        if record_final and text:
          self.session.final_message = text
        return text or visible_text(head), tool_rounds

      parsed_args = [parse_tool_arguments(c) for c in reply.calls.values()]
      if reply.text or reply.calls:
        messages.append(reply.to_message())

      combined_text = visible_text(head + reply.text)
      if record_final and combined_text:
        self.session.final_message = combined_text

      if not reply.calls:
        if visible_text(reply.text) and reply.finish == "length":
          nudges = 0
          length_stalls = 0
          head = head + reply.text
          messages.append({
              "role": "user",
              "content": (
                  f"Your reply hit the {self.max_output}-token output ceiling. "
                  "Continue seamlessly where it stopped (write large outputs to "
                  "files with `write_file` instead of inline text)."
              ),
          })
          continue
        if not visible_text(reply.text) and reply.finish == "length":
          length_stalls += 1
          await self.session.log(
              f"thinking exhausted {self.max_output}-token output limit "
              f"(stall {length_stalls}); lowering effort to emit modular tool call"
          )
          if length_stalls <= 3:
            self._force_effort = "medium" if length_stalls == 1 else "low"
            messages.append({
                "role": "user",
                "content": (
                    f"ALERT: Your internal reasoning consumed the entire "
                    f"{self.max_output}-token output budget before emitting any "
                    "tool call or text! Do NOT plan everything in one massive "
                    "script. Immediately call `write_file` or `bash` to write "
                    "ONE compact, modular Python script (<250 lines) or build "
                    "the required deliverable right now."
                ),
            })
            continue
          self._force_effort = None
        if visible_text(reply.text) or nudges >= 2:
          self._force_effort = None
          return combined_text, tool_rounds
        nudges += 1
        messages.append({
            "role": "user",
            "content": "Continue working, or provide your final answer if done.",
        })
        continue

      nudges = 0
      length_stalls = 0
      self._force_effort = None
      head = ""
      tool_rounds += 1
      self._pending_visual_blocks.clear()

      # Pareto Cache & Image Hygiene: archive visual base64 payloads older than IMAGE_RETENTION_ROUNDS
      purged_imgs = purge_visual_messages(
          messages,
          current_round=tool_rounds,
          max_age_rounds=self.image_retention_rounds,
      )
      if purged_imgs:
        await self.session.log(
            f"archived {purged_imgs} aged visual sheet payload(s) for Pareto token hygiene"
        )

      for call, args in zip(reply.calls.values(), parsed_args):
        if isinstance(args, dict):
          output = await self.dispatch_tool(
              call["name"], args, read_only=(phase == "verify")
          )
        else:
          output = args
          if reply.finish == "length":
            output += (
                f" Your reply hit the {self.max_output}-token output ceiling; "
                "write large files in smaller chunks or via a Python script."
            )
        messages.append({
            "role": "tool",
            "tool_call_id": call["id"],
            "content": output,
        })

      left_after = self.session.time_left()
      if left_after is not None:
        step_left_min = max(0, int((left_after - reserve_sec) // 60))
        total_left_min = max(0, int(left_after // 60))
        messages[-1]["content"] += (
            f"\n[Clock: {step_left_min}m left in {phase} phase | "
            f"{total_left_min}m total left]"
        )

      # Inject multimodal user inspection turn right after tool outputs (100% provider-compatible!)
      if self._pending_visual_blocks and self.vision_supported:
        visual_parts = [
            {
                "type": "text",
                "text": (
                    "Visual inspection sheets requested via `view_image` "
                    "(extract all dimensions, coordinates, elevations, tags, "
                    "and notes directly; call `view_image` with `crop_box` to "
                    "zoom into fine text or schedules):"
                ),
            },
            *self._pending_visual_blocks,
        ]
        messages.append({
            "role": "user",
            "content": visual_parts,
            "_hu_img_round": tool_rounds,
        })
        self._pending_visual_blocks.clear()

      if prompt_tokens > self.compact_at_limit():
        prompt_tokens = await self.compact_history(messages, tools, prompt_tokens)

  async def _wrap_up(
      self,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      reason: str,
  ) -> str:
    """Requests a final `tool_choice='none'` summary within remaining time."""
    wrap_msgs = list(messages) + [{
        "role": "user",
        "content": (
            f"{reason} Stop calling tools immediately and reply with your "
            "complete summary: deliverable file paths, MCP actions, and key "
            "verified engineering results."
        ),
    }]
    left = self.session.time_left()
    reserve = (
        0.0
        if left is None
        else max(0.0, left - max(5.0, taskbridge.time_share(left, 30.0) or 30.0))
    )
    try:
      reply, _ = await self.complete_with_recovery(
          messages=wrap_msgs,
          tools=tools,
          tool_choice="none",
          reserve_sec=reserve,
          phase="wrap_up",
          prompt_tokens=0,
          head="",
      )
      return visible_text(reply.text)
    except (CutOff, OutOfTime, openai.OpenAIError):
      return ""

  async def complete_with_recovery(
      self,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      tool_choice: str,
      reserve_sec: float,
      phase: str,
      prompt_tokens: int,
      head: str | None = None,
  ) -> tuple[StreamedReply, int]:
    """Streams one completion with automatic 400 remedy and exponential backoff."""
    waits = iter(RETRY_WAITS)
    while True:
      try:
        reply = await self.stream_once(
            messages=messages,
            tools=tools,
            tool_choice=tool_choice,
            reserve_sec=reserve_sec,
            phase=phase,
            prompt_tokens=prompt_tokens,
            head=head,
        )
        if reply.finish is None:
          raise StreamCut("SSE stream ended without finish_reason")
        new_prompt_tokens = await self.report_usage(reply, messages)
        return reply, new_prompt_tokens
      except openai.APIStatusError as exc:
        if exc.status_code == 400:
          fixed, prompt_tokens = await self.remedy_bad_request(
              str(exc), messages, tools, prompt_tokens
          )
          if fixed:
            continue
        if not (exc.status_code in (408, 409, 429) or exc.status_code >= 500):
          raise
        failure: Exception = exc
      except StreamBadRequest as exc:
        fixed, prompt_tokens = await self.remedy_bad_request(
            str(exc), messages, tools, prompt_tokens
        )
        if fixed:
          continue
        raise
      except (openai.APIError, StreamCut) as exc:
        failure = exc

      wait = next(waits, None)
      if wait is None:
        raise failure
      left = self.session.time_left()
      if left is not None and left - wait < reserve_sec:
        await self.session.log(
            f"model retry aborted ({str(failure)[:240]}); <{wait}s before reserve"
        )
        raise OutOfTime(str(failure)[:240]) from failure
      await self.session.log(
          f"transient model error ({str(failure)[:240]}); retrying in {wait}s"
      )
      await asyncio.sleep(wait)

  async def stream_once(
      self,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      tool_choice: str,
      reserve_sec: float,
      phase: str,
      prompt_tokens: int,
      head: str | None = None,
  ) -> StreamedReply:
    """Streams a single Chat Completions or Responses API call."""
    left = self.session.time_left()
    self.max_output = self.compute_output_limit(prompt_tokens)
    reply = StreamedReply()
    effort_kw = self.select_effort(phase, tool_choice)

    async def _consume() -> None:
      if self.use_responses_api:
        await self._stream_responses_api(reply, messages, tools, tool_choice, effort_kw)
        return
      kwargs: dict[str, Any] = {
          "model": self.model_name,
          "messages": mark_claude_cache(messages, self.model_name),
          "stream": True,
          "stream_options": {"include_usage": True},
          **effort_kw,
          self.token_limit_param: self.max_output,
      }
      if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = tool_choice
      stream = await self.client.chat.completions.create(**kwargs)
      async for chunk in stream:
        reply.usage = getattr(chunk, "usage", None) or reply.usage
        choices = getattr(chunk, "choices", None)
        if not choices:
          continue
        delta = choices[0].delta
        reply.finish = choices[0].finish_reason or reply.finish
        reply.text += getattr(delta, "content", None) or ""
        reply.reasoning += (
            getattr(delta, "reasoning_content", None)
            or getattr(delta, "reasoning", None)
            or ""
        )
        reply.extra = merged_extra(reply.extra, extra_fields(delta, DELTA_FIELDS))
        for tc_part in getattr(delta, "tool_calls", None) or []:
          reply.add_call_delta(tc_part)

    timeout = None if left is None else max(0.1, left - reserve_sec)
    try:
      await asyncio.wait_for(_consume(), timeout)
    except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
      if head is not None:
        partial = visible_text(head + reply.text)
        if partial:
          self.session.final_message = partial
      if isinstance(exc, asyncio.CancelledError):
        raise
      raise CutOff() from None
    except openai.APIError as exc:
      info = {
          "message": getattr(exc, "message", None) or str(exc),
          "type": getattr(exc, "type", None),
          "code": getattr(exc, "code", None),
      }
      if isinstance(exc, openai.APIStatusError) or isinstance(
          classify_stream_error(info), StreamCut
      ):
        raise
      raise StreamBadRequest(info["message"]) from exc

    for idx, call in reply.calls.items():
      call["id"] = call["id"] or f"call_{idx}_{len(messages)}"
      call["name"] = call["name"].split("<|")[0].strip()
    return reply

  async def _stream_responses_api(
      self,
      reply: StreamedReply,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      tool_choice: str,
      effort_kw: dict[str, str],
  ) -> None:
    """Streams an OpenAI Responses API call (`gpt-6` family)."""
    effort_val = effort_kw.get("reasoning_effort")
    resp_tools = [
        {"type": "function", **t["function"], "strict": False} for t in tools
    ]
    stream = await self.client.responses.create(
        model=self.model_name,
        input=to_responses_input(messages),
        tools=resp_tools,
        tool_choice=tool_choice,
        stream=True,
        store=False,
        include=["reasoning.encrypted_content"],
        max_output_tokens=self.max_output,
        **({"reasoning": {"effort": effort_val}} if effort_val else {}),
    )
    async for event in stream:
      kind = getattr(event, "type", "")
      if kind == "response.output_text.delta":
        reply.text += getattr(event, "delta", "") or ""
      elif kind in ("error", "response.failed"):
        err_obj = getattr(getattr(event, "response", None), "error", None) or event
        raise classify_stream_error(err_obj)
      elif kind in ("response.completed", "response.incomplete"):
        done = event.response
        items = [i.model_dump(exclude_none=True) for i in done.output or []]
        reply.extra = {"output_items": items}
        reply.text = "".join(
            part.get("text", "")
            for item in items
            if item.get("type") == "message"
            for part in item.get("content") or []
            if part.get("type") == "output_text"
        )
        for item in items:
          if item.get("type") == "function_call":
            reply.calls[len(reply.calls)] = {
                "id": item.get("call_id") or "",
                "name": item.get("name") or "",
                "arguments": item.get("arguments") or "",
                "extra": {},
                "function_extra": {},
            }
        u = getattr(done, "usage", None)
        if u is not None:
          details = getattr(u, "input_tokens_details", None)
          reply.usage = types.SimpleNamespace(
              prompt_tokens=getattr(u, "input_tokens", 0) or 0,
              completion_tokens=getattr(u, "output_tokens", 0) or 0,
              prompt_tokens_details=types.SimpleNamespace(
                  cached_tokens=getattr(details, "cached_tokens", 0) or 0
              ),
          )
        inc_reason = getattr(getattr(done, "incomplete_details", None), "reason", None)
        if kind == "response.completed":
          reply.finish = "tool_calls" if reply.calls else "stop"
        else:
          reply.finish = inc_reason if inc_reason == "content_filter" else "length"

  async def report_usage(
      self, reply: StreamedReply, messages: list[dict[str, Any]]
  ) -> int:
    """Reports token usage to `taskbridge.Session` and returns prompt tokens."""
    if reply.usage is None:
      return self.estimate_tokens(messages)
    prompt_toks = int(getattr(reply.usage, "prompt_tokens", 0) or 0)
    comp_toks = int(getattr(reply.usage, "completion_tokens", 0) or 0)
    details = getattr(reply.usage, "prompt_tokens_details", None)
    cached_toks = int(getattr(details, "cached_tokens", 0) or 0)
    await self.session.usage(self.model_name, prompt_toks, comp_toks, cached_toks)
    return prompt_toks

  @staticmethod
  def estimate_tokens(messages: list[dict[str, Any]]) -> int:
    """Estimates prompt token count while pricing `image_url` blocks realistically (~1,100 tokens/image)."""
    total = 0
    for m in messages:
      content = m.get("content")
      if isinstance(content, list):
        for part in content:
          if not isinstance(part, dict):
            continue
          if part.get("type") == "image_url":
            total += 1100
          else:
            total += len(json.dumps(part)) // 4
      else:
        total += (
            len(
                json.dumps({
                    k: v
                    for k, v in m.items()
                    if k != "output_items" and not k.startswith("_hu_")
                })
            )
            // 4
        )
    return total

  def compute_output_limit(self, prompt_tokens: int) -> int:
    """Clamps `output_ceiling` to fit inside a learned `context_window`."""
    if not self.context_window:
      return self.output_ceiling
    room = self.context_window - prompt_tokens - CONTEXT_MARGIN
    return max(MIN_OUTPUT, min(self.output_ceiling, room))

  def compact_at_limit(self) -> int:
    """Returns prompt token count at which proactive compaction triggers."""
    if not self.context_window:
      return self.compact_threshold
    room = min(self.output_ceiling, self.context_window // 2)
    return max(
        self.context_window // 4,
        min(self.compact_threshold, self.context_window - room - CONTEXT_MARGIN),
    )

  async def remedy_bad_request(
      self,
      error: str,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      prompt_tokens: int,
  ) -> tuple[bool, int]:
    """Adjusts request parameters, falls back on text-only models, or compacts context on HTTP 400."""
    # Automatic graceful fallback if a strictly text-only model rejects `image_url`
    if self.vision_supported and VISION_UNSUPPORTED_RE.search(error):
      dropped = purge_visual_messages(messages, current_round=999999, force_all=True)
      if dropped:
        self.vision_supported = False
        await self.session.log(
            f"endpoint rejected multimodal image_url ({error[:160]}); "
            f"converted {dropped} image block(s) to text-only fallback"
        )
        return True, self.estimate_tokens(messages)

    if CONTEXT_FULL.search(error):
      w_match, p_match = WINDOW_RE.search(error), PROMPT_RE.search(error)
      if w_match:
        self.context_window = int(next(g for g in w_match.groups() if g))
      if p_match:
        prompt_tokens = int(next(g for g in p_match.groups() if g))
      sent = self.max_output
      if (
          w_match
          and p_match
          and self.context_window
          and (self.context_window - prompt_tokens - CONTEXT_MARGIN) >= MIN_OUTPUT
          and self.compute_output_limit(prompt_tokens) < sent
      ):
        return True, prompt_tokens
      new_toks = await self.compact_history(
          messages, tools, prompt_tokens, force=True
      )
      if new_toks < prompt_tokens or self.estimate_tokens(messages) < prompt_tokens:
        return True, new_toks
      if self._cut_unread_results(messages):
        return True, self.estimate_tokens(messages)
      return False, prompt_tokens

    if not self.use_responses_api and RESPONSES_ONLY.search(error):
      self.use_responses_api = True
      return True, prompt_tokens
    if (
        self.token_limit_param == "max_completion_tokens"
        and "max_completion_tokens" in error
        and UNSUPPORTED.search(error)
    ):
      self.token_limit_param = "max_tokens"
      return True, prompt_tokens
    if self.effort_enabled and re.search(r"reasoning[._]effort", error):
      self.effort_enabled = False
      return True, prompt_tokens
    if self._shrink_output_ceiling(error):
      return True, prompt_tokens
    return False, prompt_tokens

  def _shrink_output_ceiling(self, error: str) -> bool:
    """Lowers `output_ceiling` when an endpoint declares a smaller max output."""
    if UNSUPPORTED.search(error):
      return False
    excl = re.search(r"(\d+)\s*\(exclusive\)", error)
    stated = re.search(
        r"at most (\d+)|(\d+), which is the maximum|"
        r"maximum (?:allowed )?(?:number of )?(?:output|completion) tokens (?:is |of )?(\d+)",
        error,
        re.I,
    )
    if excl:
      new_cap = int(excl.group(1)) - 1
    elif stated:
      new_cap = int(next(g for g in stated.groups() if g))
    elif re.search(r"max_?(completion_)?tokens|maxOutputTokens|output tokens", error, re.I):
      new_cap = self.max_output // 2
    else:
      return False
    if new_cap >= self.max_output or new_cap < MIN_OUTPUT:
      return False
    self.output_ceiling = new_cap
    return True

  @staticmethod
  def _unread_tool_messages(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    last_assistant = max(
        (idx for idx, m in enumerate(messages) if m["role"] == "assistant"),
        default=0,
    )
    return [m for m in messages[last_assistant:] if m["role"] == "tool"]

  def _cut_unread_results(self, messages: list[dict[str, Any]]) -> bool:
    """Clips oversized unread tool results as a last resort on context overflow."""
    unread = [
        m
        for m in self._unread_tool_messages(messages)
        if isinstance(m.get("content"), str) and len(m["content"]) > 2 * UNREAD_KEEP
    ]
    if not unread:
      return False
    for m in unread:
      m["content"] = mcp_router.clip_middle(
          m["content"], max(UNREAD_KEEP, len(m["content"]) // 2)
      )
    return True

  async def compact_history(
      self,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      prompt_tokens: int,
      force: bool = False,
  ) -> int:
    """Purges old visual blocks & read tool outputs first, then summarizes with Plan-Keeper pin."""
    purged_vis = purge_visual_messages(
        messages, current_round=999999, force_all=True
    )
    unread_ids = {id(m) for m in self._unread_tool_messages(messages)}
    tool_msgs = [(i, m) for i, m in enumerate(messages) if m["role"] == "tool"]
    candidates = tool_msgs if force else tool_msgs[:-KEEP_RECENT_RESULTS]
    size = max(self.estimate_tokens(messages), prompt_tokens if force else 0)
    cut_count = 0
    for _, m in candidates:
      if force and self.context_window and size <= self.compact_at_limit():
        break
      if isinstance(m.get("content"), str) and len(m["content"]) > 600 and id(m) not in unread_ids:
        size -= (len(m["content"]) - 400) // 4
        m["content"] = (
            m["content"][:400]
            + "\n[... trimmed to save context; re-run tool if needed ...]"
        )
        cut_count += 1
    if cut_count or purged_vis:
      await self.session.log(
          f"compacted {cut_count} historical tool outputs and {purged_vis} image blocks"
      )
      est = self.estimate_tokens(messages)
      if not force or not self.context_window or est <= self.compact_at_limit():
        return est

    cut_idx = len(messages) - 6
    while cut_idx > 3 and messages[cut_idx]["role"] == "tool":
      cut_idx -= 1
    if cut_idx < 10:
      return self.estimate_tokens(messages)

    try:
      notes_reply = await self.stream_once(
          messages=messages[:cut_idx] + [{"role": "user", "content": SUMMARY_PROMPT}],
          tools=tools,
          tool_choice="none",
          reserve_sec=self.finish_margin,
          phase="compact",
          prompt_tokens=0,
      )
      await self.report_usage(notes_reply, messages)
      notes_text = visible_text(notes_reply.text)
      if notes_reply.finish and notes_text:
        plan_pin = self.build_plan_keeper_pin()
        messages[:] = (
            messages[:2]
            + [{
                "role": "user",
                "content": (
                    f"{plan_pin}\n\n"
                    "## Checkpoint Notes (earlier turns compacted)\n"
                    + notes_text
                ),
            }]
            + messages[cut_idx:]
        )
        await self.session.log(
            f"summarized {cut_idx - 2} earlier messages with Plan-Keeper pin"
        )
    except (openai.OpenAIError, CutOff, asyncio.TimeoutError):
      pass
    return self.estimate_tokens(messages)

  async def dispatch_tool(
      self, name: str, args: dict[str, Any], read_only: bool = False
  ) -> str:
    """Executes one built-in or MCP tool call inside the task container."""
    await self.session.log(f"{name} {json.dumps(args, ensure_ascii=False)[:350]}")
    try:
      if name == "mcp_find":
        return self.mcp_hub.find(
            str(args.get("query") or ""),
            limit=int(args.get("limit") or 10),
        )
      if name == "mcp_call":
        return await self.mcp_hub.call(args.get("tool"), args.get("arguments"))
      if name == "mcp_batch":
        return await self.mcp_hub.batch(args.get("calls"))
      if self.mcp_hub.resolve_name(name):
        return await self.mcp_hub.call(name, args)

      if name == "bash":
        return mcp_router.clip_middle(
            await self._tool_bash(
                str(args["command"]), int(args.get("timeout_sec") or 120)
            ),
            TOOL_RESULT_CHARS,
        )
      if name == "read_file":
        return mcp_router.clip_middle(
            await self._tool_read_file(str(args["path"])),
            TOOL_RESULT_CHARS,
        )
      if name == "view_image":
        return await self._tool_view_image(args)
      if name == "inspect_deliverables":
        raw_paths = args.get("paths")
        path_list = (
            [str(p) for p in raw_paths]
            if isinstance(raw_paths, list)
            else ([str(raw_paths)] if raw_paths else self.tracked_paths)
        )
        report = await engineering_inspector.inspect_deliverable_paths(
            self.session, path_list
        )
        return mcp_router.clip_middle(
            json.dumps(report, indent=2, ensure_ascii=False), TOOL_RESULT_CHARS
        )

      if read_only:
        return f"error: tool {name!r} is disabled in read-only verifier mode"

      if name == "write_file":
        return await self._tool_write_file(
            str(args["path"]),
            str(args["content"]),
            bool(args.get("append", False)),
        )
      if name == "edit_file":
        return await self._tool_edit_file(
            str(args["path"]),
            str(args["old_text"]),
            str(args["new_text"]),
            bool(args.get("replace_all", False)),
        )

      return f"error: unknown tool {name!r}"
    except taskbridge.TaskError as exc:
      return f"error: {exc}"
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
      return f"error: {type(exc).__name__}: {exc}"

  async def _tool_view_image(self, args: dict[str, Any]) -> str:
    if not self.vision_supported:
      return (
          "Multimodal `view_image` is disabled because the active model endpoint "
          "is text-only; inspect files via `bash` with `python3` instead."
      )
    raw_paths = args.get("paths")
    if isinstance(raw_paths, str):
      paths = [raw_paths]
    elif isinstance(raw_paths, list):
      paths = [str(p) for p in raw_paths if p]
    else:
      return "error: `paths` must be a non-empty array of file paths"

    raw_crop = args.get("crop_box")
    crop_box: list[float] | None = None
    if isinstance(raw_crop, list) and len(raw_crop) == 4:
      crop_box = [float(v) for v in raw_crop]

    page = int(args.get("page") or 1)
    dpi = int(args.get("dpi") or 160)
    zoom = int(args.get("zoom") or 1)
    summary, blocks = await engineering_inspector.load_visual_blocks(
        self.session,
        paths=paths,
        crop_box=crop_box,
        page=page,
        dpi=dpi,
        zoom=zoom,
    )
    if blocks:
      # Cap total queued images in a single turn to 8 image blocks (16 content items)
      room = max(0, 16 - len(self._pending_visual_blocks))
      self._pending_visual_blocks.extend(blocks[:room])
    return summary

  async def _tool_bash(self, command: str, timeout_sec: int = 120) -> str:
    cap = int(self.session.limits.get("exec_timeout_sec") or 600)
    left = self.session.time_left()
    if left is not None:
      cap = min(cap, max(1, int(left - self.finish_margin)))
    res = await self.session.exec(
        command, taskbridge.positive_int(timeout_sec, 120, cap)
    )
    timed_out = " (timed out)" if res.get("timed_out") else ""
    return (
        f"exit code {res['exit_code']}{timed_out}\n"
        f"{res.get('output') or '(no output)'}"
    )

  async def _tool_read_file(self, path: str) -> str:
    resolved = self.resolve_path(path)
    data = await self.session.read_file(resolved)
    low = resolved.lower()
    if low.endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")):
      return (
          f"{path} is an image drawing ({len(data)} bytes). Call `view_image` "
          f'with `paths: ["{path}"]` (and optional `crop_box: [x1, y1, x2, y2]` '
          "to zoom into schedules/notes/dimensions) to inspect it visually!"
      )
    if b"\x00" in data[:8192]:
      pdf_hint = (
          " If it contains visual drawings, scanned pages, or redline markups, "
          f'also call `view_image(paths=["{path}"], page=1)` to inspect it visually!'
          if low.endswith(".pdf")
          else ""
      )
      return (
          f"{path} is a binary file ({len(data)} bytes); inspect text/tables via "
          "`bash` with python3 (`openpyxl`, `pypdf`/`pymupdf`, `zipfile`, "
          f"`ifcopenshell`, `ezdxf`).{pdf_hint}"
      )
    return data.decode("utf-8", "replace") or "(empty file)"

  async def _tool_write_file(
      self, path: str, content: str, append: bool = False
  ) -> str:
    resolved = self.resolve_path(path)
    size = await self.session.write_file(resolved, content, append=append)
    self.record_deliverable(resolved)
    return f"{path} written ({size} bytes)"

  async def _tool_edit_file(
      self, path: str, old_text: str, new_text: str, replace_all: bool = False
  ) -> str:
    resolved = self.resolve_path(path)
    text = (await self.session.read_file(resolved)).decode("utf-8")
    count = text.count(old_text) if old_text else 0
    if count == 0:
      return f"error: `old_text` not found in {path}"
    if count > 1 and not replace_all:
      return (
          f"error: `old_text` appears {count} times in {path}; include more "
          "surrounding context or set `replace_all: true`"
      )
    updated = text.replace(old_text, new_text, -1 if replace_all else 1)
    await self.session.write_file(resolved, updated)
    self.record_deliverable(resolved)
    return f"replaced {count if replace_all else 1} occurrence(s) in {path}"


async def solve(session: taskbridge.Session) -> str:
  """Entrypoint invoked per task WebSocket connection by `taskbridge.run`."""
  model = os.environ.get("MODEL_NAME", "")
  print(
      f"hu-diamond-pareto-v2: workdir={session.workdir} model={model} "
      f"mcp_servers={len(session.mcp_servers)}",
      file=sys.stderr,
      flush=True,
  )
  return await DiamondHarness(session).run()


if __name__ == "__main__":
  taskbridge.run(solve)
