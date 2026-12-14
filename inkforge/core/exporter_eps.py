"""Pure PostScript EPSF-3.0 Exporter for InkForge Studio.

Guarantees:
- Header: %!PS-Adobe-3.0 EPSF-3.0, %%DocumentData: Clean7Bit, exact %%BoundingBox: 0 0 W H (1 unit = 1 pt)
- Y-up coordinate mapping matching SVG pixel-for-pixel (EPS vs JPG parity >= 98%)
- 2 Gradient Modes:
  1. "level3" (default): PostScript Level 3 native shfill Axial (ShadingType 2) & Radial (ShadingType 3)
  2. "level2": EPS 10 / PostScript Level 2 Fallback using 64–128 smooth solid blend steps
- Strictly balanced gsave / grestore per layer & gradient
- Clean 7-bit ASCII only, zero image / colorimage, zero opacity / transparency
"""

from __future__ import annotations

import math
from typing import List, Tuple

from .color import hex_to_rgb
from .scene import (
    GradientStop,
    LinearGradient,
    PathCommand,
    RadialGradient,
    SceneDocument,
    VectorPath,
)


def _fmt(v: float) -> str:
    s = f"{v:.3f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def _rgb_ps(hex_color: str) -> str:
    r, g, b = hex_to_rgb(hex_color)
    return f"{r / 255.0:.4f} {g / 255.0:.4f} {b / 255.0:.4f}"


def _rgb_tuple(hex_color: str) -> Tuple[float, float, float]:
    r, g, b = hex_to_rgb(hex_color)
    return (r / 255.0, g / 255.0, b / 255.0)


def _interp_stops(stops: Tuple[GradientStop, ...], t: float) -> Tuple[float, float, float]:
    if not stops:
        return (0.0, 0.0, 0.0)
    if t <= stops[0].offset:
        return _rgb_tuple(stops[0].color)
    if t >= stops[-1].offset:
        return _rgb_tuple(stops[-1].color)
    for i in range(len(stops) - 1):
        a, b = stops[i], stops[i + 1]
        if a.offset <= t <= b.offset:
            span = max(1e-6, b.offset - a.offset)
            u = (t - a.offset) / span
            ra, ga, ba = _rgb_tuple(a.color)
            rb, gb, bb = _rgb_tuple(b.color)
            return (ra + (rb - ra) * u, ga + (gb - ga) * u, ba + (bb - ba) * u)
    return _rgb_tuple(stops[-1].color)


def _emit_path_ops(commands: List[PathCommand], doc_h: float, out: List[str]) -> None:
    """Emit PostScript path construction operators with Y-down -> PostScript Y-up flip."""
    out.append("N")  # newpath shorthand
    for c in commands:
        if c.cmd == "M":
            out.append(f"{_fmt(c.args[0])} {_fmt(doc_h - c.args[1])} m")
        elif c.cmd == "L":
            out.append(f"{_fmt(c.args[0])} {_fmt(doc_h - c.args[1])} l")
        elif c.cmd == "C":
            out.append(
                f"{_fmt(c.args[0])} {_fmt(doc_h - c.args[1])} "
                f"{_fmt(c.args[2])} {_fmt(doc_h - c.args[3])} "
                f"{_fmt(c.args[4])} {_fmt(doc_h - c.args[5])} c"
            )
        elif c.cmd == "Z":
            out.append("h")


def _ps_shading_function(stops: Tuple[GradientStop, ...]) -> str:
    """Build PostScript Type 2 (linear) or Type 3 (stitching) shading function for arbitrary multi-stop gradients."""
    ordered = sorted(stops, key=lambda s: s.offset)
    if len(ordered) < 2:
        c = _rgb_ps(ordered[0].color if ordered else "#000000")
        return f"<< /FunctionType 2 /Domain [0 1] /C0 [{c}] /C1 [{c}] /N 1 >>"
    if len(ordered) == 2 and ordered[0].offset <= 0.001 and ordered[1].offset >= 0.999:
        c0 = _rgb_ps(ordered[0].color)
        c1 = _rgb_ps(ordered[1].color)
        return f"<< /FunctionType 2 /Domain [0 1] /C0 [{c0}] /C1 [{c1}] /N 1 >>"

    # Build normalized stop list covering exact [0.0, 1.0]
    norm = list(ordered)
    if norm[0].offset > 0.001:
        norm.insert(0, GradientStop(0.0, norm[0].color))
    if norm[-1].offset < 0.999:
        norm.append(GradientStop(1.0, norm[-1].color))

    funcs = []
    bounds = []
    encode = []
    for i in range(len(norm) - 1):
        c0 = _rgb_ps(norm[i].color)
        c1 = _rgb_ps(norm[i + 1].color)
        funcs.append(f"<< /FunctionType 2 /Domain [0 1] /C0 [{c0}] /C1 [{c1}] /N 1 >>")
        encode.append("0 1")
        if i > 0:
            bounds.append(_fmt(norm[i].offset))

    return (
        f"<< /FunctionType 3 /Domain [0 1] "
        f"/Functions [ {' '.join(funcs)} ] "
        f"/Bounds [ {' '.join(bounds)} ] "
        f"/Encode [ {' '.join(encode)} ] >>"
    )


