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

"""Zero-footprint workspace reconnaissance, 3D IFC/DXF telemetry, and stdlib PNG vision.

All container checks execute strictly in memory via `python3 -c` inside the task
container and NEVER create, modify, or delete any deliverable or workspace file.
Also provides pure-stdlib PNG header/filter parsing, lossless sub-region cropping,
nearest-neighbor magnification, and in-memory PDF-to-PNG rendering via `pymupdf`
(`fitz`) so the harness can visually inspect drawing sheets without PIL/Pillow.
"""

from __future__ import annotations

import base64
import json
import posixpath
import struct
import zlib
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

IMAGE_MIME_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}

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
seen_real = set()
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
                rp = os.path.realpath(full)
                if rp in seen_real:
                    continue
                seen_real.add(rp)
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
    "reportlab", "pypdf", "pymupdf", "fitz", "pdfplumber", "ifcopenshell",
    "ezdxf", "shapely", "networkx", "cvxpy", "pulp", "matplotlib", "PIL",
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

_RENDER_PDF_SCRIPT = r"""
import base64, json, sys

req = json.loads(base64.b64decode(sys.argv[1]).decode("utf-8"))
path = req["path"]
page_idx = max(0, int(req.get("page", 1)) - 1)
dpi = max(72, min(300, int(req.get("dpi", 160))))
crop = req.get("crop_box")

try:
    import pymupdf as fitz
except ImportError:
    import fitz

doc = fitz.open(path)
if page_idx >= len(doc):
    print(json.dumps({"ok": False, "error": f"PDF has {len(doc)} page(s); requested page {page_idx + 1}"}))
    sys.exit(0)

pg = doc[page_idx]
rect = pg.rect
scale = dpi / 72.0
clip = None
if isinstance(crop, list) and len(crop) == 4:
    # Accept either normalized [0..1] fractions or pixel coordinates at target DPI
    x1, y1, x2, y2 = [float(v) for v in crop]
    full_w = rect.width * scale
    full_h = rect.height * scale
    if max(abs(x1), abs(y1), abs(x2), abs(y2)) <= 1.05 and x2 <= 1.05 and y2 <= 1.05:
        clip = fitz.Rect(
            rect.x0 + x1 * rect.width,
            rect.y0 + y1 * rect.height,
            rect.x0 + x2 * rect.width,
            rect.y0 + y2 * rect.height,
        )
    else:
        clip = fitz.Rect(
            rect.x0 + (x1 / scale),
            rect.y0 + (y1 / scale),
            rect.x0 + (x2 / scale),
            rect.y0 + (y2 / scale),
        )
    # Boost zoom when clipping a sub-region so fine text/callouts are razor-sharp
    scale = min(4.2, scale * 1.6)

mat = fitz.Matrix(scale, scale)
pix = pg.get_pixmap(matrix=mat, clip=clip, alpha=False)
png_bytes = pix.tobytes("png")
print(json.dumps({
    "ok": True,
    "page_count": len(doc),
    "page": page_idx + 1,
    "full_px": [int(round(rect.width * (dpi / 72.0))), int(round(rect.height * (dpi / 72.0)))],
    "width": pix.width,
    "height": pix.height,
    "png_b64": base64.b64encode(png_bytes).decode("ascii"),
}))
"""

