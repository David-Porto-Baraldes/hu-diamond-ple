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

"""Zero-footprint workspace reconnaissance and deliverable telemetry inspector.

All checks execute strictly in memory via `python3 -c` inside the task container
and NEVER create, modify, or delete any file on disk. This guarantees zero
pollution of deliverable folders or smoke-test workspaces.
"""

from __future__ import annotations

import base64
import json
import posixpath
from typing import Any

import taskbridge

EXCEL_ERROR_TOKENS = (
    "#REF!",
    "#DIV/0!",
    "#VALUE!",
    "#NAME?",
    "#N/A",
    "#NUM!",
    "#NULL!",
)

_RECON_SCRIPT = r"""
import importlib.util, json, os, shutil

workdir = os.getcwd()
roots = [workdir]
for extra in ("/app", "/filesystem"):
    if os.path.isdir(extra) and all(os.path.realpath(extra) != os.path.realpath(r) for r in roots):
        roots.append(extra)

SKIP_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv", ".pytest_cache",
    ".mypy_cache", ".cache", "site-packages", "dist-packages", ".apps_data",
}

entries = []
for root in roots:
    base_depth = root.rstrip("/").count("/")
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath.rstrip("/").count("/") - base_depth
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in SKIP_DIRS and not d.startswith(".plebench")
        )
        if depth >= 4:
            dirnames[:] = []
        for fn in sorted(filenames):
            if fn.startswith("."):
                continue
            full = os.path.join(dirpath, fn)
            try:
                st = os.lstat(full)
                entries.append({"path": full, "bytes": st.st_size})
            except OSError:
                continue
            if len(entries) >= 140:
                break
        if len(entries) >= 140:
            break
    if len(entries) >= 140:
        break

CANDIDATE_LIBS = (
    "numpy", "scipy", "sympy", "pandas", "openpyxl", "docx", "pptx",
    "reportlab", "pypdf", "fitz", "pdfplumber", "ifcopenshell", "ezdxf",
    "shapely", "networkx", "cvxpy", "pulp", "matplotlib",
)
installed = [pkg for pkg in CANDIDATE_LIBS if importlib.util.find_spec(pkg) is not None]

usage = shutil.disk_usage(workdir)
print(json.dumps({
    "workdir": workdir,
    "free_disk_mb": usage.free // (1024 * 1024),
    "installed_libs": installed,
    "files": entries,
    "files_capped": len(entries) >= 140,
}))
"""

