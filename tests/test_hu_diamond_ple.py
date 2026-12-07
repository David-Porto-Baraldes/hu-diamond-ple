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

"""Unit and WebSocket protocol tests for `hu-diamond-pareto` (v2)."""

from __future__ import annotations

import ast
import asyncio
import base64
import json
import os
import pathlib
import struct
import subprocess
import sys
import time
import types
import zipfile
import zlib
from typing import Any

import openai
import pytest
import websockets

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
PLE_ROOT = pathlib.Path("/Users/davidportobaraldes/ple-workspace/ple")
sys.path.insert(0, str(REPO_ROOT))
if PLE_ROOT.exists():
  sys.path.insert(0, str(PLE_ROOT))

import engineering_inspector  # noqa: E402
import mcp_router  # noqa: E402
import serve  # noqa: E402
import taskbridge  # noqa: E402


def _make_stdlib_rgba_png(width: int, height: int) -> bytes:
  """Synthesizes a valid multi-filter RGBA PNG using only `struct` + `zlib`."""
  bpp = 4
  raw = bytearray()
  prev = bytearray(width * bpp)
  for y in range(height):
    ftype = y % 5  # exercises None, Sub, Up, Average, and Paeth filters!
    raw.append(ftype)
    row = bytearray(width * bpp)
    for x in range(width):
      row[x * 4 + 0] = (x * 7 + y * 3) & 0xFF
      row[x * 4 + 1] = (x * 5 + y * 11) & 0xFF
      row[x * 4 + 2] = (x * 13 + y * 17) & 0xFF
      row[x * 4 + 3] = 255
    enc = bytearray(width * bpp)
    for i in range(width * bpp):
      a = row[i - bpp] if i >= bpp else 0
      b = prev[i]
      c = prev[i - bpp] if i >= bpp else 0
      if ftype == 0:
        val = row[i]
      elif ftype == 1:
        val = (row[i] - a) & 0xFF
      elif ftype == 2:
        val = (row[i] - b) & 0xFF
      elif ftype == 3:
        val = (row[i] - ((a + b) >> 1)) & 0xFF
      else:
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
        val = (row[i] - pr) & 0xFF
      enc[i] = val
    raw.extend(enc)
    prev = row

  def _chunk(tag: bytes, body: bytes) -> bytes:
    crc = zlib.crc32(tag + body) & 0xFFFFFFFF
    return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", crc)

  ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
  return (
      b"\x89PNG\r\n\x1a\n"
      + _chunk(b"IHDR", ihdr)
      + _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
      + _chunk(b"IEND", b"")
  )


def test_import_hoist_and_syntax_clean() -> None:
  """Ensures zero local import shadowing and clean AST across all modules."""
  for py_file in sorted(REPO_ROOT.glob("*.py")):
    src = py_file.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(py_file))
    top_imports: set[str] = set()
    for node in tree.body:
      if isinstance(node, ast.Import):
        for alias in node.names:
          top_imports.add((alias.asname or alias.name).split(".")[0])
      elif isinstance(node, ast.ImportFrom):
        for alias in node.names:
          top_imports.add(alias.asname or alias.name)

    for node in ast.walk(tree):
      if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        for sub in ast.walk(node):
          if isinstance(sub, ast.Import):
            for alias in sub.names:
              bound = (alias.asname or alias.name).split(".")[0]
              assert bound not in top_imports, f"{py_file.name}: {bound} hoisted"
          elif isinstance(sub, ast.ImportFrom):
            for alias in sub.names:
              bound = alias.asname or alias.name
              assert bound not in top_imports, f"{py_file.name}: {bound} hoisted"


