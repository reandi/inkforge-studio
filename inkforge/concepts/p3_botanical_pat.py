"""Pillar 3, Category 4: Pattern Seamless Botani & Flora Sambung (5 Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List

from ..core.color import adjust_lightness
from ..core.geometry import (
    add_toroidal_polygon,
    add_toroidal_polyline,
    drop_layout_instances,
    regular_polygon_points,
    transform_points,
)
from ..core.scene import Point
from .base import GenerationContext, REGISTRY
from .p1_botanical import _leaf_polygon
from .p3_geo_classic import _tile_counts

PILLAR = "Pilar 3: Pattern Seamless"
CAT = "Botani & Flora Sambung"


# 1. Daun Tropis Sambung
@REGISTRY.register("p3_bt_01", "Pattern Daun Tropis Sambung", PILLAR, CAT, "seamless-tropical-leaves", is_seamless=True, supports_presentation=False)
def gen_pat_tropical(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_bt_01", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 277})

    cw, ch = w / cols, h / rows
    llen = min(cw, ch) * 0.62
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        ang = (-0.55 if idx % 2 == 0 else 0.75) * fx
        leaf = _leaf_polygon(px - math.cos(ang) * llen * 0.45, py - math.sin(ang) * llen * 0.45, llen, llen * 0.44, ang, 0.12 * fy)
        col = pal.primary if idx % 3 != 0 else pal.secondary
        add_toroidal_polygon(doc, leaf, fill=col, stroke=pal.bg, stroke_width=2.0, layer="02_Main_Artwork")
        # Central leaf midrib
        add_toroidal_polyline(doc, [(px - math.cos(ang) * llen * 0.45, py - math.sin(ang) * llen * 0.45), (px + math.cos(ang) * llen * 0.45, py + math.sin(ang) * llen * 0.45)], stroke=pal.accent, stroke_width=1.6, layer="03_Accents")


# 2. Pakis Rambat (Trailing Fern Seamless)
@REGISTRY.register("p3_bt_02", "Pattern Pakis Rambat", PILLAR, CAT, "seamless-trailing-fern", is_seamless=True, supports_presentation=False)
def gen_pat_trailing_fern(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_bt_02", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 271})

    cw, ch = w / cols, h / rows
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        stem: List[Point] = [(px + math.sin(k * 0.8) * cw * 0.08 * fx, py + (k / 6.0 - 0.5) * ch * 0.92 * fy) for k in range(7)]
        add_toroidal_polyline(doc, stem, stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork")
        for k in range(1, 6):
            sx, sy = stem[k]
            for side in (-1.0, 1.0):
                leaf = _leaf_polygon(sx, sy, cw * 0.24, cw * 0.08, side * 0.72 * fx - math.pi * 0.5 * fy)
                add_toroidal_polygon(doc, leaf, fill=pal.primary if (k + idx) % 2 == 0 else pal.secondary, layer="02_Main_Artwork")


# 3. Ranting Zaitun (Seamless Olive Twigs)
@REGISTRY.register("p3_bt_03", "Pattern Ranting Zaitun Sambung", PILLAR, CAT, "seamless-olive-twigs", is_seamless=True, supports_presentation=False)
def gen_pat_olive_twigs(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_bt_03", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 269})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.36
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        p0 = (px - r * 0.75 * fx, py + r * 0.75 * fy)
        p1 = (px + r * 0.75 * fx, py - r * 0.75 * fy)
        add_toroidal_polyline(doc, [p0, p1], stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork")
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        for t in (0.25, 0.55, 0.82):
            sx = p0[0] + (p1[0] - p0[0]) * t
            sy = p0[1] + (p1[1] - p0[1]) * t
            for side in (-1.0, 1.0):
                leaf = _leaf_polygon(sx, sy, r * 0.55, r * 0.18, ang + side * 0.65)
                add_toroidal_polygon(doc, leaf, fill=pal.primary if side > 0 else pal.secondary, layer="02_Main_Artwork")
        # Olive fruit accent
        berry = regular_polygon_points(px + r * 0.25 * fx, py + r * 0.12 * fy, r * 0.13, 14)
        add_toroidal_polygon(doc, berry, fill=pal.accent, stroke=pal.ink, stroke_width=1.0, layer="03_Accents")


# 4. Bunga Minimalis Line-Art
@REGISTRY.register("p3_bt_04", "Pattern Bunga Minimalis Line-Art", PILLAR, CAT, "seamless-minimalist-lineart-flowers", is_seamless=True, supports_presentation=False)
def gen_pat_lineart_flowers(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_bt_04", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 263})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.34
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        n_pet = 6 if idx % 2 == 0 else 5
        for p in range(n_pet):
            a = math.tau * p / n_pet + 0.2 * fx
            petal = _leaf_polygon(px, py, r, r * 0.44, a)
            add_toroidal_polygon(doc, petal, fill=pal.surface if p % 2 == 0 else None, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
        center = regular_polygon_points(px, py, r * 0.22, 16)
        add_toroidal_polygon(doc, center, fill=pal.accent, stroke=pal.ink, stroke_width=1.5, layer="03_Accents")


# 5. Flora Scandinavian (Folk Geometric Tulip & Foliage)
@REGISTRY.register("p3_bt_05", "Pattern Flora Scandinavian", PILLAR, CAT, "seamless-scandinavian-flora", is_seamless=True, supports_presentation=False)
def gen_pat_scandinavian(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_bt_05", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 257})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.38
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        # Symmetric Scandinavian folk tulip silhouette + paired folk leaves
        tulip = [
            (px, py + r * 0.15 * fy),
            (px - r * 0.42 * fx, py - r * 0.15 * fy),
            (px - r * 0.36 * fx, py - r * 0.65 * fy),
            (px - r * 0.12 * fx, py - r * 0.38 * fy),
            (px, py - r * 0.72 * fy),
            (px + r * 0.12 * fx, py - r * 0.38 * fy),
            (px + r * 0.36 * fx, py - r * 0.65 * fy),
            (px + r * 0.42 * fx, py - r * 0.15 * fy),
        ]
        add_toroidal_polygon(doc, tulip, fill=pal.accent if idx % 2 == 0 else pal.primary, layer="02_Main_Artwork")
        add_toroidal_polyline(doc, [(px, py + r * 0.15 * fy), (px, py + r * 0.85 * fy)], stroke=pal.ink, stroke_width=2.6, layer="02_Main_Artwork")
        for side in (-1.0, 1.0):
            leaf = _leaf_polygon(px, py + r * 0.62 * fy, r * 0.58, r * 0.22, -math.pi * 0.5 * fy + side * 0.82 * fx)
            add_toroidal_polygon(doc, leaf, fill=pal.secondary, layer="02_Main_Artwork")
        # Folk polka dot accents
        dot = regular_polygon_points(px, py - r * 0.88 * fy, r * 0.09, 12)
        add_toroidal_polygon(doc, dot, fill=pal.ink, layer="03_Accents")