_INSPECT_SCRIPT = r"""
import ast, base64, collections, csv, hashlib, io, json, math, os, re, subprocess, sys, tempfile, time, xml.etree.ElementTree as ET, zipfile

EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!")
BAD_FLOATS = {"nan", "inf", "-inf", "infinity", "-infinity"}

def check_register_rows(rows: list[list[str]], label: str) -> dict:
    if len(rows) < 2:
        return {}
    header = [str(c).strip().lower() for c in rows[0]]
    if "clause" not in header or "document" not in header:
        return {}
    doc_idx = header.index("document")
    clause_idx = header.index("clause")
    val_idx = header.index("value") if "value" in header else -1
    warnings = []
    multi_doc = 0
    over_clauses = 0
    over_nums = 0
    superseded_hits = 0
    for r_i, r in enumerate(rows[1:401], 2):
        doc_val = str(r[doc_idx] if doc_idx < len(r) else "").strip()
        cl_val = str(r[clause_idx] if clause_idx < len(r) else "").strip()
        v_val = str(r[val_idx] if (val_idx >= 0 and val_idx < len(r)) else "").strip()
        if ";" in doc_val or " and " in doc_val.lower():
            multi_doc += 1
        if cl_val.count(",") + cl_val.count(";") >= 3:
            over_clauses += 1
        if any(tok in doc_val.lower() for tok in ("superseded", "withdrawn", "cancelled", "canceled")):
            superseded_hits += 1
        # Check number count in value+clause cells for compact 4-col registers
        if len(header) <= 5:
            nums = re.findall(r"(?<![A-Za-z])[-+]?\d+(?:,\d{3})*(?:\.\d+)?", f"{cl_val} {v_val}")
            if len(nums) > 8:
                over_nums += 1
    if superseded_hits:
        warnings.append(f"{label}: {superseded_hits} register row(s) mention superseded/withdrawn/cancelled documents!")
    if multi_doc:
        warnings.append(f"{label}: {multi_doc} register row(s) appear to cite multiple documents (keep <=1 document per row)")
    if over_clauses:
        warnings.append(f"{label}: {over_clauses} register row(s) cite >3 clauses in a single row (split into atomic rows)")
    if over_nums:
        warnings.append(f"{label}: {over_nums} register row(s) contain >8 numbers in clause+value (split rows so <=8 numbers per row!)")
    return {"register_rows": len(rows) - 1, "register_warnings": warnings}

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
    reg = check_register_rows(rows, label)
    warnings.extend(reg.get("register_warnings", []))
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

def check_xlsx_stream_or_path(source, label: str) -> dict:
    warnings = []
    try:
        import openpyxl
        wb_f = openpyxl.load_workbook(source, data_only=False, read_only=True)
        sheets = []
        formulas = 0
        bad_cells = []
        for name in wb_f.sheetnames[:20]:
            ws = wb_f[name]
            r_count = 0
            reg_rows = []
            is_reg = "register" in name.lower() or "constraint" in label.lower()
            for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
                r_count += 1
                if is_reg and r_idx <= 405:
                    reg_rows.append(["" if v is None else str(v) for v in row])
                if r_idx <= 1000:
                    for c_idx, val in enumerate(row, 1):
                        if isinstance(val, str):
                            if val.startswith("="):
                                formulas += 1
                            if any(err in val for err in EXCEL_ERRORS) or val.strip().lower() in BAD_FLOATS:
                                bad_cells.append(f"{name}!R{r_idx}C{c_idx}={val!r}")
                        elif isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
                            bad_cells.append(f"{name}!R{r_idx}C{c_idx}={val}")
            if reg_rows:
                reg_info = check_register_rows(reg_rows, f"{label}:{name}")
                warnings.extend(reg_info.get("register_warnings", []))
            sheets.append({"sheet": name, "rows": r_count})
        wb_f.close()
        if bad_cells:
            warnings.append(f"{label}: Excel error/NaN cells {bad_cells[:8]}")
        return {"format": "xlsx", "sheets": sheets, "formulas": formulas, "warnings": warnings}
    except ImportError:
        pass
    except Exception as exc:
        return {"format": "xlsx", "warnings": [f"{label}: openpyxl failed ({exc})"]}

    try:
        with zipfile.ZipFile(source, "r") as zf:
            bad = zf.testzip()
            if bad:
                warnings.append(f"{label}: corrupted zip entry {bad}")
            sheet_files = [n for n in zf.namelist() if n.startswith("xl/worksheets/") and n.endswith(".xml")]
            for sf in sheet_files[:20]:
                xml_text = zf.read(sf).decode("utf-8", "replace")
                for err in EXCEL_ERRORS:
                    if err in xml_text:
                        warnings.append(f"{label} ({sf}): contains Excel error {err}")
            return {"format": "xlsx", "sheet_xml_count": len(sheet_files), "warnings": warnings}
    except Exception as exc:
        return {"format": "xlsx", "warnings": [f"{label}: invalid xlsx zip ({exc})"]}

def check_dxf_stream_or_path(path_or_bytes, label: str) -> dict:
    warnings = []
    try:
        import ezdxf
        if isinstance(path_or_bytes, (bytes, bytearray)):
            text = path_or_bytes.decode("utf-8", "replace")
            doc = ezdxf.read(io.StringIO(text))
        else:
            doc = ezdxf.readfile(path_or_bytes)
        msp = doc.modelspace()
        by_layer = collections.Counter()
        by_type = collections.Counter()
        for e in msp:
            by_type[e.dxftype()] += 1
            by_layer[getattr(e.dxf, "layer", "0")] += 1
        if sum(by_type.values()) == 0:
            warnings.append(f"{label}: DXF modelspace has 0 entities!")
        return {
            "format": "dxf",
            "dxfversion": doc.dxfversion,
            "entity_count": sum(by_type.values()),
            "entities_by_type": dict(by_type.most_common(15)),
            "entities_by_layer": dict(by_layer.most_common(20)),
            "warnings": warnings,
        }
    except ImportError:
        return {"format": "dxf", "warnings": []}
    except Exception as exc:
        return {"format": "dxf", "warnings": [f"{label}: ezdxf failed to parse DXF ({exc})"]}

def check_ifc_file(path: str, label: str) -> dict:
    warnings = []
    out = {"format": "ifc"}
    try:
        import ifcopenshell
    except ImportError:
        return {"format": "ifc", "warnings": []}

    try:
        model = ifcopenshell.open(path)
        out["schema"] = model.schema
        by_class = collections.Counter(e.is_a() for e in model.by_type("IfcProduct"))
        out["product_counts"] = dict(by_class.most_common(25))
    except Exception as exc:
        return {"format": "ifc", "warnings": [f"{label}: ifcopenshell.open failed ({exc})"]}

    # 1. Schema + EXPRESS rules validation if available
    try:
        import ifcopenshell.validate
        vlog = ifcopenshell.validate.json_logger()
        ifcopenshell.validate.validate(model, vlog, express_rules=True)
        stmts = list(getattr(vlog, "statements", []) or [])
        out["express_issue_count"] = len(stmts)
        if stmts:
            sample = [str(s)[:220] for s in stmts[:5]]
            warnings.append(f"{label}: {len(stmts)} IFC4/EXPRESS validation issue(s): {sample}")
    except Exception:
        pass

    # 2. Check 2D profile coordinates rule on parameterized profiles
    try:
        bad_prof = 0
        for pdef in model.by_type("IfcParameterizedProfileDef"):
            pos = getattr(pdef, "Position", None)
            loc = getattr(pos, "Location", None) if pos else None
            coords = getattr(loc, "Coordinates", None) if loc else None
            if coords is not None and len(coords) != 2:
                bad_prof += 1
        if bad_prof:
            warnings.append(f"{label}: {bad_prof} IfcParameterizedProfileDef entities use 3D instead of 2D Coordinates!")
    except Exception:
        pass

    # 3. Spatial Containment, Proxy PredefinedType & All-Pairs 3D World AABB Clash Telemetry
    try:
        spaces = list(model.by_type("IfcSpace"))
        if spaces:
            contained_in_space = set()
            for rel in model.by_type("IfcRelContainedInSpatialStructure"):
                rs = getattr(rel, "RelatingStructure", None)
                if rs is not None and rs.is_a("IfcSpace"):
                    for el in (getattr(rel, "RelatedElements", None) or []):
                        contained_in_space.add(el.id())
            non_spatial = [
                p for p in model.by_type("IfcProduct")
                if not p.is_a("IfcSpatialStructureElement") and not p.is_a("IfcOpeningElement")
            ]
            if non_spatial and len(contained_in_space) == 0:
                warnings.append(
                    f"{label}: model defines {len(spaces)} IfcSpace(s) (PredefinedType={[getattr(s, 'PredefinedType', None) for s in spaces[:3]]}) "
                    f"but 0/{len(non_spatial)} physical IfcProduct elements are assigned to IfcSpace via IfcRelContainedInSpatialStructure!"
                )
            for s in spaces:
                if not getattr(s, "PredefinedType", None):
                    warnings.append(f"{label}: IfcSpace('{getattr(s, 'Name', '')}') has PredefinedType=None (check if INTERNAL/SPACE is expected)")
        bad_proxy_pt = []
        for prx in model.by_type("IfcBuildingElementProxy"):
            pt = getattr(prx, "PredefinedType", None)
            ot = getattr(prx, "ObjectType", None)
            if ot and pt not in ("USERDEFINED", None):
                bad_proxy_pt.append(f"{getattr(prx, 'Name', '') or ot}(PredefinedType={pt})")
        if bad_proxy_pt:
            warnings.append(
                f"{label}: {len(bad_proxy_pt)} IfcBuildingElementProxy element(s) specify ObjectType without PredefinedType='USERDEFINED': {bad_proxy_pt[:4]}"
            )
    except Exception:
        pass

    try:
        import ifcopenshell.geom
        import numpy as np
        settings = ifcopenshell.geom.settings()
        settings.set(settings.USE_WORLD_COORDS, True)
        products = [p for p in model.by_type("IfcProduct") if getattr(p, "Representation", None) is not None]
        if 0 < len(products) <= 2500:
            mep_classes = {
                "IfcCableCarrierSegment", "IfcPipeSegment", "IfcDuctSegment",
                "IfcCableSegment", "IfcFlowSegment",
            }
            skip_spatial = {"IfcSpace", "IfcOpeningElement", "IfcSite", "IfcBuilding", "IfcBuildingStorey"}
            shell_classes = {"IfcWall", "IfcWallStandardCase", "IfcSlab", "IfcCovering"}
            boxes = []
            geom_errs = 0
            for p in products:
                cls = p.is_a()
                if cls in skip_spatial:
                    continue
                ot = str(getattr(p, "ObjectType", "") or "")
                nm = str(getattr(p, "Name", "") or "")
                try:
                    shp = ifcopenshell.geom.create_shape(settings, p)
                    verts = np.asarray(shp.geometry.verts, dtype=float).reshape(-1, 3) * 1000.0
                    if len(verts) == 0:
                        continue
                    mn = verts.min(axis=0)
                    mx = verts.max(axis=0)
                    is_mep = (cls in mep_classes) or any(k in ot.lower() for k in ("busway", "tray", "pipe", "duct"))
                    is_sup = any(k in ot.lower() for k in ("support", "hanger", "drop", "tap", "termination"))
                    is_shl = cls in shell_classes
                    boxes.append((cls, nm, ot, is_mep, is_sup, is_shl, mn[0], mn[1], mn[2], mx[0], mx[1], mx[2]))
                except Exception:
                    geom_errs += 1
            out["geom_errors"] = geom_errs
            if geom_errs:
                warnings.append(f"{label}: {geom_errs} IfcProduct geometry extraction error(s)")
            # Pairwise >2.0 mm hard overlap check across physical solids (MEP, equipment, columns, shell)
            clashes = []
            shell_clashes = []
            tol = 2.05
            n_b = len(boxes)
            for i in range(n_b):
                c1, n1, o1, mep1, sup1, shl1, x0a, y0a, z0a, x1a, y1a, z1a = boxes[i]
                for j in range(i + 1, n_b):
                    c2, n2, o2, mep2, sup2, shl2, x0b, y0b, z0b, x1b, y1b, z1b = boxes[j]
                    ox = min(x1a, x1b) - max(x0a, x0b)
                    if ox <= tol:
                        continue
                    oy = min(y1a, y1b) - max(y0a, y0b)
                    if oy <= tol:
                        continue
                    oz = min(z1a, z1b) - max(z0a, z0b)
                    if oz <= tol:
                        continue
                    # Connected segments of the exact same MEP class+ObjectType or shell-vs-shell joints can touch
                    if mep1 and mep2 and c1 == c2 and o1 == o2:
                        continue
                    if shl1 and shl2:
                        continue
                    # Support/hanger touching its own MEP segment or structural slab/floor is expected, but support-vs-equipment/other-MEP >2mm is flagged
                    if (sup1 and (mep2 or shl2)) or (sup2 and (mep1 or shl1)) or (sup1 and sup2):
                        continue
                    desc = f"{c1}({n1 or o1}) <-> {c2}({n2 or o2}) overlap=({ox:.1f},{oy:.1f},{oz:.1f})mm"
                    if shl1 or shl2:
                        if len(shell_clashes) < 10:
                            shell_clashes.append(desc)
                    else:
                        if len(clashes) < 10:
                            clashes.append(desc)
            out["mep_hard_clashes"] = len(clashes)
            out["shell_hard_clashes"] = len(shell_clashes)
            if clashes:
                warnings.append(f"{label}: {len(clashes)}+ 3D AABB hard solid clash(es) >2mm detected: {clashes[:5]}")
            if shell_clashes:
                warnings.append(f"{label}: {len(shell_clashes)}+ 3D AABB shell/wall/slab overlap(s) >2mm with equipment/MEP (avoid unrequested overlapping walls/slabs!): {shell_clashes[:4]}")
    except Exception:
        pass

    out["warnings"] = warnings
    return out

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
                    if zi.file_size <= 8 * 1024 * 1024:
                        zlow = zi.filename.lower()
                        if zlow.endswith(".csv"):
                            inner_warnings.extend(check_csv_bytes(zf.read(zi.filename), f"{path}:{zi.filename}")["warnings"])
                        elif zlow.endswith(".json"):
                            inner_warnings.extend(check_json_bytes(zf.read(zi.filename), f"{path}:{zi.filename}")["warnings"])
                        elif zlow.endswith(".xlsx"):
                            inner_warnings.extend(check_xlsx_stream_or_path(io.BytesIO(zf.read(zi.filename)), f"{path}:{zi.filename}")["warnings"])
                        elif zlow.endswith(".dxf"):
                            inner_warnings.extend(check_dxf_stream_or_path(zf.read(zi.filename), f"{path}:{zi.filename}")["warnings"])
                        elif zlow.endswith(".py"):
                            try:
                                ast.parse(zf.read(zi.filename).decode("utf-8"), filename=zi.filename)
                            except SyntaxError as exc:
                                inner_warnings.append(f"{path}:{zi.filename}: Python SyntaxError ({exc})")
                info["zip_member_count"] = len(members)
                info["zip_members"] = members[:45]
                if not members:
                    info["warnings"].append(f"{path}: ZIP archive has 0 files")
                if zero_members:
                    info["warnings"].append(f"{path}: 0-byte zip members {zero_members[:8]}")
                if junk_members:
                    info["warnings"].append(f"{path}: OS junk members inside zip {junk_members[:5]}")
                info["warnings"].extend(inner_warnings[:16])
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
        sub = check_xlsx_stream_or_path(path, path)
        info["warnings"].extend(sub.pop("warnings", []))
        info.update(sub)
    elif low.endswith(".dxf") and size <= 30 * 1024 * 1024:
        sub = check_dxf_stream_or_path(path, path)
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
            if "submission stub was never replaced" in src:
                info["warnings"].append(f"{path}: untouched submission stub!")
            elif "ifcopenshell" in src and os.path.basename(path) == "solution.py":
                # Execute IFC builder into an auto-cleaned TemporaryDirectory to verify headless runtime & clash/schema!
                for ext_img in (".png", ".jpg", ".jpeg"):
                    if ext_img in src.lower():
                        info["warnings"].append(f"{path}: mentions {ext_img} inside solution.py (must bake literals and not read images at runtime!)")
                with tempfile.TemporaryDirectory(prefix="hu_ifc_chk_") as tdir:
                    out_ifc = os.path.join(tdir, "verify_out.ifc")
                    t0 = time.time()
                    proc = subprocess.run([sys.executable, path, out_ifc], capture_output=True, text=True, timeout=40)
                    dt = round(time.time() - t0, 2)
                    info["ifc_builder_rc"] = proc.returncode
                    info["ifc_builder_sec"] = dt
                    if proc.returncode != 0 or not os.path.isfile(out_ifc):
                        info["warnings"].append(f"{path}: headless IFC execution failed (rc={proc.returncode}): {(proc.stderr or proc.stdout)[:300]}")
                    else:
                        ifc_sub = check_ifc_file(out_ifc, f"{path}->IFC4")
                        info["warnings"].extend(ifc_sub.pop("warnings", []))
                        info["ifc_telemetry"] = ifc_sub
        except SyntaxError as exc:
            info["python_ast_ok"] = False
            info["warnings"].append(f"{path}: Python SyntaxError at line {exc.lineno}: {exc.msg}")
        except subprocess.TimeoutExpired:
            info["warnings"].append(f"{path}: IFC builder timed out (>40s) during telemetry check")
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
            ifc_sub = check_ifc_file(path, path)
            info["warnings"].extend(ifc_sub.pop("warnings", []))
            info.update(ifc_sub)
    return info

targets = json.loads(base64.b64decode(sys.argv[1]).decode("utf-8"))
results = [inspect_one(p) for p in targets]
all_warnings = [w for r in results for w in r.get("warnings", [])]
print(json.dumps({"results": results, "warning_count": len(all_warnings), "warnings": all_warnings}))
"""


