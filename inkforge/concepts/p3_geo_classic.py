"""Pillar 3, Category 1: Pattern Seamless Geometris & Simetri Klasik (7 Sub-Concepts).

Every pattern supports all 5 textile drop layouts (Full-Drop, Half-Drop, Half-Brick,
Hexagonal/Diamond, Mirror/Kaleidoscope) with exact 3x3 Toroidal Wrap + Artboard Clipping.
"""

from __future__ import annotations

import math
from typing import List

from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import (
    add_toroidal_polygon,
    add_toroidal_polyline,
    drop_layout_instances,
    regular_polygon_points,
    star_polygon_points,
    transform_points,
)
from ..core.scene import Point
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 3: Pattern Seamless"
CAT = "Geometris & Simetri Klasik"


def _tile_counts(w: float, h: float, base_n: int) -> tuple[int, int]:
    cols = base_n if base_n % 2 == 0 else base_n + 1
    rows = max(2, int(round(cols * h / w)))
    if rows % 2 != 0:
        rows += 1
    return cols, rows


# 1. Art Deco Kipas (Art Deco Scallop Fan)
@REGISTRY.register("p3_gc_01", "Pattern Art Deco Kipas", PILLAR, CAT, "seamless-art-deco-fan", is_seamless=True, supports_presentation=False)
def gen_pat_art_deco_fan(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_gc_01", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 389})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.56
    placements = drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)

    for px, py, fx, fy in placements:
        # Layered concentric fan wedges
        for ring_i, (rf, col) in enumerate(((1.0, pal.primary), (0.76, pal.surface), (0.52, pal.accent), (0.28, pal.secondary))):
            pts: List[Point] = [(px, py + r * 0.35 * fy)]
            for k in range(17):
                a = math.pi + math.pi * k / 16.0
                lx = r * rf * math.cos(a) * fx
                ly = r * rf * math.sin(a) * fy + r * 0.35 * fy
                pts.append((px + lx, py + ly))
            add_toroidal_polygon(doc, pts, fill=col, stroke=pal.ink, stroke_width=1.4, layer="02_Main_Artwork")
        # Radiating fan ribs
        for k in range(1, 6):
            a = math.pi + math.pi * k / 6.0
            add_toroidal_polyline(doc, [(px, py + r * 0.35 * fy), (px + r * math.cos(a) * fx, py + r * math.sin(a) * fy + r * 0.35 * fy)], stroke=pal.ink, stroke_width=1.2, layer="03_Accents")


# 2. Bintang Maroko (Girih 8-Fold Islamic Star)
@REGISTRY.register("p3_gc_02", "Pattern Bintang Maroko (Girih)", PILLAR, CAT, "seamless-moroccan-girih-star", is_seamless=True, supports_presentation=False)
def gen_pat_moroccan_star(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_gc_02", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 383})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.46
    for px, py, fx, fy in drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout):
        outer = star_polygon_points(px, py, r, r * 0.46, 8, 0.0)
        outer = transform_points(outer, scale_x=fx, scale_y=fy, origin=(px, py))
        add_toroidal_polygon(doc, outer, fill=pal.primary, stroke=pal.bg, stroke_width=2.6, layer="02_Main_Artwork")
        inner = star_polygon_points(px, py, r * 0.55, r * 0.26, 8, math.pi / 8)
        inner = transform_points(inner, scale_x=fx, scale_y=fy, origin=(px, py))
        add_toroidal_polygon(doc, inner, fill=pal.accent, stroke=pal.ink, stroke_width=1.2, layer="03_Accents")
        # Connecting Girih corner kites
        for k in range(4):
            a = math.pi * 0.25 + k * math.pi * 0.5
            kx, ky = px + r * 0.92 * math.cos(a) * fx, py + r * 0.92 * math.sin(a) * fy
            kite = regular_polygon_points(kx, ky, r * 0.22, 4, a)
            add_toroidal_polygon(doc, kite, fill=pal.secondary, stroke=pal.bg, stroke_width=1.6, layer="02_Main_Artwork")


# 3. Ogee Berlian
@REGISTRY.register("p3_gc_03", "Pattern Ogee Berlian", PILLAR, CAT, "seamless-ogee-diamond", is_seamless=True, supports_presentation=False)
def gen_pat_ogee(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_gc_03", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 379})

    cw, ch = w / cols, h / rows
    rx, ry = cw * 0.48, ch * 0.52
    for px, py, fx, fy in drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout):
        # Smooth S-curved Ogee lantern outline
        pts: List[Point] = []
        steps = 28
        for s in range(steps):
            t = s / steps
            a = t * math.tau
            sx = math.sin(a) * (0.72 + 0.28 * math.cos(2 * a)) * rx * fx
            sy = -math.cos(a) * ry * fy
            pts.append((px + sx, py + sy))
        add_toroidal_polygon(doc, pts, fill=pal.surface, stroke=pal.primary, stroke_width=3.2, layer="02_Main_Artwork")
        inner = [(px + (x - px) * 0.62, py + (y - py) * 0.62) for x, y in pts]
        add_toroidal_polygon(doc, inner, fill=pal.primary, stroke=pal.accent, stroke_width=1.6, layer="02_Main_Artwork")
        add_toroidal_polygon(doc, regular_polygon_points(px, py, min(rx, ry) * 0.20, 4), fill=pal.accent, layer="03_Accents")