def test_official_kit_spec_and_secret_scan() -> None:
  """Validates `submission.yaml` and key-scan rules with Google's official `kit`."""
  if not PLE_ROOT.exists():
    pytest.skip("Official ple repo not present")
  from kit import check as kit_check
  from kit import spec as kit_spec

  sub = kit_spec.load(REPO_ROOT)
  assert sub.name == "hu-diamond-pareto"
  assert sub.model.api == "google-cloud/gemini-4-neon"
  assert kit_spec.local_only(sub.model) == ""
  assert kit_check.crlf_scripts(sub, REPO_ROOT) == []

  deadline = time.monotonic() + 30.0
  for p in REPO_ROOT.rglob("*"):
    if p.is_file() and ".git" not in p.parts:
      hits = kit_check.key_lines(p, deadline)
      assert hits == [], f"Suspected secret pattern in {p}: lines {hits}"


class LocalContainerFakeSession(taskbridge.Session):
  """Fake `taskbridge.Session` backed by a real local `tmp_path` + mock MCP."""

  def __init__(
      self,
      workdir: pathlib.Path,
      instruction: str,
      mcp_tools: list[dict[str, Any]] | None = None,
      timeout_sec: float = 1200.0,
  ) -> None:
    mcp_servers = (
        [{"name": "apps", "url": "http://127.0.0.1:8000/mcp/", "transport": "streamable-http"}]
        if mcp_tools is not None
        else []
    )
    super().__init__(
        ws=None,
        task={
            "type": "task",
            "instruction": instruction,
            "workdir": str(workdir),
            "limits": {"agent_timeout_sec": timeout_sec, "exec_timeout_sec": 60},
            "mcp_servers": mcp_servers,
        },
    )
    self._local_dir = workdir
    self._mcp_tools = mcp_tools or []
    self.mcp_calls: list[tuple[str, dict[str, Any]]] = []
    self.logs: list[str] = []
    self.usages: list[tuple[str, int, int, int]] = []

  async def send(self, message: dict[str, Any]) -> None:
    if message.get("type") == "log":
      self.logs.append(message["text"])
    elif message.get("type") == "usage":
      self.usages.append((
          message["model"],
          message["input_tokens"],
          message["output_tokens"],
          message["cache_read_tokens"],
      ))

  async def exec(self, command: str, timeout_sec: int = 120) -> dict[str, Any]:
    proc = await asyncio.to_thread(
        subprocess.run,
        ["bash", "-c", command],
        cwd=str(self._local_dir),
        capture_output=True,
        text=True,
        timeout=timeout_sec,
    )
    return {
        "ok": True,
        "exit_code": proc.returncode,
        "output": (proc.stdout or "") + (proc.stderr or ""),
        "truncated": False,
        "timed_out": False,
    }

  async def read_file(self, path: str) -> bytes:
    target = pathlib.Path(path) if path.startswith("/") else (self._local_dir / path)
    return target.read_bytes()

  async def write_file(
      self, path: str, data: bytes | str, append: bool = False
  ) -> int:
    target = pathlib.Path(path) if path.startswith("/") else (self._local_dir / path)
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = data.encode("utf-8") if isinstance(data, str) else bytes(data)
    mode = "ab" if append else "wb"
    with target.open(mode) as fh:
      fh.write(raw)
    return target.stat().st_size

  async def http(
      self,
      url: str,
      method: str = "POST",
      headers: dict[str, str] | None = None,
      body: bytes = b"",
      timeout_sec: int = 120,
  ) -> dict[str, Any]:
    payload = json.loads(body.decode("utf-8") or "{}")
    rpc_method = payload.get("method")
    if "id" not in payload:
      return {"status": 202, "headers": {"Mcp-Session-Id": "s1"}, "body": b"", "truncated": False}
    if rpc_method == "initialize":
      res: Any = {
          "protocolVersion": "2025-06-18",
          "capabilities": {"tools": {}},
          "serverInfo": {"name": "apps", "version": "1.0"},
      }
    elif rpc_method == "tools/list":
      res = {"tools": self._mcp_tools}
    elif rpc_method == "tools/call":
      params = payload.get("params") or {}
      t_name = params.get("name", "")
      t_args = params.get("arguments") or {}
      self.mcp_calls.append((t_name, t_args))
      res = {
          "content": [{"type": "text", "text": f"OK:{t_name}:{json.dumps(t_args, sort_keys=True)}"}],
          "isError": False,
      }
    else:
      res = {}
    sse = b"event: message\ndata: " + json.dumps({"jsonrpc": "2.0", "id": payload["id"], "result": res}).encode() + b"\n\n"
    return {
        "status": 200,
        "headers": {"Content-Type": "text/event-stream", "Mcp-Session-Id": "s1"},
        "body": sse,
        "truncated": False,
    }


