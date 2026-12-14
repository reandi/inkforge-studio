"""Auto-Preflight QA Engine for InkForge Studio.

Strictly validates every SVG and EPS output BEFORE saving to disk:
- 0 opacity / fill-opacity / stroke-opacity / stop-opacity
- 0 <filter>, 0 <mask>, 0 <clipPath>, 0 <image>, 0 <text>
- Exact artboard bounds [0, W] x [0, H]
- Closed filled paths
- EPSF-3.0 header, Clean7Bit ASCII, exact 1:1 pt BoundingBox, balanced gsave/grestore, 0 image/colorimage
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

from .scene import SceneDocument


@dataclass
class PreflightResult:
    passed: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


FORBIDDEN_SVG_PATTERNS = [
    (r"\bopacity\s*=", "Forbidden opacity attribute in SVG"),
    (r"\bfill-opacity\s*=", "Forbidden fill-opacity attribute in SVG"),
    (r"\bstroke-opacity\s*=", "Forbidden stroke-opacity attribute in SVG"),
    (r"\bstop-opacity\s*=", "Forbidden stop-opacity attribute in SVG"),
    (r"<filter\b", "Forbidden <filter> element in SVG"),
    (r"<mask\b", "Forbidden <mask> element in SVG"),
    (r"<clipPath\b", "Forbidden <clipPath> element in SVG"),
    (r"<image\b", "Forbidden raster <image> element in SVG"),
    (r"<text\b", "Forbidden live <text> element in SVG"),
]


def audit_scene_document(doc: SceneDocument) -> PreflightResult:
    errors: List[str] = []
    warnings: List[str] = []

    if doc.width <= 0 or doc.height <= 0:
        errors.append("Invalid artboard dimensions")

    total = doc.total_path_count()
    if total == 0:
        errors.append("Scene document has zero paths")

    tol = 0.05
    for layer in doc.layers:
        for idx, vp in enumerate(layer.paths):
            if vp.fill is not None and (not vp.commands or vp.commands[-1].cmd != "Z"):
                errors.append(f"Unclosed filled path in layer {layer.name} index {idx}")
            for cmd in vp.commands:
                if cmd.cmd in ("M", "L"):
                    x, y = cmd.args
                    if x < -tol or y < -tol or x > doc.width + tol or y > doc.height + tol:
                        errors.append(
                            f"Path coordinate out of artboard bounds ({x:.2f},{y:.2f}) in {layer.name}"
                        )
                        break
                elif cmd.cmd == "C":
                    xs = (cmd.args[0], cmd.args[2], cmd.args[4])
                    ys = (cmd.args[1], cmd.args[3], cmd.args[5])
                    if min(xs) < -tol or min(ys) < -tol or max(xs) > doc.width + tol or max(ys) > doc.height + tol:
                        errors.append(f"Cubic control point out of artboard bounds in {layer.name}")
                        break

    return PreflightResult(passed=len(errors) == 0, errors=errors, warnings=warnings)


def audit_svg_string(svg_str: str) -> PreflightResult:
    errors: List[str] = []
    for pattern, msg in FORBIDDEN_SVG_PATTERNS:
        if re.search(pattern, svg_str, flags=re.IGNORECASE):
            errors.append(msg)
    if "<svg " not in svg_str:
        errors.append("Missing root <svg> element")
    return PreflightResult(passed=len(errors) == 0, errors=errors)


def audit_eps_string(eps_str: str, expected_w: float, expected_h: float) -> PreflightResult:
    errors: List[str] = []
    if not eps_str.startswith("%!PS-Adobe-3.0 EPSF-3.0"):
        errors.append("EPS missing %!PS-Adobe-3.0 EPSF-3.0 header")

    bbox_expected = f"%%BoundingBox: 0 0 {int(round(expected_w))} {int(round(expected_h))}"
    if bbox_expected not in eps_str:
        errors.append(f"EPS missing exact 1:1 pt BoundingBox: {bbox_expected}")

    if "%%DocumentData: Clean7Bit" not in eps_str:
        errors.append("EPS missing Clean7Bit declaration")

    # Verify strict 7-bit ASCII
    try:
        eps_str.encode("ascii", errors="strict")
    except UnicodeEncodeError:
        errors.append("EPS contains non-ASCII bytes violating Clean7Bit")

    # Verify balanced gsave / grestore
    gsave_count = len(re.findall(r"\bgsave\b", eps_str))
    grestore_count = len(re.findall(r"\bgrestore\b", eps_str))
    if gsave_count != grestore_count:
        errors.append(f"Unbalanced gsave ({gsave_count}) vs grestore ({grestore_count})")
    if gsave_count == 0:
        errors.append("EPS contains no gsave/grestore state framing")

    # Verify zero raster images or forbidden transparency/text operators
    for forbidden_tok in (r"\bcolorimage\b", r"\bimage\b", r"\bshow\b", r"\bsetalpha\b", r"\b\.setopacityalpha\b"):
        if re.search(forbidden_tok, eps_str):
            errors.append(f"Forbidden EPS operator matched: {forbidden_tok}")

    if "%%EOF" not in eps_str:
        errors.append("EPS missing %%EOF trailer")

    return PreflightResult(passed=len(errors) == 0, errors=errors)