def _emit_gradient_fill_level3(vp: VectorPath, doc_h: float, out: List[str]) -> None:
    grad = vp.fill
    out.append("gsave")
    _emit_path_ops(vp.commands, doc_h, out)
    out.append("eoclip" if vp.fill_rule == "evenodd" else "clip")
    out.append("N")

    if isinstance(grad, LinearGradient):
        x1, y1 = grad.x1, doc_h - grad.y1
        x2, y2 = grad.x2, doc_h - grad.y2
        fn = _ps_shading_function(grad.stops)
        out.append(
            f"<< /ShadingType 2 /ColorSpace /DeviceRGB "
            f"/Coords [{_fmt(x1)} {_fmt(y1)} {_fmt(x2)} {_fmt(y2)}] "
            f"/Function {fn} /Extend [true true] >> shfill"
        )
    elif isinstance(grad, RadialGradient):
        cx, cy = grad.cx, doc_h - grad.cy
        fx = grad.fx if grad.fx is not None else grad.cx
        fy = doc_h - (grad.fy if grad.fy is not None else grad.cy)
        fn = _ps_shading_function(grad.stops)
        out.append(
            f"<< /ShadingType 3 /ColorSpace /DeviceRGB "
            f"/Coords [{_fmt(fx)} {_fmt(fy)} 0 {_fmt(cx)} {_fmt(cy)} {_fmt(max(0.1, grad.r))}] "
            f"/Function {fn} /Extend [true true] >> shfill"
        )
    out.append("grestore")


def _emit_gradient_fill_level2(vp: VectorPath, doc_w: float, doc_h: float, steps: int, out: List[str]) -> None:
    """EPS 10 / PostScript Level 2 Fallback: smooth solid blend steps (64-128 bands) clipped to path."""
    grad = vp.fill
    steps = max(64, min(128, int(steps)))
    out.append("gsave")
    _emit_path_ops(vp.commands, doc_h, out)
    out.append("eoclip" if vp.fill_rule == "evenodd" else "clip")
    out.append("N")

    diag = math.hypot(doc_w, doc_h) * 1.6

    if isinstance(grad, LinearGradient):
        x1, y1 = grad.x1, doc_h - grad.y1
        x2, y2 = grad.x2, doc_h - grad.y2
        dx, dy = x2 - x1, y2 - y1
        length = max(1e-3, math.hypot(dx, dy))
        ux, uy = dx / length, dy / length
        px, py = -uy * diag, ux * diag

        # Fill base endpoints beyond gradient range first
        r0, g0, b0 = _interp_stops(grad.stops, 0.0)
        out.append(f"{r0:.4f} {g0:.4f} {b0:.4f} C")
        out.append(f"0 0 {_fmt(doc_w)} {_fmt(doc_h)} rectfill")

        step_len = length / steps
        overlap = step_len * 0.15 + 0.5
        for i in range(steps):
            t0 = i / steps
            t1 = (i + 1) / steps
            tm = 0.5 * (t0 + t1)
            r, g, b = _interp_stops(grad.stops, tm)
            s0 = t0 * length - overlap
            s1 = t1 * length + overlap
            if i == steps - 1:
                s1 = length + diag
            ax, ay = x1 + ux * s0, y1 + uy * s0
            bx, by = x1 + ux * s1, y1 + uy * s1
            out.append(f"{r:.4f} {g:.4f} {b:.4f} C")
            out.append(
                f"N {_fmt(ax - px)} {_fmt(ay - py)} m "
                f"{_fmt(bx - px)} {_fmt(by - py)} l "
                f"{_fmt(bx + px)} {_fmt(by + py)} l "
                f"{_fmt(ax + px)} {_fmt(ay + py)} l h F"
            )

    elif isinstance(grad, RadialGradient):
        cx, cy = grad.cx, doc_h - grad.cy
        fx = grad.fx if grad.fx is not None else grad.cx
        fy = doc_h - (grad.fy if grad.fy is not None else grad.cy)
        # Outer color covers full extent
        re, ge, be = _interp_stops(grad.stops, 1.0)
        out.append(f"{re:.4f} {ge:.4f} {be:.4f} C")
        out.append(f"0 0 {_fmt(doc_w)} {_fmt(doc_h)} rectfill")

        for i in range(steps, 0, -1):
            t = i / steps
            r, g, b = _interp_stops(grad.stops, t)
            rad = max(0.2, grad.r * t)
            ox = fx + (cx - fx) * t
            oy = fy + (cy - fy) * t
            out.append(f"{r:.4f} {g:.4f} {b:.4f} C")
            out.append(f"N {_fmt(ox)} {_fmt(oy)} {_fmt(rad)} 0 360 arc h F")

    out.append("grestore")


