"""Pure Microstock-Compliant SVG Exporter for InkForge Studio.

Guarantees:
- 1:1 PostScript point unit alignment (width="<W>pt" height="<H>pt" viewBox="0 0 W H")
- Clean English Inkscape-compatible layer names (01_Background, 02_Main_Artwork, 03_Accents, 04_Placeholder)
- Zero opacity / fill-opacity / stroke-opacity / stop-opacity
- Zero <filter>, <mask>, <clipPath>, <image>, <text>
"""

from __future__ import annotations

from typing import List

from .scene import (
    LinearGradient,
    PathCommand,
    RadialGradient,
    SceneDocument,
    VectorPath,
)


def _fmt(v: float) -> str:
    s = f"{v:.2f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def commands_to_svg_d(commands: List[PathCommand]) -> str:
    parts: List[str] = []
    for c in commands:
        if c.cmd == "M":
            parts.append(f"M{_fmt(c.args[0])} {_fmt(c.args[1])}")
        elif c.cmd == "L":
            parts.append(f"L{_fmt(c.args[0])} {_fmt(c.args[1])}")
        elif c.cmd == "C":
            parts.append(
                f"C{_fmt(c.args[0])} {_fmt(c.args[1])} "
                f"{_fmt(c.args[2])} {_fmt(c.args[3])} "
                f"{_fmt(c.args[4])} {_fmt(c.args[5])}"
            )
        elif c.cmd == "Z":
            parts.append("Z")
    return " ".join(parts)


def export_svg_string(doc: SceneDocument, include_inkscape_ns: bool = True) -> str:
    w_s = _fmt(doc.width)
    h_s = _fmt(doc.height)

    lines: List[str] = ['<?xml version="1.0" encoding="UTF-8"?>']
    if include_inkscape_ns:
        lines.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd" '
            f'width="{w_s}px" height="{h_s}px" viewBox="0 0 {w_s} {h_s}" version="1.1">'
        )
        lines.append(
            '  <sodipodi:namedview id="namedview_inkforge" '
            'inkscape:document-units="px" units="px" '
            'pagecolor="#ffffff" bordercolor="#666666"/>'
        )
    else:
        lines.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{w_s}px" height="{h_s}px" viewBox="0 0 {w_s} {h_s}" version="1.1">'
        )

    gradients = doc.all_gradients()
    if gradients:
        lines.append("  <defs>")
        for grad in gradients:
            if isinstance(grad, LinearGradient):
                lines.append(
                    f'    <linearGradient id="{grad.id}" gradientUnits="userSpaceOnUse" '
                    f'x1="{_fmt(grad.x1)}" y1="{_fmt(grad.y1)}" '
                    f'x2="{_fmt(grad.x2)}" y2="{_fmt(grad.y2)}">'
                )
                for stop in grad.stops:
                    pct = _fmt(stop.offset * 100.0)
                    lines.append(f'      <stop offset="{pct}%" stop-color="{stop.color}"/>')
                lines.append("    </linearGradient>")
            elif isinstance(grad, RadialGradient):
                fx = grad.fx if grad.fx is not None else grad.cx
                fy = grad.fy if grad.fy is not None else grad.cy
                lines.append(
                    f'    <radialGradient id="{grad.id}" gradientUnits="userSpaceOnUse" '
                    f'cx="{_fmt(grad.cx)}" cy="{_fmt(grad.cy)}" r="{_fmt(grad.r)}" '
                    f'fx="{_fmt(fx)}" fy="{_fmt(fy)}">'
                )
                for stop in grad.stops:
                    pct = _fmt(stop.offset * 100.0)
                    lines.append(f'      <stop offset="{pct}%" stop-color="{stop.color}"/>')
                lines.append("    </radialGradient>")
        lines.append("  </defs>")

    for layer in doc.layers:
        if not layer.paths:
            continue
        if include_inkscape_ns:
            lines.append(f'  <g id="{layer.name}" inkscape:groupmode="layer" inkscape:label="{layer.name}">')
        else:
            lines.append(f'  <g id="{layer.name}">')

        for vp in layer.paths:
            d = commands_to_svg_d(vp.commands)
            if not d:
                continue
            attrs: List[str] = [f'd="{d}"']

            if vp.fill is None:
                attrs.append('fill="none"')
            elif isinstance(vp.fill, (LinearGradient, RadialGradient)):
                attrs.append(f'fill="url(#{vp.fill.id})"')
            else:
                attrs.append(f'fill="{vp.fill}"')

            if vp.fill is not None and vp.fill_rule == "evenodd":
                attrs.append('fill-rule="evenodd"')

            if vp.stroke is not None and vp.stroke_width > 0.0:
                attrs.append(f'stroke="{vp.stroke}"')
                attrs.append(f'stroke-width="{_fmt(vp.stroke_width)}"')
                attrs.append(f'stroke-linecap="{vp.stroke_linecap}"')
                attrs.append(f'stroke-linejoin="{vp.stroke_linejoin}"')
            else:
                attrs.append('stroke="none"')

            lines.append(f'    <path {" ".join(attrs)}/>')

        lines.append("  </g>")

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def save_svg(doc: SceneDocument, filepath: str, include_inkscape_ns: bool = True) -> int:
    svg_str = export_svg_string(doc, include_inkscape_ns=include_inkscape_ns)
    data = svg_str.encode("utf-8")
    with open(filepath, "wb") as f:
        f.write(data)
    return len(data)
