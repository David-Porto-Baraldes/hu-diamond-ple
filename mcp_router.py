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

"""Dynamic MCP discovery, lexical-IDF search, and bounded batch execution.

Handles both compact MCP servers (exposed directly as OpenAI function tools)
and enterprise application MCP suites with hundreds of tools (>500 KB schemas)
without exceeding provider tool-count ceilings or inflating prompt tokens.
"""

from __future__ import annotations

import asyncio
import json
import math
import re
from typing import Any

import taskbridge

DIRECT_MCP_MAX_TOOLS = 36
DIRECT_MCP_MAX_CHARS = 36_000
MAX_BATCH_CONCURRENCY = 6
DEFAULT_RESULT_CHARS = 30_000


def clip_middle(text: str, limit: int = DEFAULT_RESULT_CHARS) -> str:
  """Clips the middle of `text` if it exceeds `limit` characters."""
  if len(text) <= limit:
    return text
  head = limit * 2 // 3
  tail = limit - head
  return (
      f"{text[:head]}\n[... {len(text) - limit} characters cut ...]\n"
      f"{text[-tail:]}"
  )


def unique_tool_name(name: str, taken: set[str] | dict[str, Any]) -> str:
  """Normalizes and deduplicates an OpenAI function name within 64 chars."""
  clean = re.sub(r"[^A-Za-z0-9_-]", "_", name).strip("_") or "mcp_tool"
  candidate = clean[:64]
  idx = 1
  while candidate in taken:
    idx += 1
    suffix = f"_{idx}"
    candidate = f"{clean[:64 - len(suffix)]}{suffix}"
  return candidate


def _tokenize(text: str) -> list[str]:
  """Splits snake_case, camelCase, and prose into lowercase alphanumeric tokens."""
  spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
  return [tok for tok in re.split(r"[^a-zA-Z0-9]+", spaced.lower()) if tok]


class MCPServerEndpoint(taskbridge.MCPClient):
  """Streamable HTTP client wrapper for one task container MCP server."""

  def __init__(self, session: taskbridge.Session, spec: dict[str, Any]):
    super().__init__(session, spec["url"], client="hu-diamond-pareto")
    self.name: str = str(spec.get("name") or "mcp")
    self.tools: list[dict[str, Any]] = []

  async def connect_and_discover(self) -> None:
    """Initializes the MCP session and fetches all exposed tool definitions."""
    await self.initialize()
    self.tools = await self.list_tools()

  async def invoke(
      self, raw_tool_name: str, arguments: dict[str, Any], max_chars: int = DEFAULT_RESULT_CHARS
  ) -> str:
    """Calls `raw_tool_name` and formats text, resource, or structured content."""
    result = await self.call_tool(raw_tool_name, arguments)
    parts: list[str] = []
    content = result.get("content") if isinstance(result.get("content"), list) else []
    for item in content:
      if not isinstance(item, dict):
        continue
      kind = item.get("type")
      if kind == "text":
        parts.append(str(item.get("text", "")))
      elif kind == "resource":
        parts.append(json.dumps(item.get("resource"), ensure_ascii=False)[:max_chars])
      elif kind == "resource_link":
        parts.append(json.dumps(item, ensure_ascii=False)[:max_chars])
      else:
        parts.append(f"[{kind or 'unknown'} content omitted]")
    if not parts and result.get("structuredContent") is not None:
      parts.append(json.dumps(result["structuredContent"], ensure_ascii=False))
    text = "\n".join(parts) or "(no content)"
    formatted = f"error: {text}" if result.get("isError") else text
    return clip_middle(formatted, max_chars)