def export_eps_string(
    doc: SceneDocument,
    gradient_mode: str = "level3",  # "level3" | "level2"
    level2_steps: int = 96,
    title: str = "InkForge Studio Procedural Vector",
) -> str:
    w_int = int(round(doc.width))
    h_int = int(round(doc.height))
    safe_title = "".join(ch if 32 <= ord(ch) < 127 else "-" for ch in title)[:80]

    lines: List[str] = [
        "%!PS-Adobe-3.0 EPSF-3.0",
        f"%%BoundingBox: 0 0 {w_int} {h_int}",
        f"%%HiResBoundingBox: 0.000 0.000 {doc.width:.3f} {doc.height:.3f}",
        "%%Creator: InkForge Studio Procedural Engine 1.0",
        f"%%Title: {safe_title}",
        "%%DocumentData: Clean7Bit",
        "%%LanguageLevel: " + ("3" if gradient_mode == "level3" else "2"),
        "%%Pages: 1",
        "%%EndComments",
        "%%BeginProlog",
        "/N { newpath } bind def",
        "/m { moveto } bind def",
        "/l { lineto } bind def",
        "/c { curveto } bind def",
        "/h { closepath } bind def",
        "/F { fill } bind def",
        "/EF { eofill } bind def",
        "/S { stroke } bind def",
        "/C { setrgbcolor } bind def",
        "/W { setlinewidth } bind def",
        "/LC { setlinecap } bind def",
        "/LJ { setlinejoin } bind def",
        "%%EndProlog",
        "%%Page: 1 1",
        "gsave",
        # Strict artboard boundary clip at root
        f"N 0 0 m {_fmt(doc.width)} 0 l {_fmt(doc.width)} {_fmt(doc.height)} l 0 {_fmt(doc.height)} l h clip N",
    ]

    cap_map = {"butt": 0, "round": 1, "square": 2}
    join_map = {"miter": 0, "round": 1, "bevel": 2}

    for layer in doc.layers:
        if not layer.paths:
            continue
        safe_layer = "".join(ch if 32 <= ord(ch) < 127 else "_" for ch in layer.name)
        lines.append(f"% Layer: {safe_layer}")
        lines.append("gsave")

        for vp in layer.paths:
            # 1. Fill pass
            if vp.fill is not None:
                if isinstance(vp.fill, (LinearGradient, RadialGradient)):
                    if gradient_mode == "level2":
                        _emit_gradient_fill_level2(vp, doc.width, doc.height, level2_steps, lines)
                    else:
                        _emit_gradient_fill_level3(vp, doc.height, lines)
                else:
                    lines.append(f"{_rgb_ps(vp.fill)} C")
                    _emit_path_ops(vp.commands, doc.height, lines)
                    lines.append("EF" if vp.fill_rule == "evenodd" else "F")

            # 2. Stroke pass
            if vp.stroke is not None and vp.stroke_width > 0.0:
                lines.append(f"{_rgb_ps(vp.stroke)} C")
                lines.append(f"{_fmt(vp.stroke_width)} W")
                lines.append(f"{cap_map.get(vp.stroke_linecap, 1)} LC")
                lines.append(f"{join_map.get(vp.stroke_linejoin, 1)} LJ")
                _emit_path_ops(vp.commands, doc.height, lines)
                lines.append("S")

        lines.append("grestore")

    lines.extend([
        "grestore",
        "showpage",
        "%%Trailer",
        "%%EOF",
    ])
    return "\n".join(lines) + "\n"


def save_eps(
    doc: SceneDocument,
    filepath: str,
    gradient_mode: str = "level3",
    level2_steps: int = 96,
    title: str = "InkForge Studio Procedural Vector",
) -> int:
    eps_str = export_eps_string(doc, gradient_mode=gradient_mode, level2_steps=level2_steps, title=title)
    data = eps_str.encode("ascii", errors="strict")
    with open(filepath, "wb") as f:
        f.write(data)
    return len(data)