def _encode_script_command(script: str, payload: Any = None) -> str:
  """Builds an in-memory `python3 -c` shell command creating zero stray files."""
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


def _png_chunk(tag: bytes, body: bytes) -> bytes:
  crc = zlib.crc32(tag + body) & 0xFFFFFFFF
  return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", crc)


def crop_and_zoom_png_stdlib(
    png_bytes: bytes,
    crop_box: list[float] | tuple[float, float, float, float] | None = None,
    zoom: int = 1,
) -> tuple[bytes, int, int, tuple[int, int, int, int]]:
  """Parses a PNG using only Python stdlib (`struct` + `zlib`) and optionally crops/zooms.

  Works even when `PIL`/`Pillow` is absent everywhere. Supports 8-bit grayscale,
  RGB, palette, grayscale+alpha, and RGBA non-interlaced PNGs (including all
  Matplotlib/CAD/PyMuPDF drawing sheets).

  Returns:
    `(output_png_bytes, full_width, full_height, applied_pixel_box)`.
  """
  if not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
    raise ValueError("Input bytes do not have a valid PNG signature")

  pos = 8
  width = height = bit_depth = color_type = interlace = 0
  plte = b""
  trns = b""
  idat_parts: list[bytes] = []
  while pos + 8 <= len(png_bytes):
    length = struct.unpack(">I", png_bytes[pos : pos + 4])[0]
    tag = png_bytes[pos + 4 : pos + 8]
    body = png_bytes[pos + 8 : pos + 8 + length]
    pos += 12 + length
    if tag == b"IHDR" and len(body) >= 13:
      width, height, bit_depth, color_type, _, _, interlace = struct.unpack(
          ">IIBBBBB", body[:13]
      )
    elif tag == b"PLTE":
      plte = body
    elif tag == b"tRNS":
      trns = body
    elif tag == b"IDAT":
      idat_parts.append(body)
    elif tag == b"IEND":
      break

  if width <= 0 or height <= 0:
    raise ValueError("Invalid PNG dimensions")

  if crop_box is None and zoom <= 1:
    return png_bytes, width, height, (0, 0, width, height)

  if bit_depth != 8 or interlace != 0 or color_type not in (0, 2, 3, 4, 6):
    return png_bytes, width, height, (0, 0, width, height)

  channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
  bpp = channels
  stride = width * bpp
  raw = zlib.decompress(b"".join(idat_parts))
  if len(raw) < height * (1 + stride):
    return png_bytes, width, height, (0, 0, width, height)

  if crop_box is not None and len(crop_box) == 4:
    rx1, ry1, rx2, ry2 = [float(v) for v in crop_box]
    # Support both normalized [0..1] fractions and pixel coordinates
    if max(abs(rx1), abs(ry1), abs(rx2), abs(ry2)) <= 1.05 and rx2 <= 1.05 and ry2 <= 1.05:
      x1 = int(round(rx1 * width))
      y1 = int(round(ry1 * height))
      x2 = int(round(rx2 * width))
      y2 = int(round(ry2 * height))
    else:
      x1, y1, x2, y2 = int(round(rx1)), int(round(ry1)), int(round(rx2)), int(round(ry2))
    x1 = max(0, min(width - 1, x1))
    y1 = max(0, min(height - 1, y1))
    x2 = max(x1 + 1, min(width, x2))
    y2 = max(y1 + 1, min(height, y2))
  else:
    x1, y1, x2, y2 = 0, 0, width, height

  cw, ch = x2 - x1, y2 - y1
  # Auto-magnify small crops (e.g. schedule tables or dimension callouts) up to 2x
  scale = max(1, min(3, int(zoom)))
  if zoom <= 1 and crop_box is not None and cw * ch <= 480_000 and max(cw, ch) <= 900:
    scale = 2

  rows: list[bytearray] = []
  prev = bytearray(stride)
  idx = 0
  # Only reconstruct up to row y2!
  for _ in range(y2):
    ftype = raw[idx]
    idx += 1
    scan = raw[idx : idx + stride]
    idx += stride
    cur = bytearray(stride)
    if ftype == 0:
      cur[:] = scan
    elif ftype == 1:
      for i in range(stride):
        a = cur[i - bpp] if i >= bpp else 0
        cur[i] = (scan[i] + a) & 0xFF
    elif ftype == 2:
      for i in range(stride):
        cur[i] = (scan[i] + prev[i]) & 0xFF
    elif ftype == 3:
      for i in range(stride):
        a = cur[i - bpp] if i >= bpp else 0
        cur[i] = (scan[i] + ((a + prev[i]) >> 1)) & 0xFF
    elif ftype == 4:
      for i in range(stride):
        a = cur[i - bpp] if i >= bpp else 0
        b = prev[i]
        c = prev[i - bpp] if i >= bpp else 0
        p = a + b - c
        pa = p - a if p >= a else a - p
        pb = p - b if p >= b else b - p
        pc = p - c if p >= c else c - p
        pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
        cur[i] = (scan[i] + pr) & 0xFF
    else:
      return png_bytes, width, height, (0, 0, width, height)
    rows.append(cur)
    prev = cur

  out_raw = bytearray()
  for y in range(y1, y2):
    r = rows[y]
    if scale == 1:
      out_raw.append(0)
      out_raw.extend(r[x1 * bpp : x2 * bpp])
    else:
      scaled_row = bytearray()
      for x in range(x1, x2):
        px = r[x * bpp : (x + 1) * bpp]
        scaled_row.extend(px * scale)
      for _ in range(scale):
        out_raw.append(0)
        out_raw.extend(scaled_row)

  out_ihdr = struct.pack(
      ">IIBBBBB", cw * scale, ch * scale, 8, color_type, 0, 0, 0
  )
  out = bytearray(b"\x89PNG\r\n\x1a\n")
  out.extend(_png_chunk(b"IHDR", out_ihdr))
  if color_type == 3 and plte:
    out.extend(_png_chunk(b"PLTE", plte))
  if trns:
    out.extend(_png_chunk(b"tRNS", trns))
  out.extend(_png_chunk(b"IDAT", zlib.compress(bytes(out_raw), 6)))
  out.extend(_png_chunk(b"IEND", b""))
  return bytes(out), width, height, (x1, y1, x2, y2)