# 4. Chevron / Herringbone
@REGISTRY.register("p3_gc_04", "Pattern Chevron & Herringbone", PILLAR, CAT, "seamless-chevron-herringbone", is_seamless=True, supports_presentation=False)
def gen_pat_chevron(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6, 8]))
    ctx.record_structure("p3_gc_04", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 373})

    cw, ch = w / cols, h / rows
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        hw, hh = cw * 0.50, ch * 0.34
        # Crisp herringbone chevron bar
        chev = [
            (px - hw * fx, py + hh * 0.5 * fy),
            (px, py - hh * 0.8 * fy),
            (px + hw * fx, py + hh * 0.5 * fy),
            (px + hw * fx, py + hh * 1.15 * fy),
            (px, py - hh * 0.15 * fy),
            (px - hw * fx, py + hh * 1.15 * fy),
        ]
        col = [pal.primary, pal.secondary, pal.accent][idx % 3]
        add_toroidal_polygon(doc, chev, fill=col, stroke=pal.bg, stroke_width=1.6, layer="02_Main_Artwork")


# 5. Mid-Century Modern
@REGISTRY.register("p3_gc_05", "Pattern Mid-Century Modern", PILLAR, CAT, "seamless-mid-century-modern", is_seamless=True, supports_presentation=False)
def gen_pat_midcentury(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_gc_05", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 367})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.42
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        # Atomic starburst + boomerang semicircle
        semi = [(px - r * fx, py)] + [(px + r * math.cos(math.pi - math.pi * k / 16) * fx, py - r * math.sin(math.pi * k / 16) * fy) for k in range(17)]
        add_toroidal_polygon(doc, semi, fill=pal.primary if idx % 2 == 0 else pal.secondary, layer="02_Main_Artwork")
        star = star_polygon_points(px, py + r * 0.42 * fy, r * 0.34, r * 0.08, 8)
        add_toroidal_polygon(doc, star, fill=pal.accent, layer="03_Accents")
        dot_poly = regular_polygon_points(px + r * 0.58 * fx, py + r * 0.45 * fy, r * 0.16, 16)
        add_toroidal_polygon(doc, dot_poly, fill=pal.ink, layer="03_Accents")


# 6. Bauhaus Tile
@REGISTRY.register("p3_gc_06", "Pattern Bauhaus Tile", PILLAR, CAT, "seamless-bauhaus-tile", is_seamless=True, supports_presentation=False)
def gen_pat_bauhaus_tile(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_gc_06", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 359})

    cw, ch = w / cols, h / rows
    hw, hh = cw * 0.48, ch * 0.48
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        # Tile cell square + diagonal split + quarter circle
        box = [(px - hw, py - hh), (px + hw, py - hh), (px + hw, py + hh), (px - hw, py + hh)]
        add_toroidal_polygon(doc, box, fill=pal.surface, stroke=pal.bg, stroke_width=2.0, layer="02_Main_Artwork")
        tri = [(px - hw * fx, py - hh * fy), (px + hw * fx, py - hh * fy), (px - hw * fx, py + hh * fy)]
        add_toroidal_polygon(doc, tri, fill=pal.primary if idx % 2 == 0 else pal.secondary, layer="02_Main_Artwork")
        circ = regular_polygon_points(px + hw * 0.32 * fx, py + hh * 0.32 * fy, min(hw, hh) * 0.46, 20)
        add_toroidal_polygon(doc, circ, fill=pal.accent, layer="03_Accents")


# 7. Op-Art Kinetik Sambung (Seamless Periodic Optical Wave)
@REGISTRY.register("p3_gc_07", "Pattern Op-Art Kinetik Sambung", PILLAR, CAT, "seamless-kinetic-op-art", is_seamless=True, supports_presentation=False)
def gen_pat_op_art(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_gc_07", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 353})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.48
    for px, py, fx, fy in drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout):
        # Concentric eccentric optical target rings
        for k in range(5, 0, -1):
            frac = k / 5.0
            off = (1.0 - frac) * r * 0.22
            pts = regular_polygon_points(px + off * fx, py + off * fy, r * frac, 24)
            col = pal.ink if k % 2 == 1 else (pal.accent if k == 2 else pal.bg)
            add_toroidal_polygon(doc, pts, fill=col, layer="02_Main_Artwork")