class MCPHub:
  """Manages discovery, IDF search, and safe invocation across all task MCP servers."""

  def __init__(self, session: taskbridge.Session):
    self.session = session
    self.entries: dict[str, tuple[MCPServerEndpoint, dict[str, Any]]] = {}
    self._bare_aliases: dict[str, str | None] = {}
    self._doc_freq: dict[str, int] = {}
    self._tool_tokens: dict[str, tuple[set[str], set[str], set[str]]] = {}
    self.direct_mode: bool = False

  async def start(self) -> str:
    """Connects to all `session.mcp_servers` and returns the system prompt addendum."""
    if not self.session.mcp_servers:
      return ""

    sem = asyncio.Semaphore(4)

    async def _connect_one(spec: dict[str, Any]) -> MCPServerEndpoint | None:
      async with sem:
        server = MCPServerEndpoint(self.session, spec)
        try:
          await server.connect_and_discover()
          return server
        except (taskbridge.TaskError, RuntimeError, ValueError) as exc:
          await self.session.log(f"MCP server {server.name} unavailable: {exc}")
          return None

    connected = await asyncio.gather(
        *(_connect_one(s) for s in self.session.mcp_servers)
    )
    for server in connected:
      if server is None:
        continue
      for tool_spec in server.tools:
        raw_name = str(tool_spec.get("name") or "")
        if not raw_name:
          continue
        full_name = unique_tool_name(f"{server.name}__{raw_name}", self.entries)
        self.entries[full_name] = (server, tool_spec)
        if raw_name not in self._bare_aliases:
          self._bare_aliases[raw_name] = full_name
        else:
          self._bare_aliases[raw_name] = None
        for sep in (".", "/", ":"):
          alias = f"{server.name}{sep}{raw_name}"
          if alias not in self._bare_aliases:
            self._bare_aliases[alias] = full_name
      await self.session.log(
          f"MCP server {server.name}: discovered {len(server.tools)} tools"
      )

    if not self.entries:
      return ""

    self._build_search_index()
    direct_defs = self._build_direct_definitions()
    if (
        len(direct_defs) <= DIRECT_MCP_MAX_TOOLS
        and len(json.dumps(direct_defs)) <= DIRECT_MCP_MAX_CHARS
    ):
      self.direct_mode = True
      names = ", ".join(self.entries.keys())
      return (
          "\n\n## Task MCP Application Tools (Direct Functions)\n"
          f"The task exposes {len(self.entries)} live MCP tools directly as "
          f"callable functions ({names}). You may also call `mcp_call` or "
          "`mcp_batch`."
      )

    self.direct_mode = False
    return self._render_grouped_catalog()

  def _build_search_index(self) -> None:
    """Indexes tool names, parameter names, and descriptions with IDF weights."""
    self._doc_freq.clear()
    self._tool_tokens.clear()
    for name, (_, spec) in self.entries.items():
      name_toks = set(_tokenize(name))
      schema = spec.get("inputSchema") or {}
      props = schema.get("properties") if isinstance(schema, dict) else None
      param_toks = set(_tokenize(" ".join(props.keys()))) if isinstance(props, dict) else set()
      desc_toks = set(_tokenize(str(spec.get("description") or "")))
      all_toks = name_toks | param_toks | desc_toks
      for tok in all_toks:
        self._doc_freq[tok] = self._doc_freq.get(tok, 0) + 1
      self._tool_tokens[name] = (name_toks, param_toks, desc_toks)

  def _build_direct_definitions(self) -> list[dict[str, Any]]:
    """Builds OpenAI function specifications for every discovered MCP tool."""
    defs: list[dict[str, Any]] = []
    for name, (_, spec) in self.entries.items():
      raw_schema = spec.get("inputSchema")
      params = (
          {k: v for k, v in raw_schema.items() if k != "$schema"}
          if isinstance(raw_schema, dict) and raw_schema
          else {"type": "object", "properties": {}}
      )
      if "type" not in params:
        params = {"type": "object", "properties": {}, **params}
      defs.append({
          "type": "function",
          "function": {
              "name": name,
              "description": (str(spec.get("description") or spec.get("name") or name))[:1024],
              "parameters": params,
          },
      })
    return defs

  def _render_grouped_catalog(self) -> str:
    """Renders a compact server-and-prefix grouped catalog for large MCP suites."""
    by_server: dict[str, dict[str, list[str]]] = {}
    for name, (server, spec) in self.entries.items():
      raw_name = str(spec.get("name") or name)
      prefix = raw_name.split("_", 1)[0] if "_" in raw_name else "general"
      by_server.setdefault(server.name, {}).setdefault(prefix, []).append(name)

    lines = [
        "\n\n## Task MCP Application Servers (Catalog Mode)",
        (
            f"The task provides {len(self.entries)} MCP tools across "
            f"{len(by_server)} server(s). Many project deliverables, emails, "
            "spreadsheets, tickets, or records live inside these MCP apps!"
        ),
        (
            "- Call `mcp_find(query=...)` to inspect exact JSON parameter "
            "schemas before calling unfamiliar tools."
        ),
        (
            "- Call `mcp_call(tool=..., arguments={...})` for one tool, or "
            "`mcp_batch(calls=[...])` to run up to 6 independent MCP reads/calls "
            "concurrently in a single turn."
        ),
        "Available tools by server and group:",
    ]
    for srv_name, groups in by_server.items():
      lines.append(f"### Server `{srv_name}`")
      for grp, names in sorted(groups.items()):
        lines.append(f"- **{grp}** ({len(names)}): {', '.join(names)}")
    text = "\n".join(lines)
    return clip_middle(text, 16_000)

  def openai_tools(self, read_only: bool = False) -> list[dict[str, Any]]:
    """Returns OpenAI function definitions to append to the agent's tool list.

    Args:
      read_only: If True (used by the fresh-context Verifier), exposes only
        `mcp_find` and `mcp_call` with read-only guidance rather than full direct
        mutating lists when in catalog mode.
    """
    if not self.entries:
      return []
    meta_tools = [
        {
            "type": "function",
            "function": {
                "name": "mcp_find",
                "description": (
                    "Search the task's MCP tools by keyword or tool name and "
                    "return their descriptions and full JSON parameter schemas."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Keywords or exact tool name to inspect.",
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Max matching schemas to return (default 10).",
                        },
                    },
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "mcp_call",
                "description": (
                    "Invoke a task MCP tool by its listed `<server>__<tool>` "
                    "name (or bare `<tool>` name if unambiguous)."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "tool": {"type": "string"},
                        "arguments": {"type": "object"},
                    },
                    "required": ["tool", "arguments"],
                },
            },
        },
    ]
    if not read_only:
      meta_tools.append({
          "type": "function",
          "function": {
              "name": "mcp_batch",
              "description": (
                  "Execute up to 6 task MCP tool calls concurrently in a single "
                  "turn. Ideal for reading multiple records, messages, sheets, "
                  "or tables without spending extra turns."
              ),
              "parameters": {
                  "type": "object",
                  "properties": {
                      "calls": {
                          "type": "array",
                          "items": {
                              "type": "object",
                              "properties": {
                                  "tool": {"type": "string"},
                                  "arguments": {"type": "object"},
                              },
                              "required": ["tool", "arguments"],
                          },
                      }
                  },
                  "required": ["calls"],
              },
          },
      })
    if self.direct_mode and not read_only:
      return self._build_direct_definitions() + meta_tools[1:]
    return meta_tools

  def resolve_name(self, name: str) -> str | None:
    """Resolves `<server>__<tool>`, `<server>.<tool>`, or unique `<tool>`."""
    cleaned = name.strip()
    if cleaned in self.entries:
      return cleaned
    normalized = re.sub(r"[^A-Za-z0-9_-]", "_", cleaned)
    if normalized in self.entries:
      return normalized
    alias = self._bare_aliases.get(cleaned) or self._bare_aliases.get(normalized)
    if alias:
      return alias
    lower_map = {k.lower(): k for k in self.entries}
    return lower_map.get(cleaned.lower()) or lower_map.get(normalized.lower())

  def find(self, query: str, limit: int = 10, max_chars: int = DEFAULT_RESULT_CHARS) -> str:
    """Finds matching MCP tools using IDF-weighted lexical scoring."""
    if not self.entries:
      return "No MCP servers are configured for this task."
    cap = max(1, min(int(limit or 10), 25))
    q_clean = query.strip().lower()
    q_tokens = _tokenize(q_clean)
    n_docs = max(1, len(self.entries))

    def _score(name: str) -> float:
      resolved = self.resolve_name(q_clean)
      if resolved == name:
        return 1e6
      _, spec = self.entries[name]
      raw_name = str(spec.get("name") or "").lower()
      score = 0.0
      if q_clean and (q_clean in name.lower() or q_clean in raw_name):
        score += 50.0
      name_toks, param_toks, desc_toks = self._tool_tokens.get(
          name, (set(), set(), set())
      )
      for tok in q_tokens:
        idf = math.log(1.0 + n_docs / (1.0 + self._doc_freq.get(tok, 0)))
        if tok in name_toks:
          score += 6.0 * idf
        elif any(tok in nt for nt in name_toks):
          score += 3.0 * idf
        if tok in param_toks:
          score += 2.5 * idf
        if tok in desc_toks:
          score += 1.2 * idf
      return score

    ranked = sorted(self.entries.keys(), key=_score, reverse=True)
    if q_tokens or q_clean:
      ranked = [k for k in ranked if _score(k) > 0][:cap]
    else:
      ranked = ranked[:cap]

    if not ranked:
      sample = ", ".join(list(self.entries.keys())[:25])
      return (
          f"No MCP tool matched {query!r}. Sample available tools: {sample}"
      )

    blocks: list[str] = []
    for name in ranked:
      _, spec = self.entries[name]
      desc = str(spec.get("description") or "(no description)")[:600]
      schema = json.dumps(spec.get("inputSchema") or {}, ensure_ascii=False)
      blocks.append(f"### {name}\nDescription: {desc}\nParameters: {schema}")
    while len(blocks) > 1 and len("\n\n".join(blocks)) > max_chars:
      blocks.pop()
    return "\n\n".join(blocks)

  async def call(self, name: str, arguments: Any) -> str:
    """Invokes a single resolved MCP tool safely."""
    resolved = self.resolve_name(str(name or ""))
    if not resolved:
      return (
          f"error: unknown MCP tool {name!r}. Call `mcp_find` to check exact "
          "tool names."
      )
    if isinstance(arguments, str):
      try:
        arguments = json.loads(arguments or "{}")
      except ValueError as exc:
        return f"error: invalid JSON arguments for {resolved}: {exc}"
    if arguments is None:
      arguments = {}
    if not isinstance(arguments, dict):
      return f"error: arguments for {resolved} must be a JSON object"
    server, spec = self.entries[resolved]
    return await server.invoke(str(spec["name"]), arguments)

  async def batch(self, calls: Any) -> str:
    """Executes up to `MAX_BATCH_CONCURRENCY` MCP calls concurrently."""
    if not isinstance(calls, list) or not calls:
      return "error: `calls` must be a non-empty list of {tool, arguments} objects"
    sliced = calls[:MAX_BATCH_CONCURRENCY]
    extra_note = (
        f"\n[Note: truncated batch from {len(calls)} to first "
        f"{MAX_BATCH_CONCURRENCY} calls; send remaining calls next turn.]"
        if len(calls) > MAX_BATCH_CONCURRENCY
        else ""
    )
    sem = asyncio.Semaphore(MAX_BATCH_CONCURRENCY)

    async def _one(idx: int, item: Any) -> str:
      if not isinstance(item, dict):
        return f"[{idx + 1}] error: batch item must be an object"
      t_name = str(item.get("tool") or "")
      t_args = item.get("arguments") if "arguments" in item else {}
      async with sem:
        out = await self.call(t_name, t_args)
      return f"[{idx + 1}] {t_name}:\n{clip_middle(out, 8_000)}"

    outputs = await asyncio.gather(*(_one(i, c) for i, c in enumerate(sliced)))
    return clip_middle("\n\n".join(outputs) + extra_note, DEFAULT_RESULT_CHARS)