def test_mcp_router_scales_past_200_tools_and_batches(tmp_path: pathlib.Path) -> None:
  """Verifies >200 MCP tools switch to Catalog Mode + IDF search + concurrent batch."""

  async def _run() -> None:
    tools = [
        {
            "name": f"sheet_calc_column_{i}",
            "description": f"Computes structural column load {i} in spreadsheet.",
            "inputSchema": {
                "type": "object",
                "properties": {"col_id": {"type": "integer"}},
                "required": ["col_id"],
            },
        }
        for i in range(215)
    ]
    tools.append({
        "name": "submit_pto_interconnection_memo",
        "description": "Files the official utility Permission-To-Operate solar interconnection approval memo.",
        "inputSchema": {
            "type": "object",
            "properties": {"feeder_kv": {"type": "number"}, "approved": {"type": "boolean"}},
            "required": ["feeder_kv", "approved"],
        },
    })

    session = LocalContainerFakeSession(tmp_path, "Check PTO", mcp_tools=tools)
    hub = mcp_router.MCPHub(session)
    prompt_section = await hub.start()

    assert not hub.direct_mode
    assert "Catalog Mode" in prompt_section
    fn_defs = hub.openai_tools(read_only=False)
    assert [f["function"]["name"] for f in fn_defs] == ["mcp_find", "mcp_call", "mcp_batch"]

    search_out = hub.find("Permission-To-Operate feeder_kv interconnection")
    assert "apps__submit_pto_interconnection_memo" in search_out.splitlines()[0]

    single_out = await hub.call("submit_pto_interconnection_memo", {"feeder_kv": 13.8, "approved": True})
    assert "OK:submit_pto_interconnection_memo" in single_out

    batch_out = await hub.batch([
        {"tool": "apps__sheet_calc_column_1", "arguments": {"col_id": 1}},
        {"tool": "sheet_calc_column_2", "arguments": {"col_id": 2}},
        {"tool": "apps.sheet_calc_column_3", "arguments": {"col_id": 3}},
    ])
    assert "OK:sheet_calc_column_1" in batch_out
    assert "OK:sheet_calc_column_2" in batch_out
    assert "OK:sheet_calc_column_3" in batch_out
    assert len(session.mcp_calls) == 4

  asyncio.run(_run())


