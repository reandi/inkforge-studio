"""Pillar 3, Category 5: Pattern Seamless Garis, Labirin & Tekstur Cetak (5 Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List

from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import (
    add_toroidal_polygon,
    add_toroidal_polyline,
    drop_layout_instances,
    regular_polygon_points,
)
from ..core.scene import Point
from .base import GenerationContext, REGISTRY
from .p3_geo_classic import _tile_counts

PILLAR = "Pilar 3: Pattern Seamless"
CAT = "Garis, Labirin & Tekstur Cetak"


# 1. Truchet Tiles Kurva Tak Berujung (Endless Quarter-Arc Mazes)
@REGISTRY.register("p3_lp_01", "Pattern Truchet Tiles Kurva Tak Berujung", PILLAR, CAT, "seamless-truchet-endless-curves", is_seamless=True, supports_presentation=False)
def gen_pat_truchet(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([6, 8]))
    ctx.record_structure("p3_lp_01", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 251})

    cw, ch = w / cols, h / rows
    sw = min(cw, ch) * 0.22
    placements = drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)

    for idx, (px, py, fx, fy) in enumerate(placements):
        flip = ((rng.randrange(2) == 0) ^ (fx * fy < 0))
        x0, y0 = px - cw * 0.5, py - ch * 0.5
        x1, y1 = px + cw * 0.5, py + ch * 0.5
        rx, ry = cw * 0.5, ch * 0.5
        # Two smooth quarter-ellipses connecting tile edge midpoints (exact edge-tangent matching!)
        if not flip:
            arc1 = [(x0 + rx * math.cos(math.pi * 0.5 * k / 12), y0 + ry * math.sin(math.pi * 0.5 * k / 12)) for k in range(13)]
            arc2 = [(x1 - rx * math.cos(math.pi * 0.5 * k / 12), y1 - ry * math.sin(math.pi * 0.5 * k / 12)) for k in range(13)]
        else:
            arc1 = [(x1 - rx * math.cos(math.pi * 0.5 * k / 12), y0 + ry * math.sin(math.pi * 0.5 * k / 12)) for k in range(13)]
            arc2 = [(x0 + rx * math.cos(math.pi * 0.5 * k / 12), y1 - ry * math.sin(math.pi * 0.5 * k / 12)) for k in range(13)]
        add_toroidal_polyline(doc, arc1, stroke=pal.primary, stroke_width=sw, layer="02_Main_Artwork")
        add_toroidal_polyline(doc, arc2, stroke=pal.secondary if idx % 2 == 0 else pal.primary, stroke_width=sw, layer="02_Main_Artwork")
        add_toroidal_polyline(doc, arc1, stroke=pal.accent, stroke_width=sw * 0.28, layer="03_Accents")
        add_toroidal_polyline(doc, arc2, stroke=pal.accent, stroke_width=sw * 0.28, layer="03_Accents")


# 2. Anyaman Celtic (Seamless Celtic Knotwork Interlace)
@REGISTRY.register("p3_lp_02", "Pattern Anyaman Celtic", PILLAR, CAT, "seamless-celtic-interlace", is_seamless=True, supports_presentation=False)
def gen_pat_celtic(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_lp_02", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 241})

    cw, ch = w / cols, h / rows
    sw = min(cw, ch) * 0.16
    for px, py, fx, fy in drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout):
        hw, hh = cw * 0.5, ch * 0.5
        # Over-under diagonal braided ribbons with dark outline gap creating true Celtic knot illusion
        d1 = [(px - hw, py - hh), (px + hw, py + hh)]
        d2 = [(px - hw, py + hh), (px + hw, py - hh)]
        # Under-pass
        add_toroidal_polyline(doc, d1, stroke=pal.bg, stroke_width=sw + 6, layer="02_Main_Artwork")
        add_toroidal_polyline(doc, d1, stroke=pal.primary, stroke_width=sw, layer="02_Main_Artwork")
        # Over-pass
        add_toroidal_polyline(doc, d2, stroke=pal.bg, stroke_width=sw + 6, layer="02_Main_Artwork")
        add_toroidal_polyline(doc, d2, stroke=pal.secondary, stroke_width=sw, layer="02_Main_Artwork")
        # Central golden Celtic diamond loop
        loop = regular_polygon_points(px, py, min(cw, ch) * 0.24, 4)
        add_toroidal_polygon(doc, loop, fill=None, stroke=pal.accent, stroke_width=sw * 0.45, layer="03_Accents")


# 3. Halftone Geometris (Periodic Modulated Dot Matrix)
@REGISTRY.register("p3_lp_03", "Pattern Halftone Geometris", PILLAR, CAT, "seamless-geometric-halftone", is_seamless=True, supports_presentation=False)
def gen_pat_halftone(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([10, 12]))
    shape = rng.choice(["circle", "diamond"])
    ctx.record_structure("p3_lp_03", {"cols": cols, "rows": rows, "shape": shape, "drop": ctx.drop_layout, "s": ctx.seed % 239})

    cw, ch = w / cols, h / rows
    max_r = min(cw, ch) * 0.44
    for px, py, fx, fy in drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout):
        # Strictly periodic radius modulation over [0, w] x [0, h]
        u = px / w
        v = py / h
        mod = 0.5 + 0.5 * math.sin(math.tau * u) * math.cos(math.tau * v)
        r = max_r * (0.24 + 0.76 * mod)
        col = preblend_hex(pal.primary, pal.accent, mod)
        pts = regular_polygon_points(px, py, r, 16 if shape == "circle" else 4)
        add_toroidal_polygon(doc, pts, fill=col, layer="02_Main_Artwork")


# 4. Memphis Retro (80s/90s Geometric Squiggles, Triangles & Dots)
@REGISTRY.register("p3_lp_04", "Pattern Memphis Retro", PILLAR, CAT, "seamless-memphis-retro", is_seamless=True, supports_presentation=False)
def gen_pat_memphis(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_lp_04", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 233})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.24
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        kind = idx % 4
        if kind == 0:
            # Offset triangle + ink outline
            tri = regular_polygon_points(px, py, r * 1.1, 3, 0.4 * fx)
            add_toroidal_polygon(doc, [(x + 8, y + 8) for x, y in tri], fill=pal.accent, layer="02_Main_Artwork")
            add_toroidal_polygon(doc, tri, fill=None, stroke=pal.ink, stroke_width=2.6, layer="03_Accents")
        elif kind == 1:
            # Zigzag lightning squiggle
            zig = [(px + (k - 2) * r * 0.45 * fx, py + (r * 0.35 if k % 2 == 0 else -r * 0.35) * fy) for k in range(5)]
            add_toroidal_polyline(doc, zig, stroke=pal.primary, stroke_width=4.5, layer="02_Main_Artwork")
        elif kind == 2:
            # Striped pill capsule
            pill = regular_polygon_points(px, py, r * 0.85, 18)
            add_toroidal_polygon(doc, pill, fill=pal.secondary, stroke=pal.ink, stroke_width=2.2, layer="02_Main_Artwork")
        else:
            # Cross + confetti dots
            add_toroidal_polyline(doc, [(px - r * 0.7, py), (px + r * 0.7, py)], stroke=pal.ink, stroke_width=4.5, layer="02_Main_Artwork")
            add_toroidal_polyline(doc, [(px, py - r * 0.7), (px, py + r * 0.7)], stroke=pal.ink, stroke_width=4.5, layer="02_Main_Artwork")
            add_toroidal_polygon(doc, regular_polygon_points(px + r * 0.7 * fx, py - r * 0.7 * fy, r * 0.24, 12), fill=pal.accent, layer="03_Accents")


# 5. Confetti Geometris
@REGISTRY.register("p3_lp_05", "Pattern Confetti Geometris", PILLAR, CAT, "seamless-geometric-confetti", is_seamless=True, supports_presentation=False)
def gen_pat_confetti(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([6, 8]))
    ctx.record_structure("p3_lp_05", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 229})

    cw, ch = w / cols, h / rows
    cols_p = [pal.primary, pal.secondary, pal.accent, pal.ink]
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        jx = rng.uniform(-cw * 0.22, cw * 0.22) * fx
        jy = rng.uniform(-ch * 0.22, ch * 0.22) * fy
        cx, cy = px + jx, py + jy
        rot = rng.uniform(0, math.tau)
        col = cols_p[idx % len(cols_p)]
        shape_i = idx % 3
        if shape_i == 0:
            # Tilted confetti rectangle strip
            rw, rh = cw * 0.28, ch * 0.10
            ca, sa = math.cos(rot), math.sin(rot)
            pts = [(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca) for dx, dy in ((-rw, -rh), (rw, -rh), (rw, rh), (-rw, rh))]
            add_toroidal_polygon(doc, pts, fill=col, layer="02_Main_Artwork")
        elif shape_i == 1:
            add_toroidal_polygon(doc, regular_polygon_points(cx, cy, min(cw, ch) * 0.16, 3, rot), fill=col, layer="02_Main_Artwork")
        else:
            add_toroidal_polygon(doc, regular_polygon_points(cx, cy, min(cw, ch) * 0.13, 14), fill=col, layer="02_Main_Artwork")
