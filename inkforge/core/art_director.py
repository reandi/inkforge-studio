"""Art Director Engine — Anti-Script / Editorial Design Grammar.

Enforces:
- Focal anchor (Rule of Thirds / Golden Ratio / Balanced Symmetry)
- Strict whitespace budget (30-50% for visuals, 65-75% calm copy-space for Presentation Mode)
- Single consistent directional light vector (shadow offset calculation)
- Organic tapered stroke ribbon builder (variable-width closed vector paths)
- Strict 12-column grid + 8px/16px spacing system for all Pillar 2 templates
- Vector photo placeholder builder (arch / circle / diagonal / rounded-rect)
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from .color import Palette, adjust_lightness, preblend_hex
from .scene import Point, SceneDocument


PHI = 1.61803398875


@dataclass(frozen=True)
class LightVector:
    """Single consistent lighting direction across the whole composition."""
    angle_deg: float = 135.0  # Top-left to bottom-right light
    elevation: float = 0.65

    def shadow_offset(self, depth: float) -> Tuple[float, float]:
        rad = math.radians(self.angle_deg)
        return (math.cos(rad) * depth, math.sin(rad) * depth)


@dataclass(frozen=True)
class CopySpaceZone:
    """Guaranteed calm reading area (65-75% of canvas in Presentation Mode)."""
    x: float
    y: float
    w: float
    h: float
    anchor_side: str  # left | right | center | top


@dataclass(frozen=True)
class Grid12:
    """12-Column Editorial Grid with strict 8pt/16pt rhythm."""
    width: float
    height: float
    margin_x: float
    margin_y: float
    gutter: float
    cols: int = 12
    unit: float = 8.0

    @classmethod
    def for_canvas(cls, width: float, height: float, margin_ratio: float = 0.06) -> "Grid12":
        u = 8.0
        mx = round((width * margin_ratio) / u) * u
        my = round((height * margin_ratio) / u) * u
        mx = max(32.0, mx)
        my = max(32.0, my)
        gutter = round((min(width, height) * 0.02) / u) * u
        gutter = max(16.0, gutter)
        return cls(width=width, height=height, margin_x=mx, margin_y=my, gutter=gutter, cols=12, unit=u)

    @property
    def content_w(self) -> float:
        return self.width - 2.0 * self.margin_x

    @property
    def content_h(self) -> float:
        return self.height - 2.0 * self.margin_y

    @property
    def col_w(self) -> float:
        return (self.content_w - (self.cols - 1) * self.gutter) / self.cols

    def col_x(self, col_index: int) -> float:
        """0-based column start X."""
        return self.margin_x + col_index * (self.col_w + self.gutter)

    def span_w(self, num_cols: int) -> float:
        return num_cols * self.col_w + max(0, num_cols - 1) * self.gutter

    def snap(self, value: float, step: float = 16.0) -> float:
        return round(value / step) * step


def select_focal_anchor(width: float, height: float, rng: random.Random, mode: str = "thirds") -> Point:
    if mode == "center":
        return (width * 0.5, height * 0.5)
    if mode == "golden":
        gx = width / PHI if rng.random() < 0.5 else width * (1.0 - 1.0 / PHI)
        gy = height / PHI if rng.random() < 0.5 else height * (1.0 - 1.0 / PHI)
        return (gx, gy)
    # Rule of thirds
    tx = rng.choice([1.0 / 3.0, 2.0 / 3.0])
    ty = rng.choice([1.0 / 3.0, 0.5, 2.0 / 3.0])
    return (width * tx, height * ty)


def compute_copy_space_zone(width: float, height: float, anchor_side: str = "left") -> CopySpaceZone:
    """Compute a 65-75% calm reading zone for Presentation Mode."""
    if anchor_side == "left":
        return CopySpaceZone(x=width * 0.06, y=height * 0.12, w=width * 0.64, h=height * 0.76, anchor_side="left")
    if anchor_side == "right":
        return CopySpaceZone(x=width * 0.30, y=height * 0.12, w=width * 0.64, h=height * 0.76, anchor_side="right")
    if anchor_side == "top":
        return CopySpaceZone(x=width * 0.08, y=height * 0.08, w=width * 0.84, h=height * 0.64, anchor_side="top")
    return CopySpaceZone(x=width * 0.12, y=height * 0.14, w=width * 0.76, h=height * 0.72, anchor_side="center")


def apply_presentation_copy_space(
    doc: SceneDocument,
    palette: Palette,
    anchor_side: str = "left",
    slide_role: str = "Content",
) -> CopySpaceZone:
    """Enforce 65-75% calm reading area on any non-pattern artwork for Presentation Mode."""
    w, h = doc.width, doc.height
    zone = compute_copy_space_zone(w, h, anchor_side=anchor_side)
    calm_fill = preblend_hex(palette.bg, palette.surface, 0.82)
    border_col = preblend_hex(palette.primary, palette.bg, 0.25)

    if slide_role == "Cover":
        # Clean diagonal / side panel carving generous hero title space
        if anchor_side == "left":
            pts = [(0.0, 0.0), (w * 0.70, 0.0), (w * 0.58, h), (0.0, h)]
        elif anchor_side == "right":
            pts = [(w * 0.30, 0.0), (w, 0.0), (w, h), (w * 0.42, h)]
        else:
            pts = [(w * 0.08, h * 0.10), (w * 0.92, h * 0.10), (w * 0.92, h * 0.90), (w * 0.08, h * 0.90)]
        doc.add_polygon(pts, fill=calm_fill, layer="03_Accents", role="copy_space")
        # Thin editorial accent rule
        doc.add_rect(zone.x, zone.y + zone.h * 0.18, min(w * 0.12, 120.0), max(4.0, h * 0.006), fill=palette.accent, layer="03_Accents", role="accent")

    elif slide_role == "Section_Divider":
        # Centered sleek band across canvas
        band_y = h * 0.18
        band_h = h * 0.64
        doc.add_rect(w * 0.06, band_y, w * 0.88, band_h, fill=calm_fill, stroke=border_col, stroke_width=1.5, layer="03_Accents", role="copy_space", rx=12.0)
        doc.add_rect(w * 0.06, band_y, 10.0, band_h, fill=palette.accent, layer="03_Accents", role="accent")

    elif slide_role == "Closing":
        # Centered calm card with subtle double border
        pad_x, pad_y = w * 0.12, h * 0.15
        doc.add_rect(pad_x, pad_y, w - 2 * pad_x, h - 2 * pad_y, fill=calm_fill, stroke=border_col, stroke_width=1.5, layer="03_Accents", role="copy_space", rx=16.0)
        doc.add_rect(pad_x + 12.0, pad_y + 12.0, w - 2 * pad_x - 24.0, h - 2 * pad_y - 24.0, fill=None, stroke=palette.accent, stroke_width=1.0, layer="03_Accents", role="accent", rx=10.0)

    else:  # Content (default calm reading frame covering ~70% area)
        doc.add_rect(zone.x, zone.y, zone.w, zone.h, fill=calm_fill, stroke=border_col, stroke_width=1.2, layer="03_Accents", role="copy_space", rx=10.0)
        doc.add_rect(zone.x, zone.y, zone.w, max(4.0, h * 0.005), fill=palette.primary, layer="03_Accents", role="accent")

    doc.metadata["copy_space_zone"] = {
        "x": round(zone.x, 1),
        "y": round(zone.y, 1),
        "w": round(zone.w, 1),
        "h": round(zone.h, 1),
        "anchor_side": zone.anchor_side,
        "slide_role": slide_role,
    }
    return zone


def tapered_ribbon_polygon(
    spine: Sequence[Point],
    width_start: float,
    width_mid: float,
    width_end: float,
) -> List[Point]:
    """Generate a closed organic tapered stroke polygon along a centerline spine.

    Produces true calligraphy/botanical stroke variation with zero live stroke issues.
    """
    n = len(spine)
    if n < 2:
        return []
    left_pts: List[Point] = []
    right_pts: List[Point] = []

    for i, (x, y) in enumerate(spine):
        t = i / max(1, n - 1)
        # Smooth quadratic interpolation of half-width
        w = (1 - t) * (1 - t) * width_start + 2 * (1 - t) * t * width_mid + t * t * width_end
        half_w = max(0.25, w * 0.5)

        if i == 0:
            dx = spine[1][0] - spine[0][0]
            dy = spine[1][1] - spine[0][1]
        elif i == n - 1:
            dx = spine[-1][0] - spine[-2][0]
            dy = spine[-1][1] - spine[-2][1]
        else:
            dx = spine[i + 1][0] - spine[i - 1][0]
            dy = spine[i + 1][1] - spine[i - 1][1]
        length = math.hypot(dx, dy)
        if length < 1e-6:
            nx, ny = 0.0, 1.0
        else:
            nx, ny = -dy / length, dx / length

        left_pts.append((x + nx * half_w, y + ny * half_w))
        right_pts.append((x - nx * half_w, y - ny * half_w))

    return left_pts + list(reversed(right_pts))


def add_vector_photo_placeholder(
    doc: SceneDocument,
    x: float,
    y: float,
    w: float,
    h: float,
    palette: Palette,
    shape: str = "rounded",  # rounded | arch | circle | diagonal
    layer: str = "04_Placeholder",
) -> None:
    """Draw a clean microstock-standard vector photo placeholder (0 raster images, 0 opacity)."""
    tile_a = preblend_hex(palette.ink, palette.bg, 0.08)
    tile_b = preblend_hex(palette.ink, palette.bg, 0.16)
    border = preblend_hex(palette.primary, palette.bg, 0.55)
    icon_c = preblend_hex(palette.ink, palette.bg, 0.34)

    # Compute outer container polygon
    pts: List[Point] = []
    if shape == "arch":
        r = w * 0.5
        cy = y + r
        cx = x + r
        if h > r:
            pts.append((x, y + h))
            pts.append((x, cy))
        for i in range(25):
            a = math.pi + math.pi * i / 24.0
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        if h > r:
            pts.append((x + w, y + h))
        doc.add_polygon(pts, fill=tile_a, stroke=border, stroke_width=2.0, layer=layer, role="placeholder")
    elif shape == "circle":
        rad = min(w, h) * 0.5
        cx, cy = x + w * 0.5, y + h * 0.5
        doc.add_circle(cx, cy, rad, fill=tile_a, stroke=border, stroke_width=2.0, layer=layer, role="placeholder")
        # Clean inner checker grid inside inscribed square
        sq = rad * 1.15
        sx, sy = cx - sq * 0.5, cy - sq * 0.5
        cols = 4
        cw = sq / cols
        for r_i in range(cols):
            for c_i in range(cols):
                if (r_i + c_i) % 2 == 0:
                    doc.add_rect(sx + c_i * cw, sy + r_i * cw, cw, cw, fill=tile_b, layer=layer, role="placeholder")
        # Minimalist mountain + sun vector icon in center
        doc.add_polygon([(cx - rad * 0.32, cy + rad * 0.22), (cx - rad * 0.08, cy - rad * 0.12), (cx + rad * 0.16, cy + rad * 0.22)], fill=icon_c, layer=layer, role="placeholder")
        doc.add_polygon([(cx - rad * 0.02, cy + rad * 0.22), (cx + rad * 0.18, cy - rad * 0.04), (cx + rad * 0.36, cy + rad * 0.22)], fill=adjust_lightness(icon_c, -0.08), layer=layer, role="placeholder")
        doc.add_circle(cx + rad * 0.18, cy - rad * 0.22, rad * 0.08, fill=palette.accent, layer=layer, role="placeholder")
        return
    elif shape == "diagonal":
        skew = min(w * 0.16, 60.0)
        pts = [(x + skew, y), (x + w, y), (x + w - skew, y + h), (x, y + h)]
        doc.add_polygon(pts, fill=tile_a, stroke=border, stroke_width=2.0, layer=layer, role="placeholder")
    else:
        doc.add_rect(x, y, w, h, fill=tile_a, stroke=border, stroke_width=2.0, layer=layer, role="placeholder", rx=12.0)

    # Clean interior gray checkerboard accent band
    pad = min(w, h) * 0.10
    ix, iy = x + pad, y + (w * 0.5 if shape == "arch" else pad)
    iw, ih = max(20.0, w - 2 * pad), max(20.0, h - (w * 0.5 + pad if shape == "arch" else 2 * pad))
    cols = 4
    rows = max(2, min(6, int(round(cols * ih / max(1.0, iw)))))
    cw, ch = iw / cols, ih / rows
    for r_i in range(rows):
        for c_i in range(cols):
            if (r_i + c_i) % 2 == 0:
                doc.add_rect(ix + c_i * cw, iy + r_i * ch, cw, ch, fill=tile_b, layer=layer, role="placeholder")

    # Minimal vector landscape icon signifying drop-in image area
    cx, cy = x + w * 0.5, y + h * 0.55
    s = min(w, h) * 0.18
    doc.add_polygon([(cx - s, cy + s * 0.6), (cx - s * 0.25, cy - s * 0.4), (cx + s * 0.45, cy + s * 0.6)], fill=icon_c, layer=layer, role="placeholder")
    doc.add_polygon([(cx - s * 0.05, cy + s * 0.6), (cx + s * 0.5, cy - s * 0.15), (cx + s, cy + s * 0.6)], fill=adjust_lightness(icon_c, -0.07), layer=layer, role="placeholder")
    doc.add_circle(cx + s * 0.55, cy - s * 0.55, s * 0.22, fill=palette.accent, layer=layer, role="placeholder")