def test_zero_footprint_inspector_and_register_hygiene(
    tmp_path: pathlib.Path,
) -> None:
  """Verifies `engineering_inspector` detects NaN/Excel/ZIP/PDF/symlink/register/stub defects cleanly."""

  async def _run() -> None:
    session = LocalContainerFakeSession(tmp_path, "Inspect deliverables")

    recon_empty = await engineering_inspector.run_workspace_recon(session)
    assert recon_empty["files"] == []
    assert list(tmp_path.iterdir()) == []

    good_csv = tmp_path / "good_schedule.csv"
    good_csv.write_text("cable_id,ampacity_a,vdrop_pct\nC1,240.5,1.82\n", encoding="utf-8")

    bad_csv = tmp_path / "bad_schedule.csv"
    bad_csv.write_text("cable_id,ampacity_a,vdrop_pct\nC1,NaN,#DIV/0!\n", encoding="utf-8")

    bad_reg_csv = tmp_path / "constraint_register.csv"
    bad_reg_csv.write_text(
        "document,clause,value,applies_to\n"
        '"UFC 3-301-01 SUPERSEDED; ASCE 7","1.1, 1.2, 1.3, 1.4","1 2 3 4 5 6 7 8 9 10",deck\n',
        encoding="utf-8",
    )

    stub_py = tmp_path / "solution.py"
    stub_py.write_text('raise SystemExit("dc_model submission stub was never replaced")\n', encoding="utf-8")

    fake_pdf = tmp_path / "fake_report.pdf"
    fake_pdf.write_text("Plain text pretending to be PDF", encoding="utf-8")

    bad_zip = tmp_path / "submission.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
      zf.writestr("empty.txt", b"")
      zf.writestr("broken.py", "def calc(:\n    pass\n")

    sym = tmp_path / "linked.csv"
    sym.symlink_to(good_csv)

    before_files = sorted(p.name for p in tmp_path.iterdir())
    report = await engineering_inspector.inspect_deliverable_paths(
        session,
        [
            str(good_csv),
            str(bad_csv),
            str(bad_reg_csv),
            str(stub_py),
            str(fake_pdf),
            str(bad_zip),
            str(sym),
            str(tmp_path / "missing.xlsx"),
        ],
    )
    after_files = sorted(p.name for p in tmp_path.iterdir())
    assert before_files == after_files, "Inspector must never create stray files!"

    res_by_name = {pathlib.Path(r["path"]).name: r for r in report["results"]}
    assert res_by_name["good_schedule.csv"]["warnings"] == []
    assert any("NaN" in w for w in res_by_name["bad_schedule.csv"]["warnings"])
    assert any("superseded" in w.lower() for w in res_by_name["constraint_register.csv"]["warnings"])
    assert any(">8 numbers" in w for w in res_by_name["constraint_register.csv"]["warnings"])
    assert any("stub" in w.lower() for w in res_by_name["solution.py"]["warnings"])
    assert any("%PDF-" in w for w in res_by_name["fake_report.pdf"]["warnings"])
    assert any("0-byte" in w for w in res_by_name["submission.zip"]["warnings"])
    assert any("SyntaxError" in w for w in res_by_name["submission.zip"]["warnings"])
    assert any("SYMLINK" in w for w in res_by_name["linked.csv"]["warnings"])
    assert any("DOES NOT EXIST" in w for w in res_by_name["missing.xlsx"]["warnings"])

  asyncio.run(_run())