_INSPECT_SCRIPT = r"""
import ast, base64, csv, hashlib, io, json, math, os, sys, xml.etree.ElementTree as ET, zipfile

EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!")
BAD_FLOATS = {"nan", "inf", "-inf", "infinity", "-infinity"}

def check_csv_bytes(raw: bytes, label: str) -> dict:
    text = raw.decode("utf-8", "replace")
    reader = csv.reader(io.StringIO(text))
    rows = []
    for i, r in enumerate(reader):
        if i < 5000:
            rows.append(r)
    if not rows:
        return {"format": "csv", "rows": 0, "warnings": [f"{label}: CSV is empty"]}
    widths = {len(r) for r in rows}
    warnings = []
    if len(widths) > 1:
        warnings.append(f"{label}: inconsistent CSV column widths {sorted(widths)[:5]}")
    bad_cells = []
    for r_idx, row in enumerate(rows[:2000], 1):
        for c_idx, val in enumerate(row, 1):
            s = val.strip()
            if s.lower() in BAD_FLOATS or any(err in s for err in EXCEL_ERRORS):
                bad_cells.append(f"R{r_idx}C{c_idx}={s!r}")
                if len(bad_cells) >= 8:
                    break
        if len(bad_cells) >= 8:
            break
    if bad_cells:
        warnings.append(f"{label}: suspicious numeric/error tokens {bad_cells}")
    return {
        "format": "csv",
        "rows": len(rows),
        "header": rows[0][:25],
        "warnings": warnings,
    }

def check_json_bytes(raw: bytes, label: str) -> dict:
    warnings = []
    def _bad_const(c):
        warnings.append(f"{label}: non-standard JSON constant {c!r}")
        return c
    try:
        data = json.loads(raw.decode("utf-8"), parse_constant=_bad_const)
    except Exception as exc:
        return {"format": "json", "valid": False, "warnings": [f"{label}: invalid JSON ({exc})"]}
    summary = type(data).__name__
    if isinstance(data, dict):
        summary = f"dict(keys={list(data.keys())[:20]})"
    elif isinstance(data, list):
        summary = f"list(len={len(data)})"
    return {"format": "json", "valid": not warnings, "summary": summary, "warnings": warnings}

def check_xlsx_path(path: str) -> dict:
    warnings = []
    try:
        import openpyxl
        wb_f = openpyxl.load_workbook(path, data_only=False, read_only=True)
        sheets = []
        formulas = 0
        bad_cells = []
        for name in wb_f.sheetnames[:20]:
            ws = wb_f[name]
            r_count = 0
            for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
                r_count += 1
                if r_idx <= 1000:
                    for c_idx, val in enumerate(row, 1):
                        if isinstance(val, str):
                            if val.startswith("="):
                                formulas += 1
                            if any(err in val for err in EXCEL_ERRORS) or val.strip().lower() in BAD_FLOATS:
                                bad_cells.append(f"{name}!R{r_idx}C{c_idx}={val!r}")
                        elif isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
                            bad_cells.append(f"{name}!R{r_idx}C{c_idx}={val}")
            sheets.append({"sheet": name, "rows": r_count})
        wb_f.close()
        if bad_cells:
            warnings.append(f"{path}: Excel error/NaN cells {bad_cells[:8]}")
        return {"format": "xlsx", "sheets": sheets, "formulas": formulas, "warnings": warnings}
    except ImportError:
        pass
    except Exception as exc:
        return {"format": "xlsx", "warnings": [f"{path}: openpyxl failed ({exc})"]}

    try:
        with zipfile.ZipFile(path, "r") as zf:
            bad = zf.testzip()
            if bad:
                warnings.append(f"{path}: corrupted zip entry {bad}")
            sheet_files = [n for n in zf.namelist() if n.startswith("xl/worksheets/") and n.endswith(".xml")]
            for sf in sheet_files[:20]:
                xml_text = zf.read(sf).decode("utf-8", "replace")
                for err in EXCEL_ERRORS:
                    if err in xml_text:
                        warnings.append(f"{path} ({sf}): contains Excel error {err}")
            return {"format": "xlsx", "sheet_xml_count": len(sheet_files), "warnings": warnings}
    except Exception as exc:
        return {"format": "xlsx", "warnings": [f"{path}: invalid xlsx zip ({exc})"]}

def inspect_one(path: str) -> dict:
    info = {"path": path, "exists": False, "warnings": []}
    if not os.path.lexists(path):
        info["warnings"].append(f"{path}: DOES NOT EXIST")
        return info
    st = os.lstat(path)
    if os.path.islink(path):
        info["exists"] = True
        info["is_symlink"] = True
        info["warnings"].append(f"{path}: is a SYMLINK (graders reject symlinks and score 0!)")
        return info
    if os.path.isdir(path):
        files = []
        for dp, dns, fns in os.walk(path):
            dns[:] = [d for d in dns if d not in {".git", "__pycache__"}]
            for fn in sorted(fns):
                fp = os.path.join(dp, fn)
                try:
                    files.append({"path": fp, "bytes": os.path.getsize(fp)})
                except OSError:
                    pass
        info.update({"exists": True, "type": "directory", "file_count": len(files), "sample": files[:30]})
        if not files:
            info["warnings"].append(f"{path}: directory is EMPTY")
        return info

    size = st.st_size
    info.update({"exists": True, "type": "file", "bytes": size})
    if size == 0:
        info["warnings"].append(f"{path}: file is 0 BYTES (empty)")
        return info
    if size > 95 * 1024 * 1024:
        info["warnings"].append(f"{path}: exceeds 95 MiB artifact limit ({size} bytes)")

    h = hashlib.sha256()
    head = b""
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            if len(head) < 65536:
                head += chunk[:65536 - len(head)]
            h.update(chunk)
    info["sha256_12"] = h.hexdigest()[:12]
    low = path.lower()

    if low.endswith(".zip"):
        try:
            with zipfile.ZipFile(path, "r") as zf:
                bad = zf.testzip()
                if bad:
                    info["warnings"].append(f"{path}: corrupted CRC on {bad}")
                members = []
                zero_members = []
                junk_members = []
                inner_warnings = []
                for zi in zf.infolist():
                    if zi.is_dir():
                        continue
                    members.append({"name": zi.filename, "bytes": zi.file_size})
                    if zi.file_size == 0:
                        zero_members.append(zi.filename)
                    if "__MACOSX" in zi.filename or zi.filename.endswith(".DS_Store"):
                        junk_members.append(zi.filename)
                    if zi.file_size <= 5 * 1024 * 1024:
                        zlow = zi.filename.lower()
                        if zlow.endswith(".csv"):
                            inner_warnings.extend(check_csv_bytes(zf.read(zi.filename), f"{path}:{zi.filename}")["warnings"])
                        elif zlow.endswith(".json"):
                            inner_warnings.extend(check_json_bytes(zf.read(zi.filename), f"{path}:{zi.filename}")["warnings"])
                        elif zlow.endswith(".py"):
                            try:
                                ast.parse(zf.read(zi.filename).decode("utf-8"), filename=zi.filename)
                            except SyntaxError as exc:
                                inner_warnings.append(f"{path}:{zi.filename}: Python SyntaxError ({exc})")
                info["zip_member_count"] = len(members)
                info["zip_members"] = members[:40]
                if not members:
                    info["warnings"].append(f"{path}: ZIP archive has 0 files")
                if zero_members:
                    info["warnings"].append(f"{path}: 0-byte zip members {zero_members[:8]}")
                if junk_members:
                    info["warnings"].append(f"{path}: OS junk members inside zip {junk_members[:5]}")
                info["warnings"].extend(inner_warnings[:12])
        except Exception as exc:
            info["warnings"].append(f"{path}: invalid ZIP archive ({exc})")
    elif low.endswith((".csv", ".tsv")) and size <= 20 * 1024 * 1024:
        with open(path, "rb") as fh:
            sub = check_csv_bytes(fh.read(), path)
        info["warnings"].extend(sub.pop("warnings", []))
        info.update(sub)
    elif low.endswith(".json") and size <= 20 * 1024 * 1024:
        with open(path, "rb") as fh:
            sub = check_json_bytes(fh.read(), path)
        info["warnings"].extend(sub.pop("warnings", []))
        info.update(sub)
    elif low.endswith(".xlsx"):
        sub = check_xlsx_path(path)
        info["warnings"].extend(sub.pop("warnings", []))
        info.update(sub)
    elif low.endswith(".py") and size <= 10 * 1024 * 1024:
        with open(path, "rb") as fh:
            src = fh.read().decode("utf-8", "replace")
        try:
            tree = ast.parse(src, filename=path)
            defs = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
            info["python_ast_ok"] = True
            info["top_level_defs"] = defs[:25]
            if "NotImplementedError" in src:
                info["warnings"].append(f"{path}: contains NotImplementedError")
        except SyntaxError as exc:
            info["python_ast_ok"] = False
            info["warnings"].append(f"{path}: Python SyntaxError at line {exc.lineno}: {exc.msg}")
    elif low.endswith(".pdf"):
        if not head.startswith(b"%PDF-"):
            info["warnings"].append(f"{path}: missing %PDF- header (not a valid binary PDF!)")
        else:
            info["pdf_header_ok"] = True
    elif low.endswith((".docx", ".pptx")):
        if not head.startswith(b"PK\x03\x04"):
            info["warnings"].append(f"{path}: missing OOXML PK zip header (not a valid Office binary!)")
        else:
            info["ooxml_header_ok"] = True
    elif low.endswith(".ifc"):
        with open(path, "rb") as fh:
            fh.seek(max(0, size - 4096))
            tail = fh.read()
        if b"ISO-10303-21" not in head or b"END-ISO-10303-21" not in tail:
            info["warnings"].append(f"{path}: incomplete STEP/IFC header or END-ISO-10303-21 trailer")
        else:
            info["ifc_step_ok"] = True
    return info

targets = json.loads(base64.b64decode(sys.argv[1]).decode("utf-8"))
results = [inspect_one(p) for p in targets]
all_warnings = [w for r in results for w in r.get("warnings", [])]
print(json.dumps({"results": results, "warning_count": len(all_warnings), "warnings": all_warnings}))
"""


