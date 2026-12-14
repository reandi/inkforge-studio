"""Pillar 3, Category 3: Pattern Seamless Organik, Mineral & Alam (5 Sub-Concepts).

Includes Poisson-Disk Sampling Terrazzo (strictly non-overlapping), Periodic Marble,
Toroidal Seamless Voronoi Cells, Organic Scales, and Periodic Topographic Waves.
"""

from __future__ import annotations

import math
from typing import List, Tuple

import numpy as np

from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import (
    add_toroidal_polygon,
    add_toroidal_polyline,
    drop_layout_instances,
    poisson_disk_samples,
    regular_polygon_points,
)
from ..core.scene import Point
from .base import GenerationContext, REGISTRY
from .p1_abstract_fluid import _marching_squares_contours
from .p3_geo_classic import _tile_counts

PILLAR = "Pilar 3: Pattern Seamless"
CAT = "Organik, Mineral & Alam"


# 1. Terrazzo (Wajib Poisson-Disk Sampling Anti-Tumpuk + Toroidal Wrap)
@REGISTRY.register("p3_om_01", "Pattern Terrazzo (Poisson-Disk Anti-Tumpuk)", PILLAR, CAT, "seamless-terrazzo-poisson", is_seamless=True, supports_presentation=False)
def gen_pat_terrazzo(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    min_d = min(w, h) * rng.uniform(0.065, 0.092)
    ctx.record_structure("p3_om_01", {"md": min_d / min(w, h), "drop": ctx.drop_layout, "s": ctx.seed % 311})

    # Toroidal Poisson-Disk sampling guarantees zero chip overlap even across tile borders!
    centers = poisson_disk_samples(w, h, min_dist=min_d, rng=rng, k=30, toroidal=True, max_points=260)
    chip_colors = [pal.primary, pal.secondary, pal.accent, adjust_lightness(pal.primary, 0.14), pal.ink]

    for idx, (cx, cy) in enumerate(centers):
        n_v = rng.randint(4, 7)
        base_r = min_d * rng.uniform(0.24, 0.44)
        rot = rng.uniform(0.0, math.tau)
        pts: List[Point] = []
        for v in range(n_v):
            a = rot + math.tau * v / n_v + rng.uniform(-0.22, 0.22)
            r = base_r * rng.uniform(0.65, 1.05)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        col = chip_colors[idx % len(chip_colors)]
        add_toroidal_polygon(doc, pts, fill=col, layer="02_Main_Artwork")
        if ctx.drop_layout == "Mirror/Kaleidoscope":
            # Symmetric mirrored terrazzo partner inside tile
            m_pts = [(w - x, y) for x, y in pts]
            add_toroidal_polygon(doc, m_pts, fill=col, layer="02_Main_Artwork")


# 2. Marmer Periodik (Periodic Fourier Harmonic Veins)
@REGISTRY.register("p3_om_02", "Pattern Marmer Periodik", PILLAR, CAT, "seamless-periodic-marble", is_seamless=True, supports_presentation=False)
def gen_pat_periodic_marble(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    kx = rng.choice([2, 3, 4])
    ky = rng.choice([2, 3])
    ph = rng.uniform(0, math.tau)
    ctx.record_structure("p3_om_02", {"kx": kx, "ky": ky, "drop": ctx.drop_layout, "s": ctx.seed % 307})

    nx, ny = 65, 65
    # Periodic domain [0, 1] x [0, 1] where value(0,y)==value(1,y) and value(x,0)==value(x,1)
    u = np.linspace(0.0, 1.0, nx)
    v = np.linspace(0.0, 1.0, ny)
    U, V = np.meshgrid(u, v)
    if ctx.drop_layout == "Mirror/Kaleidoscope":
        U_eff = np.abs(2.0 * U - 1.0)
        V_eff = np.abs(2.0 * V - 1.0)
    else:
        U_eff, V_eff = U, V
    warp = 0.25 * np.sin(math.tau * kx * U_eff + ph) + 0.22 * np.cos(math.tau * ky * V_eff - ph)
    F = np.sin(math.tau * (U_eff * 2.0 + V_eff * 2.0 + warp)) + 0.4 * np.cos(math.tau * (U_eff * 3.0 - V_eff * 2.0) + ph)

    levels = [-0.8, -0.45, -0.1, 0.25, 0.6, 0.9]
    cols = [preblend_hex(pal.surface, pal.bg, 0.7), preblend_hex(pal.secondary, pal.bg, 0.4), pal.secondary, pal.primary, pal.accent, pal.ink]
    widths = [4.0, 3.0, 2.2, 2.6, 1.6, 1.1]
    for lv, col, sw in zip(levels, cols, widths):
        chains = _marching_squares_contours(F, lv, w, h)
        for ch in chains:
            doc.add_polyline(ch, stroke=col, stroke_width=sw, layer="02_Main_Artwork")


# 3. Sel Voronoi Sambung (Exact Periodic Toroidal Voronoi via Half-Plane Clipping)
@REGISTRY.register("p3_om_03", "Pattern Sel Voronoi Sambung", PILLAR, CAT, "seamless-voronoi-cells", is_seamless=True, supports_presentation=False)
def gen_pat_voronoi(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    min_d = min(w, h) * rng.uniform(0.16, 0.22)
    ctx.record_structure("p3_om_03", {"md": min_d / min(w, h), "drop": ctx.drop_layout, "s": ctx.seed % 293})

    sites = poisson_disk_samples(w, h, min_dist=min_d, rng=rng, k=25, toroidal=True, max_points=42)
    # Build 3x3 periodic replica sites
    all_sites: List[Point] = []
    for ox in (-w, 0.0, w):
        for oy in (-h, 0.0, h):
            for sx, sy in sites:
                all_sites.append((sx + ox, sy + oy))

    def clip_half_plane(poly: List[Point], p0: Point, p1: Point) -> List[Point]:
        # Keep points closer to p0 than p1: (x - mid) . (p1 - p0) <= 0
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        nx, ny = p1[0] - p0[0], p1[1] - p0[1]
        if not poly:
            return []
        out: List[Point] = []
        s = poly[-1]
        s_val = (s[0] - mx) * nx + (s[1] - my) * ny
        for e in poly:
            e_val = (e[0] - mx) * nx + (e[1] - my) * ny
            if e_val <= 0:
                if s_val > 0:
                    denom = s_val - e_val
                    t = (s_val / denom) if abs(denom) > 1e-9 else 0.5
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif s_val <= 0:
                denom = s_val - e_val
                t = (s_val / denom) if abs(denom) > 1e-9 else 0.5
                out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s, s_val = e, e_val
        return out

    colors = [pal.primary, pal.secondary, pal.surface, preblend_hex(pal.primary, pal.bg, 0.5), pal.accent]
    box_pad = max(w, h) * 0.6
    for idx, s0 in enumerate(sites):
        cell: List[Point] = [
            (s0[0] - box_pad, s0[1] - box_pad),
            (s0[0] + box_pad, s0[1] - box_pad),
            (s0[0] + box_pad, s0[1] + box_pad),
            (s0[0] - box_pad, s0[1] + box_pad),
        ]
        # Sort neighbors by distance and clip with closest 18
        neighbors = sorted(all_sites, key=lambda p: (p[0] - s0[0]) ** 2 + (p[1] - s0[1]) ** 2)[1:19]
        for nb in neighbors:
            cell = clip_half_plane(cell, s0, nb)
            if len(cell) < 3:
                break
        if len(cell) >= 3:
            # Slight shrink towards cell center for crisp mineral grout lines
            cx = sum(p[0] for p in cell) / len(cell)
            cy = sum(p[1] for p in cell) / len(cell)
            shrunk = [(cx + (p[0] - cx) * 0.92, cy + (p[1] - cy) * 0.92) for p in cell]
            add_toroidal_polygon(doc, shrunk, fill=colors[idx % len(colors)], stroke=pal.ink, stroke_width=1.4, layer="02_Main_Artwork")


# 4. Sisik Organik (Organic Dragon/Botanical Scales)
@REGISTRY.register("p3_om_04", "Pattern Sisik Organik", PILLAR, CAT, "seamless-organic-scales", is_seamless=True, supports_presentation=False)
def gen_pat_organic_scales(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols, rows = _tile_counts(w, h, rng.choice([4, 6]))
    ctx.record_structure("p3_om_04", {"cols": cols, "rows": rows, "drop": ctx.drop_layout, "s": ctx.seed % 283})

    cw, ch = w / cols, h / rows
    rx, ry = cw * 0.56, ch * 0.62
    placements = sorted(drop_layout_instances(0.0, 0.0, w, h, cols, rows, ctx.drop_layout), key=lambda p: p[1])
    for idx, (px, py, fx, fy) in enumerate(placements):
        pts: List[Point] = []
        steps = 22
        for s in range(steps):
            a = math.tau * s / steps
            # Pointed drop-shield scale contour
            x_u = math.sin(a) * rx * fx
            y_u = (-math.cos(a) + 0.25 * math.cos(2 * a)) * ry * fy
            pts.append((px + x_u, py + y_u))
        col = [pal.primary, pal.secondary, adjust_lightness(pal.primary, 0.12), pal.accent][idx % 4]
        add_toroidal_polygon(doc, pts, fill=col, stroke=pal.bg, stroke_width=2.6, layer="02_Main_Artwork")
        # Inner scale rib
        add_toroidal_polyline(doc, [(px, py - ry * 0.35 * fy), (px, py + ry * 0.52 * fy)], stroke=adjust_lightness(col, -0.18), stroke_width=1.6, layer="03_Accents")


# 5. Gelombang Topografi Periodik
@REGISTRY.register("p3_om_05", "Pattern Gelombang Topografi Periodik", PILLAR, CAT, "seamless-periodic-topography", is_seamless=True, supports_presentation=False)
def gen_pat_periodic_topo(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    fx = rng.choice([1, 2])
    fy = rng.choice([1, 2])
    ph1, ph2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
    ctx.record_structure("p3_om_05", {"fx": fx, "fy": fy, "drop": ctx.drop_layout, "s": ctx.seed % 281})

    nx, ny = 65, 65
    u = np.linspace(0.0, 1.0, nx)
    v = np.linspace(0.0, 1.0, ny)
    U, V = np.meshgrid(u, v)
    if ctx.drop_layout == "Mirror/Kaleidoscope":
        U = np.abs(2.0 * U - 1.0)
        V = np.abs(2.0 * V - 1.0)
    Z = (
        np.sin(math.tau * fx * U + ph1) * np.cos(math.tau * fy * V + ph2)
        + 0.45 * np.sin(math.tau * (fx + 1) * U - math.tau * fy * V)
        + 0.30 * np.cos(math.tau * 2 * V + ph1)
    )
    levels = np.linspace(-1.35, 1.35, 12)
    for idx, lv in enumerate(levels):
        chains = _marching_squares_contours(Z, float(lv), w, h)
        is_major = idx % 3 == 0
        col = pal.accent if is_major else preblend_hex(pal.primary, pal.secondary, idx / max(1, len(levels) - 1))
        for ch in chains:
            doc.add_polyline(ch, stroke=col, stroke_width=2.6 if is_major else 1.4, layer="02_Main_Artwork")