def test_stdlib_png_crop_view_image_aging_and_plan_keeper(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  """Verifies PIL-free `view_image` PNG crop/zoom, Pareto image aging, fallback, and Plan-Keeper."""
  monkeypatch.setenv("MODEL_NAME", "gemini-4-neon")
  monkeypatch.setenv("IMAGE_RETENTION_ROUNDS", "2")

  # 1. Pure-stdlib PNG crop & auto-zoom verification (0 PIL needed)
  sheet_bytes = _make_stdlib_rgba_png(320, 220)
  img_dir = tmp_path / "input"
  img_dir.mkdir()
  sheet_path = img_dir / "A-101.png"
  sheet_path.write_bytes(sheet_bytes)

  cropped, fw, fh, box = engineering_inspector.crop_and_zoom_png_stdlib(
      sheet_bytes, crop_box=[40, 30, 140, 110], zoom=2
  )
  assert (fw, fh) == (320, 220)
  assert box == (40, 30, 140, 110)
  _, cw, ch, _ = engineering_inspector.crop_and_zoom_png_stdlib(cropped, None)
  assert (cw, ch) == (200, 160)

  async def _run() -> None:
    session = LocalContainerFakeSession(
        tmp_path,
        "Inspect input/A-101.png and write output/solution.py and output/reconciliation.json.",
        timeout_sec=3600.0,
    )
    harness = serve.DiamondHarness(session)
    assert "output/solution.py" in harness.deliverable_anchors
    assert "output/reconciliation.json" in harness.deliverable_anchors

    # Calling read_file on a PNG directs the agent to view_image
    rf_out = await harness.dispatch_tool("read_file", {"path": "input/A-101.png"})
    assert "view_image" in rf_out

    # Calling view_image queues multimodal blocks with zero disk footprint
    vi_out = await harness.dispatch_tool(
        "view_image",
        {"paths": ["input/A-101.png"], "crop_box": [0.25, 0.25, 0.75, 0.75]},
    )
    assert "320x220" in vi_out
    assert len(harness._pending_visual_blocks) == 2
    assert harness._pending_visual_blocks[1]["type"] == "image_url"

    # Simulate message list with visual block at round 1, then age past round 4
    msgs: list[dict[str, Any]] = [
        {"role": "system", "content": "sys"},
        {"role": "user", "content": session.instruction},
        {
            "role": "user",
            "content": list(harness._pending_visual_blocks),
            "_hu_img_round": 1,
        },
    ]
    wire = serve.clean_wire_messages(msgs)
    assert "_hu_img_round" not in wire[2]
    assert serve.purge_visual_messages(msgs, current_round=2, max_age_rounds=2) == 0
    assert serve.purge_visual_messages(msgs, current_round=4, max_age_rounds=2) == 1
    assert isinstance(msgs[2]["content"], str)
    assert "archived after 3 turns" in msgs[2]["content"]

    # Verify Plan-Keeper pin contains deliverable anchors
    pin = harness.build_plan_keeper_pin()
    assert "output/solution.py" in pin
    assert "G = 1" in pin

    # Verify automatic HTTP 400 fallback when a text-only model rejects image_url
    msgs_vis: list[dict[str, Any]] = [
        {"role": "system", "content": "sys"},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Sheet A-101"},
                {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAA"}},
            ],
            "_hu_img_round": 5,
        },
    ]
    fixed, _ = await harness.remedy_bad_request(
        "Invalid request: image_url is not supported by this text model",
        msgs_vis,
        [],
        2000,
    )
    assert fixed is True
    assert harness.vision_supported is False
    assert isinstance(msgs_vis[1]["content"], str)

  asyncio.run(_run())


class FakeChunkStream:
  """Async iterator yielding mocked OpenAI streaming chunks."""

  def __init__(self, chunks: list[Any]) -> None:
    self._chunks = chunks

  def __aiter__(self):
    return self._gen()

  async def _gen(self):
    for c in self._chunks:
      await asyncio.sleep(0.005)
      yield c


def _make_tool_chunk(
    call_id: str,
    fn_name: str,
    args_dict: dict[str, Any],
    thought_sig: str = "gemini4_sig_token_abc",
) -> list[Any]:
  tc = types.SimpleNamespace(
      index=0,
      id=call_id,
      type="function",
      function=types.SimpleNamespace(
          name=fn_name,
          arguments=json.dumps(args_dict),
          model_extra={},
      ),
      model_extra={"extra_content": {"google": {"thought_signature": thought_sig}}},
  )
  delta1 = types.SimpleNamespace(
      content=None, reasoning_content="calculating...", tool_calls=[tc], model_extra={}
  )
  c1 = types.SimpleNamespace(
      choices=[types.SimpleNamespace(delta=delta1, finish_reason=None)],
      usage=None,
  )
  c2 = types.SimpleNamespace(
      choices=[
          types.SimpleNamespace(
              delta=types.SimpleNamespace(content=None, tool_calls=None, model_extra={}),
              finish_reason="tool_calls",
          )
      ],
      usage=types.SimpleNamespace(
          prompt_tokens=800,
          completion_tokens=120,
          prompt_tokens_details=types.SimpleNamespace(cached_tokens=200),
      ),
  )
  return [c1, c2]


def _make_text_chunk(text: str) -> list[Any]:
  delta = types.SimpleNamespace(content=text, tool_calls=None, model_extra={})
  return [
      types.SimpleNamespace(
          choices=[types.SimpleNamespace(delta=delta, finish_reason="stop")],
          usage=types.SimpleNamespace(
              prompt_tokens=950,
              completion_tokens=60,
              prompt_tokens_details=types.SimpleNamespace(cached_tokens=400),
          ),
      )
  ]