def _encode_script_command(script: str, payload: Any = None) -> str:
  """Builds an in-memory `python3 -c` shell command creating zero files."""
  script_b64 = base64.b64encode(script.encode("utf-8")).decode("ascii")
  if payload is None:
    return (
        "python3 -c "
        f"\"import base64; exec(base64.b64decode('{script_b64}').decode('utf-8'))\""
    )
  arg_b64 = base64.b64encode(
      json.dumps(payload, ensure_ascii=False).encode("utf-8")
  ).decode("ascii")
  return (
      "python3 -c "
      f"\"import base64; exec(base64.b64decode('{script_b64}').decode('utf-8'))\" "
      f"'{arg_b64}'"
  )


async def run_workspace_recon(session: taskbridge.Session) -> dict[str, Any]:
  """Runs a fast, zero-footprint read-only workspace and library inventory."""
  try:
    res = await session.exec(_encode_script_command(_RECON_SCRIPT), timeout_sec=15)
    if res.get("exit_code") == 0 and res.get("output"):
      lines = [ln.strip() for ln in str(res["output"]).splitlines() if ln.strip()]
      if lines:
        parsed = json.loads(lines[-1])
        if isinstance(parsed, dict):
          return parsed
  except (taskbridge.TaskError, ValueError, KeyError):
    pass
  return {"workdir": session.workdir, "installed_libs": [], "files": []}