async def load_visual_blocks(
    session: taskbridge.Session,
    paths: list[str],
    crop_box: list[float] | None = None,
    page: int = 1,
    dpi: int = 160,
    zoom: int = 1,
) -> tuple[str, list[dict[str, Any]]]:
  """Loads up to 4 container images (or rendered PDF pages) as OpenAI `image_url` blocks.

  Zero files are written to disk. Supports:
  - `.png` with pure-stdlib header reading, pixel/normalized `crop_box`, and zoom.
  - `.jpg` / `.jpeg` / `.webp` / `.gif` directly via container `read_file`.
  - `.pdf` page rendering in memory via `pymupdf` (`fitz`) inside the container.
  """
  if not paths:
    return "error: `paths` must contain at least one image or PDF file path.", []

  notes: list[str] = []
  blocks: list[dict[str, Any]] = []
  for raw_path in paths[:4]:
    p_str = str(raw_path or "").strip()
    if not p_str:
      continue
    resolved = (
        posixpath.normpath(p_str)
        if p_str.startswith("/")
        else posixpath.normpath(posixpath.join(session.workdir, p_str))
    )
    _, ext = posixpath.splitext(resolved.lower())

    if ext == ".pdf":
      cmd = _encode_script_command(
          _RENDER_PDF_SCRIPT,
          {"path": resolved, "page": page, "dpi": dpi, "crop_box": crop_box},
      )
      res = await session.exec(cmd, timeout_sec=45)
      if res.get("exit_code") != 0 or not res.get("output"):
        notes.append(
            f"- `{p_str}`: PDF render failed (exit {res.get('exit_code')}): "
            f"{str(res.get('output') or '')[:240]}"
        )
        continue
      lines = [ln.strip() for ln in str(res["output"]).splitlines() if ln.strip()]
      info = json.loads(lines[-1]) if lines else {"ok": False, "error": "empty output"}
      if not info.get("ok"):
        notes.append(f"- `{p_str}`: {info.get('error', 'render error')}")
        continue
      b64 = info["png_b64"]
      crop_desc = f", crop={crop_box}" if crop_box else ""
      label = (
          f"Rendered `{p_str}` page {info['page']}/{info['page_count']} "
          f"(full page @ {dpi} DPI = {info['full_px'][0]}x{info['full_px'][1]} px; "
          f"delivered view = {info['width']}x{info['height']} px{crop_desc})"
      )
      notes.append(f"- {label}")
      blocks.append({"type": "text", "text": label})
      blocks.append({
          "type": "image_url",
          "image_url": {"url": f"data:image/png;base64,{b64}", "detail": "high"},
      })
      continue

    mime = IMAGE_MIME_TYPES.get(ext)
    if not mime:
      notes.append(
          f"- `{p_str}`: unsupported extension `{ext}` for `view_image` "
          "(supported: `.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.pdf`). "
          "For `.dxf`, render to `/tmp/hu_work/sheet.png` via `ezdxf`/`matplotlib` first."
      )
      continue

    try:
      data = await session.read_file(resolved)
    except taskbridge.TaskError as exc:
      notes.append(f"- `{p_str}`: read error ({exc})")
      continue

    if ext == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n"):
      try:
        out_png, full_w, full_h, box = crop_and_zoom_png_stdlib(
            data, crop_box=crop_box, zoom=zoom
        )
        b64 = base64.b64encode(out_png).decode("ascii")
        crop_str = (
            f", crop_box={list(box)} px"
            if box != (0, 0, full_w, full_h)
            else " (full sheet)"
        )
        label = (
            f"Image `{p_str}` (full sheet = {full_w}x{full_h} px{crop_str}, "
            f"{len(out_png)} bytes)"
        )
        notes.append(f"- {label}")
        blocks.append({"type": "text", "text": label})
        blocks.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{b64}", "detail": "high"},
        })
        continue
      except Exception as exc:  # pylint: disable=broad-exception-caught
        notes.append(f"- `{p_str}`: stdlib PNG crop fallback ({exc}); sending full PNG")

    b64 = base64.b64encode(data).decode("ascii")
    crop_warn = (
        " (note: `crop_box` is lossless-native on `.png` and `.pdf`; sending full image)"
        if crop_box
        else ""
    )
    label = f"Image `{p_str}` ({len(data)} bytes){crop_warn}"
    notes.append(f"- {label}")
    blocks.append({"type": "text", "text": label})
    blocks.append({
        "type": "image_url",
        "image_url": {"url": f"data:{mime};base64,{b64}", "detail": "high"},
    })

  summary = "Loaded visual inspection view(s):\n" + "\n".join(notes)
  if len(paths) > 4:
    summary += f"\n(Truncated from {len(paths)} to 4 images; inspect remaining files in next call.)"
  return summary, blocks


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
    has_visual = False
    for item in files[:100]:
      if isinstance(item, dict):
        p = str(item.get("path") or "")
        if p.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
          has_visual = True
        parts.append(f"  - `{p}` ({item.get('bytes', 0)} bytes)")
    if len(files) > 100:
      parts.append(f"  - ... plus {len(files) - 100} more files (use `bash` to list)")
    if has_visual:
      parts.append(
          "- **Visual Drawing Sheets Detected**: Call `view_image` directly on "
          "`.png`/`.jpg`/`.pdf` drawing sheets (and use `crop_box=[x1, y1, x2, y2]` "
          "to zoom into schedules, callouts, revision blocks, and grid dimensions) "
          "instead of guessing or ASCII-approximating pixels!"
      )
  return "\n".join(parts)


async def inspect_deliverable_paths(
    session: taskbridge.Session, paths: list[str]
) -> dict[str, Any]:
  """Inspects deliverable paths inside the container without leaving any file."""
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
    res = await session.exec(cmd, timeout_sec=60)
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
