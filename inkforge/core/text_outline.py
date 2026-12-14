"""Template Text System: Blank Dummy Bars vs Outlined Vector Text (0 <text> elements).

Uses fontTools RecordingPen + DecomposingPen to convert any SIL OFL / system TTF glyph
directly into closed vector cubic/line paths so exported SVG and EPS contain ZERO live <text>.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

from .scene import PathCommand, SceneDocument, VectorPath


_FONT_CACHE: Dict[str, TTFont] = {}


def find_ofl_font(bold: bool = False) -> Optional[str]:
    """Locate bundled SIL OFL / Liberation / DejaVu TTF font on disk."""
    project_root = Path(__file__).resolve().parents[2]
    bundled_dir = project_root / "assets" / "fonts"
    candidates = []
    if bold:
        candidates.extend([
            bundled_dir / "LiberationSans-Bold.ttf",
            bundled_dir / "DejaVuSans-Bold.ttf",
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"),
            Path("C:/Windows/Fonts/arialbd.ttf"),
        ])
    else:
        candidates.extend([
            bundled_dir / "LiberationSans-Regular.ttf",
            bundled_dir / "DejaVuSans.ttf",
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/freefont/FreeSans.ttf"),
            Path("C:/Windows/Fonts/arial.ttf"),
        ])
    for p in candidates:
        if p.exists():
            return str(p)
    # Fallback scan bundled dir
    if bundled_dir.exists():
        for f in bundled_dir.glob("*.ttf"):
            return str(f)
    return None


def _get_font(bold: bool = False) -> Optional[TTFont]:
    path = find_ofl_font(bold=bold)
    if not path:
        return None
    if path not in _FONT_CACHE:
        _FONT_CACHE[path] = TTFont(path)
    return _FONT_CACHE[path]


class _ScenePathPen(BasePen):
    """Converts TrueType quadratic/cubic glyph contours directly into normalized PathCommands."""

    def __init__(self, glyphSet, scale: float, tx: float, ty: float) -> None:
        super().__init__(glyphSet)
        self.scale = scale
        self.tx = tx
        self.ty = ty
        self.commands: List[PathCommand] = []
        self._cur: Tuple[float, float] = (0.0, 0.0)

    def _pt(self, pt: Tuple[float, float]) -> Tuple[float, float]:
        # Font coordinates are Y-up; Scene Graph is Y-down
        return (self.tx + pt[0] * self.scale, self.ty - pt[1] * self.scale)

    def _moveTo(self, p0) -> None:
        p = self._pt(p0)
        self.commands.append(PathCommand("M", p))
        self._cur = p

    def _lineTo(self, p1) -> None:
        p = self._pt(p1)
        self.commands.append(PathCommand("L", p))
        self._cur = p

    def _curveToOne(self, p1, p2, p3) -> None:
        c1 = self._pt(p1)
        c2 = self._pt(p2)
        c3 = self._pt(p3)
        self.commands.append(PathCommand("C", (c1[0], c1[1], c2[0], c2[1], c3[0], c3[1])))
        self._cur = c3

    def _qCurveToOne(self, p1, p2) -> None:
        # Exact degree elevation from quadratic (p0, q1, p2) to cubic
        x0, y0 = self._cur
        qx, qy = self._pt(p1)
        x2, y2 = self._pt(p2)
        c1x = x0 + (2.0 / 3.0) * (qx - x0)
        c1y = y0 + (2.0 / 3.0) * (qy - y0)
        c2x = x2 + (2.0 / 3.0) * (qx - x2)
        c2y = y2 + (2.0 / 3.0) * (qy - y2)
        self.commands.append(PathCommand("C", (c1x, c1y, c2x, c2y, x2, y2)))
        self._cur = (x2, y2)

    def _closePath(self) -> None:
        self.commands.append(PathCommand("Z", ()))

    def _endPath(self) -> None:
        self.commands.append(PathCommand("Z", ()))


def render_text_or_bars(
    doc: SceneDocument,
    text: str,
    x: float,
    y: float,
    font_size: float,
    color: str,
    text_mode: str = "blank",   # "blank" | "outlined"
    align: str = "left",        # "left" | "center" | "right"
    bold: bool = True,
    max_width: Optional[float] = None,
    layer: str = "04_Placeholder",
) -> None:
    """Render either clean Blank Dummy Bars (0 letters) OR Outlined Vector Glyphs (0 <text>)."""
    if text_mode != "outlined":
        # Mode 1: Blank / Dummy Bars (safest global stock template convention)
        est_w = min(max_width or (len(text) * font_size * 0.58), max(font_size * 1.4, len(text) * font_size * 0.56))
        bar_h = max(3.5, font_size * 0.42)
        bx = x
        if align == "center":
            bx = x - est_w * 0.5
        elif align == "right":
            bx = x - est_w
        doc.add_rect(bx, y - bar_h * 0.5, est_w, bar_h, fill=color, layer=layer, role="placeholder", rx=bar_h * 0.45)
        return

    # Mode 2: Outlined Vector Text via fontTools (100% closed vector paths, 0 <text>)
    font = _get_font(bold=bold)
    if font is None:
        # Safe geometric fallback if no TTF present
        render_text_or_bars(doc, text, x, y, font_size, color, text_mode="blank", align=align, bold=bold, max_width=max_width, layer=layer)
        return

    upm = float(font["head"].unitsPerEm)
    scale = font_size / upm
    cmap = font.getBestCmap() or {}
    hmtx = font["hmtx"].metrics
    glyph_set = font.getGlyphSet()

    # Measure total width first for alignment & max_width fitting
    glyph_names: List[Tuple[str, float]] = []
    total_w = 0.0
    for ch in text:
        gname = cmap.get(ord(ch))
        if not gname or gname not in glyph_set:
            gname = cmap.get(ord(" ")) or ".notdef"
        adv = hmtx.get(gname, (int(upm * 0.5), 0))[0] * scale
        glyph_names.append((gname, adv))
        total_w += adv

    if max_width and total_w > max_width and total_w > 0:
        shrink = max_width / total_w
        scale *= shrink
        glyph_names = [(gn, adv * shrink) for gn, adv in glyph_names]
        total_w *= shrink

    start_x = x
    if align == "center":
        start_x = x - total_w * 0.5
    elif align == "right":
        start_x = x - total_w

    baseline_y = y + font_size * 0.34
    cursor_x = start_x
    all_cmds: List[PathCommand] = []

    for gname, adv in glyph_names:
        if gname in glyph_set:
            pen = _ScenePathPen(glyph_set, scale=scale, tx=cursor_x, ty=baseline_y)
            glyph_set[gname].draw(pen)
            all_cmds.extend(pen.commands)
        cursor_x += adv

    if all_cmds:
        vp = VectorPath(
            commands=all_cmds,
            fill=color,
            stroke=None,
            stroke_width=0.0,
            fill_rule="nonzero",
            role="placeholder",
            closed=True,
        )
        doc.get_layer(layer).add(vp)


def render_paragraph_bars(
    doc: SceneDocument,
    x: float,
    y: float,
    width: float,
    lines: int,
    line_height: float,
    bar_height: float,
    color: str,
    align: str = "left",
    layer: str = "04_Placeholder",
) -> None:
    """Draw clean typographic dummy bar lines snapped to the editorial grid."""
    ratios = [1.0, 0.92, 0.96, 0.72, 0.88, 0.65]
    for i in range(lines):
        w_line = width * ratios[i % len(ratios)]
        if i == lines - 1 and lines > 1:
            w_line = width * 0.62
        lx = x
        if align == "center":
            lx = x + (width - w_line) * 0.5
        elif align == "right":
            lx = x + (width - w_line)
        doc.add_rect(lx, y + i * line_height, w_line, bar_height, fill=color, layer=layer, role="placeholder", rx=bar_height * 0.45)