def format_recon_for_prompt(recon: dict[str, Any]) -> str:
  """Formats the initial workspace reconnaissance into a concise prompt section."""
  files = recon.get("files") if isinstance(recon.get("files"), list) else []
  libs = recon.get("installed_libs") if isinstance(recon.get("installed_libs"), list) else []
  free_mb = recon.get("free_disk_mb")
  parts = ["\n\n## Initial Container Snapshot (Auto-Discovered)"]
  if free_mb is not None:
    parts.append(f"- Free disk space: `{free_mb} MiB`")
  if libs:
    parts.append(f"- Pre-installed Python engineering libraries: `{', '.join(libs)}`")
  if not files:
    parts.append("- Initial workspace files: `(empty directory)`")
  else:
    cap_note = " (first 140 shown)" if recon.get("files_capped") else ""
    parts.append(f"- Initial workspace files ({len(files)}{cap_note}):")
    for item in files[:100]:
      if isinstance(item, dict):
        parts.append(f"  - `{item.get('path')}` ({item.get('bytes', 0)} bytes)")
    if len(files) > 100:
      parts.append(f"  - ... plus {len(files) - 100} more files (use `bash` to list)")
  return "\n".join(parts)


async def inspect_deliverable_paths(
    session: taskbridge.Session, paths: list[str]
) -> dict[str, Any]:
  """Inspects deliverable paths inside the container without writing any file."""
  resolved: list[str] = []
  seen: set[str] = set()
  for raw in paths:
    if not isinstance(raw, str) or not raw.strip():
      continue
    norm = (
         posixpath.normpath(raw.strip())
        if raw.strip().startswith("/")
        else posixpath.normpath(posixpath.join(session.workdir, raw.strip()))
    )
    if norm not in seen:
      seen.add(norm)
      resolved.append(norm)
  if not resolved:
    return {"results": [], "warning_count": 0, "warnings": []}

  cmd = _encode_script_command(_INSPECT_SCRIPT, resolved[:40])
  try:
    res = await session.exec(cmd, timeout_sec=45)
    if res.get("exit_code") == 0 and res.get("output"):
      lines = [ln.strip() for ln in str(res["output"]).splitlines() if ln.strip()]
      if lines:
        parsed = json.loads(lines[-1])
        if isinstance(parsed, dict):
          return parsed
    return {
        "results": [],
        "warning_count": 1,
        "warnings": [f"inspector exec exited {res.get('exit_code')}: {str(res.get('output'))[:400]}"],
    }
  except (taskbridge.TaskError, ValueError) as exc:
    return {
        "results": [],
        "warning_count": 1,
        "warnings": [f"inspector failed: {exc}"],
    }