def test_gemini4_thought_signature_multimodal_e2e_and_verifier_fix_loop(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  """Verifies `view_image` injection + `extra_content` preservation + `Verifier -> Fix -> PASS`."""
  monkeypatch.setenv("MODEL_NAME", "gemini-4-neon")
  (tmp_path / "design_spec.json").write_text(
      json.dumps({"max_vdrop_pct": 3.0, "load_kva": 500}), encoding="utf-8"
  )
  (tmp_path / "E-101.png").write_bytes(_make_stdlib_rgba_png(160, 120))

  recorded_requests: list[dict[str, Any]] = []
  scripted_turns = [
      # 1. Worker Turn 1: calls view_image on E-101.png
      _make_tool_chunk(
          "call_v1",
          "view_image",
          {"paths": ["E-101.png"], "crop_box": [10, 10, 120, 90]},
          thought_sig="sig_turn_view",
      ),
      # 2. Worker Turn 2: writes a draft CSV containing NaN by mistake
      _make_tool_chunk(
          "call_w1",
          "write_file",
          {
              "path": "output/wire_schedule.csv",
              "content": "feeder,size_kcmil,vdrop_pct\nF1,350,NaN\n",
          },
          thought_sig="sig_turn_1",
      ),
      # 3. Worker Turn 3: claims done
      _make_text_chunk("Drafted output/wire_schedule.csv for F1."),
      # 4. Verifier Round 1: flags the NaN & unverified voltage drop
      _make_text_chunk(
          "1. output/wire_schedule.csv has `NaN` in R2C3 (`vdrop_pct`). Compute exact percentage <= 3.0%."
      ),
      # 5. Worker Fix Turn 1: overwrites CSV with exact verified calculation
      _make_tool_chunk(
          "call_w2",
          "write_file",
          {
              "path": "output/wire_schedule.csv",
              "content": "feeder,size_kcmil,vdrop_pct\nF1,500,1.94\n",
          },
          thought_sig="sig_turn_4",
      ),
      # 6. Worker Fix Turn 2: updated executive summary
      _make_text_chunk(
          "Delivered `/output/wire_schedule.csv`: optimized F1 to 500 kcmil with 1.94% voltage drop (<= 3.0%)."
      ),
      # 7. Verifier Round 2: approves with PASS!
      _make_text_chunk("PASS"),
  ]

  class FakeCompletions:
    async def create(self, **kwargs: Any) -> FakeChunkStream:
      recorded_requests.append(kwargs)
      return FakeChunkStream(scripted_turns.pop(0))

  fake_client = types.SimpleNamespace(
      chat=types.SimpleNamespace(completions=FakeCompletions())
  )

  async def _run() -> None:
    session = LocalContainerFakeSession(
        tmp_path,
        "Inspect E-101.png and size feeder F1 in output/wire_schedule.csv with voltage drop <= 3.0%.",
        timeout_sec=3600.0,
    )
    harness = serve.DiamondHarness(session, client=fake_client)  # type: ignore[arg-type]
    final_msg = await harness.run()

    assert "1.94%" in final_msg
    csv_text = (tmp_path / "output" / "wire_schedule.csv").read_text(encoding="utf-8")
    assert "500,1.94" in csv_text
    assert "NaN" not in csv_text
    assert len(session.usages) == 7

    # Verify Turn 2 received the multimodal `image_url` user block AND preserved Gemini 4 `thought_signature`!
    turn2_msgs = recorded_requests[1]["messages"]
    assert all(not any(k.startswith("_hu_") for k in m) for m in turn2_msgs)
    vis_msgs = [m for m in turn2_msgs if isinstance(m.get("content"), list)]
    assert len(vis_msgs) == 1
    assert any(p.get("type") == "image_url" for p in vis_msgs[0]["content"])

    assistant_with_tc = [m for m in turn2_msgs if m.get("role") == "assistant" and m.get("tool_calls")][0]
    tc0 = assistant_with_tc["tool_calls"][0]
    assert tc0["extra_content"] == {"google": {"thought_signature": "sig_turn_view"}}

  asyncio.run(_run())


def test_websocket_cancel_sends_done_within_grace_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
  """Verifies live WebSocket server catches `cancel` and sends `done` cleanly."""
  monkeypatch.setenv("MODEL_NAME", "gemini-4-neon")

  async def _slow_handler(session: taskbridge.Session) -> str:
    session.final_message = "Partial memo saved at /app/memo.md (2,400 words)."
    await asyncio.sleep(30.0)
    return "Completed"

  async def _run() -> None:
    server = await websockets.serve(
        lambda ws: taskbridge._session(ws, _slow_handler),  # pylint: disable=protected-access
        "127.0.0.1",
        0,
        max_size=taskbridge.MAX_FRAME,
        ping_interval=None,
    )
    port = server.sockets[0].getsockname()[1]
    try:
      async with websockets.connect(f"ws://127.0.0.1:{port}") as ws:
        await ws.send(json.dumps({
            "type": "task",
            "protocol": 1,
            "session": "cancel-check",
            "instruction": "Write a long cooling memo.",
            "workdir": "/app",
            "limits": {"agent_timeout_sec": 600},
            "mcp_servers": [],
        }))
        await asyncio.sleep(0.05)
        t0 = time.monotonic()
        await ws.send(json.dumps({"type": "cancel", "reason": "timeout"}))
        frames = []
        while True:
          raw = await asyncio.wait_for(ws.recv(), timeout=9.0)
          msg = json.loads(raw)
          frames.append(msg)
          if msg.get("type") in ("done", "error"):
            break
        elapsed = time.monotonic() - t0
        assert elapsed < 9.0
        assert frames[-1]["type"] == "done"
        assert "Partial memo saved" in frames[-1]["final_message"]
    finally:
      server.close()
      await server.wait_closed()

  asyncio.run(_run())


def test_thinking_length_stall_recovers_by_lowering_effort(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  """Verifies empty `finish='length'` thinking stalls step down effort and emit tool calls."""
  monkeypatch.setenv("MODEL_NAME", "gemini-4-neon")
  (tmp_path / "task.md").write_text("Build output/submission.zip", encoding="utf-8")

  def _make_empty_length_chunk() -> list[Any]:
    delta = types.SimpleNamespace(
        content=None, reasoning_content="deeply overthinking...", tool_calls=None, model_extra={}
    )
    return [
        types.SimpleNamespace(
            choices=[types.SimpleNamespace(delta=delta, finish_reason="length")],
            usage=types.SimpleNamespace(
                prompt_tokens=1200,
                completion_tokens=65536,
                prompt_tokens_details=types.SimpleNamespace(cached_tokens=800),
            ),
        )
    ]

  recorded_requests: list[dict[str, Any]] = []
  scripted_turns = [
      _make_empty_length_chunk(),
      _make_tool_chunk(
          "call_mod_1",
          "write_file",
          {"path": "output/result.csv", "content": "id,val\n1,42.0\n"},
      ),
      _make_text_chunk("Created output/result.csv."),
      _make_text_chunk("PASS"),
  ]

  class FakeCompletions:
    async def create(self, **kwargs: Any) -> FakeChunkStream:
      recorded_requests.append(kwargs)
      return FakeChunkStream(scripted_turns.pop(0))

  fake_client = types.SimpleNamespace(
      chat=types.SimpleNamespace(completions=FakeCompletions())
  )

  async def _run() -> None:
    session = LocalContainerFakeSession(tmp_path, "Build output/result.csv", timeout_sec=3600.0)
    harness = serve.DiamondHarness(session, client=fake_client)  # type: ignore[arg-type]
    final_msg = await harness.run()

    assert "output/result.csv" in final_msg
    assert (tmp_path / "output" / "result.csv").is_file()
    assert recorded_requests[0]["reasoning_effort"] == "high"
    assert recorded_requests[1]["reasoning_effort"] == "medium"
    assert recorded_requests[2]["reasoning_effort"] == "high"

  asyncio.run(_run())
