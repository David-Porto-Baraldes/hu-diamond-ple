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

"""Unit and WebSocket protocol tests for `hu-diamond-pareto`."""

from __future__ import annotations

import ast
import asyncio
import base64
import json
import os
import pathlib
import subprocess
import sys
import time
import types
import zipfile
from typing import Any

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

    # Bare tool name resolution works seamlessly too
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


def test_zero_footprint_inspector_catches_defects_without_stray_files(
    tmp_path: pathlib.Path,
) -> None:
  """Verifies `engineering_inspector` detects NaN/Excel/ZIP/PDF/symlink defects cleanly."""

  async def _run() -> None:
    session = LocalContainerFakeSession(tmp_path, "Inspect deliverables")

    # 1. Clean workspace recon leaves 0 files
    recon_empty = await engineering_inspector.run_workspace_recon(session)
    assert recon_empty["files"] == []
    assert list(tmp_path.iterdir()) == []

    # 2. Create good & bad deliverables
    good_csv = tmp_path / "good_schedule.csv"
    good_csv.write_text("cable_id,ampacity_a,vdrop_pct\nC1,240.5,1.82\n", encoding="utf-8")

    bad_csv = tmp_path / "bad_schedule.csv"
    bad_csv.write_text("cable_id,ampacity_a,vdrop_pct\nC1,NaN,#DIV/0!\n", encoding="utf-8")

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
    assert any("%PDF-" in w for w in res_by_name["fake_report.pdf"]["warnings"])
    assert any("0-byte" in w for w in res_by_name["submission.zip"]["warnings"])
    assert any("SyntaxError" in w for w in res_by_name["submission.zip"]["warnings"])
    assert any("SYMLINK" in w for w in res_by_name["linked.csv"]["warnings"])
    assert any("DOES NOT EXIST" in w for w in res_by_name["missing.xlsx"]["warnings"])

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


def test_gemini4_thought_signature_and_verifier_fix_loop(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  """Verifies `extra_content` preservation + `Worker -> Verifier -> Fix -> PASS`."""
  monkeypatch.setenv("MODEL_NAME", "gemini-4-neon")
  # Add an input spec file so this runs the full engineering path (not micro fast-exit)
  (tmp_path / "design_spec.json").write_text(
      json.dumps({"max_vdrop_pct": 3.0, "load_kva": 500}), encoding="utf-8"
  )

  recorded_requests: list[dict[str, Any]] = []
  scripted_turns = [
      # 1. Worker Turn 1: writes a draft CSV containing NaN by mistake
      _make_tool_chunk(
          "call_w1",
          "write_file",
          {
              "path": "output/wire_schedule.csv",
              "content": "feeder,size_kcmil,vdrop_pct\nF1,350,NaN\n",
          },
          thought_sig="sig_turn_1",
      ),
      # 2. Worker Turn 2: claims done
      _make_text_chunk("Drafted output/wire_schedule.csv for F1."),
      # 3. Verifier Round 1: flags the NaN & unverified voltage drop
      _make_text_chunk(
          "1. output/wire_schedule.csv has `NaN` in R2C3 (`vdrop_pct`). Compute exact percentage <= 3.0%."
      ),
      # 4. Worker Fix Turn 1: overwrites CSV with exact verified calculation
      _make_tool_chunk(
          "call_w2",
          "write_file",
          {
              "path": "output/wire_schedule.csv",
              "content": "feeder,size_kcmil,vdrop_pct\nF1,500,1.94\n",
          },
          thought_sig="sig_turn_4",
      ),
      # 5. Worker Fix Turn 2: updated executive summary
      _make_text_chunk(
          "Delivered `/output/wire_schedule.csv`: optimized F1 to 500 kcmil with 1.94% voltage drop (<= 3.0%)."
      ),
      # 6. Verifier Round 2: approves with PASS!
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
        "Size feeder F1 in output/wire_schedule.csv with voltage drop <= 3.0% at minimum conductor size.",
        timeout_sec=3600.0,
    )
    harness = serve.DiamondHarness(session, client=fake_client)  # type: ignore[arg-type]
    final_msg = await harness.run()

    assert "1.94%" in final_msg
    csv_text = (tmp_path / "output" / "wire_schedule.csv").read_text(encoding="utf-8")
    assert "500,1.94" in csv_text
    assert "NaN" not in csv_text
    assert len(session.usages) == 6

    # Verify Gemini 4 `extra_content` (`thought_signature`) was preserved in Turn 2!
    turn2_msgs = recorded_requests[1]["messages"]
    assistant_with_tc = [m for m in turn2_msgs if m.get("role") == "assistant" and m.get("tool_calls")][0]
    tc0 = assistant_with_tc["tool_calls"][0]
    assert tc0["extra_content"] == {"google": {"thought_signature": "sig_turn_1"}}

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
      # Turn 1: hits length ceiling purely in internal reasoning (empty text & calls)
      _make_empty_length_chunk(),
      # Turn 2: after automatic step-down to medium effort + modular alert, emits write_file!
      _make_tool_chunk(
          "call_mod_1",
          "write_file",
          {"path": "output/result.csv", "content": "id,val\n1,42.0\n"},
      ),
      # Turn 3: finishes cleanly
      _make_text_chunk("Created output/result.csv."),
      # Verifier Round 1: PASS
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
