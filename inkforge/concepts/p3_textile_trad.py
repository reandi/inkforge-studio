"""Pillar 3, Category 2: Pattern Seamless Tekstil, Anyaman & Tradisional (6 Sub-Concepts).

Supports all 5 drop layouts + exact 3x3 Toroidal Wrap. Includes authentic Indonesian Batik
Geometris (Kawung, Parang, Truntum), Japanese Seigaiha & Asanoha, Tartan, Houndstooth, Basketweave.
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
    transform_points,
)
from ..core.scene import Point
from .base import GenerationContext, REGISTRY
from .p3_geo_classic import _tile_counts

PILLAR = "Pilar 3: Pattern Seamless"
CAT = "Tekstil, Anyaman & Tradisional"


# 1. Tartan / Plaid
@REGISTRY.register("p3_tx_01", "Pattern Tartan & Plaid", PILLAR, CAT, "seamless-tartan-plaid", is_seamless=True, supports_presentation=False)
def gen_pat_tartan(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_tx_01", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 349})

    cw, ch = w / cols, h / rows
    c_h = preblend_hex(pal.primary, pal.bg, 0.55)
    c_v = preblend_hex(pal.secondary, pal.bg, 0.55)
    c_cross = preblend_hex(pal.primary, pal.secondary, 0.5)

    for px, py, fx, fy in drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout):
        bw, bh = cw * 0.32, ch * 0.32
        # Horizontal stripe segment + vertical stripe segment + woven intersection
        h_bar = [(px - cw * 0.5, py - bh * 0.5), (px + cw * 0.5, py - bh * 0.5), (px + cw * 0.5, py + bh * 0.5), (px - cw * 0.5, py + bh * 0.5)]
        v_bar = [(px - bw * 0.5, py - ch * 0.5), (px + bw * 0.5, py - ch * 0.5), (px + bw * 0.5, py + ch * 0.5), (px - bw * 0.5, py + ch * 0.5)]
        cross = [(px - bw * 0.5, py - bh * 0.5), (px + bw * 0.5, py - bh * 0.5), (px + bw * 0.5, py + bh * 0.5), (px - bw * 0.5, py + bh * 0.5)]
        add_toroidal_polygon(doc, h_bar, fill=c_h, layer="02_Main_Artwork")
        add_toroidal_polygon(doc, v_bar, fill=c_v, layer="02_Main_Artwork")
        add_toroidal_polygon(doc, cross, fill=c_cross, layer="02_Main_Artwork")
        # Fine accent overcheck threads
        add_toroidal_polyline(doc, [(px - cw * 0.5, py), (px + cw * 0.5, py)], stroke=pal.accent, stroke_width=2.2, layer="03_Accents")
        add_toroidal_polyline(doc, [(px, py - ch * 0.5), (px, py + ch * 0.5)], stroke=pal.accent, stroke_width=2.2, layer="03_Accents")


# 2. Houndstooth
@REGISTRY.register("p3_tx_02", "Pattern Houndstooth", PILLAR, CAT, "seamless-houndstooth", is_seamless=True, supports_presentation=False)
def gen_pat_houndstooth(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_tx_02", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 347})

    cw, ch = w / cols, h / rows
    # Canonical 12-vertex interlocking houndstooth tooth normalized to [-0.5, 0.5]
    unit_tooth: List[Point] = [
        (-0.5, -0.5), (0.0, -0.5), (0.0, -0.25), (0.25, -0.5), (0.5, -0.5),
        (0.0, 0.0), (0.5, 0.0), (0.5, 0.25), (0.25, 0.5), (0.0, 0.5),
        (0.0, 0.0), (-0.5, 0.5), (-0.5, 0.25), (-0.25, 0.0), (-0.5, 0.0),
    ]
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        pts = [(px + ux * cw * fx, py + uy * ch * fy) for ux, uy in unit_tooth]
        add_toroidal_polygon(doc, pts, fill=pal.ink if idx % 2 == 0 else pal.primary, layer="02_Main_Artwork")


# 3. Basketweave Anyaman
@REGISTRY.register("p3_tx_03", "Pattern Basketweave Anyaman", PILLAR, CAT, "seamless-basketweave", is_seamless=True, supports_presentation=False)
def gen_pat_basketweave(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_tx_03", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 337})

    cw, ch = w / cols, h / rows
    for idx, (px, py, fx, fy) in enumerate(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)):
        hw, hh = cw * 0.48, ch * 0.48
        # 2x2 woven sub-blocks: top-left & bottom-right horizontal slats; top-right & bottom-left vertical slats
        for sx, sy, horiz in ((-0.5, -0.5, True), (0.5, -0.5, False), (-0.5, 0.5, False), (0.5, 0.5, True)):
            bx, by = px + sx * hw * fx, py + sy * hh * fy
            bw, bh = hw * 0.92, hh * 0.92
            for k in range(3):
                t = (k - 1) * 0.32
                if horiz:
                    rect = [(bx - bw * 0.48, by + (t - 0.13) * bh), (bx + bw * 0.48, by + (t - 0.13) * bh), (bx + bw * 0.48, by + (t + 0.13) * bh), (bx - bw * 0.48, by + (t + 0.13) * bh)]
                    col = pal.primary if k != 1 else pal.accent
                else:
                    rect = [(bx + (t - 0.13) * bw, by - bh * 0.48), (bx + (t + 0.13) * bw, by - bh * 0.48), (bx + (t + 0.13) * bw, by + bh * 0.48), (bx + (t - 0.13) * bw, by + bh * 0.48)]
                    col = pal.secondary if k != 1 else adjust_lightness(pal.primary, 0.12)
                add_toroidal_polygon(doc, rect, fill=col, stroke=pal.ink, stroke_width=1.0, layer="02_Main_Artwork")


# 4. Seigaiha Ombak Jepang
@REGISTRY.register("p3_tx_04", "Pattern Seigaiha Ombak Jepang", PILLAR, CAT, "seamless-seigaiha-waves", is_seamless=True, supports_presentation=False)
def gen_pat_seigaiha(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_tx_04", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 331})

    cw, ch = w / cols, h / rows
    r = max(cw, ch) * 0.56
    # Draw row by row from top to bottom for authentic overlapping fish-scale waves
    placements = sorted(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout), key=lambda p: p[1])
    for px, py, fx, fy in placements:
        for k, col in ((1.0, pal.primary), (0.80, pal.bg), (0.60, pal.secondary), (0.40, pal.bg), (0.22, pal.accent)):
            poly = regular_polygon_points(px, py, r * k, 28)
            add_toroidal_polygon(doc, poly, fill=col, stroke=pal.ink if k == 1.0 else None, stroke_width=1.2 if k == 1.0 else 0.0, layer="02_Main_Artwork")


# 5. Asanoha Bintang Jepang (Hemp Leaf Geometric Lattice)
@REGISTRY.register("p3_tx_05", "Pattern Asanoha Bintang Jepang", PILLAR, CAT, "seamless-asanoha-japanese-star", is_seamless=True, supports_presentation=False)
def gen_pat_asanoha(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_tx_05", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 317})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.50
    for px, py, fx, fy in drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout):
        # 6-point hexagonal Asanoha hemp-leaf subdivided into 18 kite facets
        for k in range(6):
            a0 = math.tau * k / 6.0
            a1 = math.tau * (k + 1) / 6.0
            am = 0.5 * (a0 + a1)
            p_out0 = (px + r * math.cos(a0) * fx, py + r * math.sin(a0) * fy)
            p_out1 = (px + r * math.cos(a1) * fx, py + r * math.sin(a1) * fy)
            p_mid = (px + r * 0.54 * math.cos(am) * fx, py + r * 0.54 * math.sin(am) * fy)
            add_toroidal_polygon(doc, [(px, py), p_out0, p_mid], fill=pal.primary if k % 2 == 0 else pal.secondary, stroke=pal.bg, stroke_width=2.0, layer="02_Main_Artwork")
            add_toroidal_polygon(doc, [(px, py), p_mid, p_out1], fill=adjust_lightness(pal.primary if k % 2 == 0 else pal.secondary, 0.12), stroke=pal.bg, stroke_width=2.0, layer="02_Main_Artwork")
            add_toroidal_polygon(doc, [p_out0, p_out1, p_mid], fill=pal.accent if k % 3 == 0 else pal.surface, stroke=pal.bg, stroke_width=2.0, layer="02_Main_Artwork")


# 6. Batik Geometris (Kawung, Parang, Truntum)
@REGISTRY.register("p3_tx_06", "Pattern Batik Geometris (Kawung, Parang, Truntum)", PILLAR, CAT, "seamless-batik-geometris", is_seamless=True, supports_presentation=False)
def gen_pat_batik(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    motif = rng.choice(["kawung", "parang", "truntum"])
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_tx_06", {"motif": motif, "cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 313})

    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.44
    placements = drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout)

    for px, py, fx, fy in placements:
        if motif == "kawung":
            # Authentic 4-lobe palm fruit Kawung rosette + central diamond isen-isen
            for k in range(4):
                a = math.pi * 0.25 + k * math.pi * 0.5
                lx = px + r * 0.54 * math.cos(a) * fx
                ly = py + r * 0.54 * math.sin(a) * fy
                # Elliptical lobe polygon rotated along diagonal
                lobe: List[Point] = []
                for s in range(20):
                    t = math.tau * s / 20
                    ex, ey = r * 0.50 * math.cos(t), r * 0.26 * math.sin(t)
                    ca, sa = math.cos(a), math.sin(a)
                    lobe.append((lx + (ex * ca - ey * sa) * fx, ly + (ex * sa + ey * ca) * fy))
                add_toroidal_polygon(doc, lobe, fill=pal.primary, stroke=pal.ink, stroke_width=1.4, layer="02_Main_Artwork")
                # Cecek (classic twin dot inside each Kawung lobe)
                add_toroidal_polygon(doc, regular_polygon_points(lx, ly, r * 0.08, 12), fill=pal.accent, layer="03_Accents")
            add_toroidal_polygon(doc, regular_polygon_points(px, py, r * 0.22, 4), fill=pal.accent, stroke=pal.ink, stroke_width=1.3, layer="03_Accents")

        elif motif == "parang":
            # Diagonal Parang S-blade motif with mlinjon diamond connectors
            pts: List[Point] = []
            for s in range(24):
                u = s / 23.0
                sx = (u - 0.5) * cw * 0.85 * fx
                sy = ((u - 0.5) * ch * 0.85 + math.sin(u * math.tau) * ch * 0.16) * fy
                pts.append((px + sx, py + sy))
            add_toroidal_polyline(doc, pts, stroke=pal.primary, stroke_width=r * 0.34, layer="02_Main_Artwork")
            add_toroidal_polyline(doc, pts, stroke=pal.accent, stroke_width=r * 0.10, layer="03_Accents")
            add_toroidal_polygon(doc, regular_polygon_points(px + cw * 0.32 * fx, py - ch * 0.32 * fy, r * 0.18, 4), fill=pal.secondary, stroke=pal.ink, stroke_width=1.2, layer="03_Accents")

        else:  # truntum
            # 8-petal jasmine star blossom Truntum with surrounding cecek dots
            for k in range(8):
                a = math.tau * k / 8.0
                p1 = (px + r * 0.18 * math.cos(a - 0.22) * fx, py + r * 0.18 * math.sin(a - 0.22) * fy)
                p2 = (px + r * 0.72 * math.cos(a) * fx, py + r * 0.72 * math.sin(a) * fy)
                p3 = (px + r * 0.18 * math.cos(a + 0.22) * fx, py + r * 0.18 * math.sin(a + 0.22) * fy)
                add_toroidal_polygon(doc, [(px, py), p1, p2, p3], fill=pal.primary if k % 2 == 0 else pal.secondary, stroke=pal.ink, stroke_width=1.0, layer="02_Main_Artwork")
            add_toroidal_polygon(doc, regular_polygon_points(px, py, r * 0.14, 14), fill=pal.accent, layer="03_Accents")
            for k in range(4):
                a = math.pi * 0.25 + k * math.pi * 0.5
                add_toroidal_polygon(doc, regular_polygon_points(px + r * 0.88 * math.cos(a), py + r * 0.88 * math.sin(a), r * 0.08, 10), fill=pal.accent, layer="03_Accents")
