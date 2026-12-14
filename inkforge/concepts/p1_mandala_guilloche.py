"""Pillar 1, Category 3: Mandala, Guilloche & Ornamen Non-Seamless (8 Structurally Distinct Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List

from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import regular_polygon_points, star_polygon_points
from ..core.scene import Point
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 1: Visual & Presentasi"
CAT = "Mandala, Guilloche & Ornamen Non-Seamless"


# 1. Harmonograph Pendulum Matematis
@REGISTRY.register("p1_mg_01", "Harmonograph Pendulum Matematis", PILLAR, CAT, "mathematical-harmonograph")
def gen_harmonograph(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    f1 = rng.choice([2.0, 3.0, 4.0]) + rng.uniform(-0.02, 0.02)
    f2 = rng.choice([2.0, 3.0, 5.0]) + rng.uniform(-0.02, 0.02)
    f3 = rng.choice([1.0, 2.0, 3.0])
    p1 = rng.uniform(0, math.pi)
    p2 = rng.uniform(0, math.pi)
    damp = rng.uniform(0.012, 0.024)
    ctx.record_structure("p1_mg_01", {"f1": round(f1, 2), "f2": round(f2, 2), "f3": f3, "d": damp})

    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * 0.41
    pts: List[Point] = []
    steps = 1100
    for i in range(steps):
        t = i * 0.055
        e = math.exp(-damp * t)
        x = cx + rad * e * (0.62 * math.sin(f1 * t + p1) + 0.38 * math.sin(f3 * t))
        y = cy + rad * e * (0.62 * math.sin(f2 * t + p2) + 0.38 * math.cos(f3 * t))
        pts.append((x, y))

    # Split into 3 progressive tonal ribbons
    chunk = len(pts) // 3
    cols = [pal.primary, pal.secondary, pal.accent]
    for idx in range(3):
        seg = pts[max(0, idx * chunk - 1):(idx + 1) * chunk + 1]
        doc.add_polyline(seg, stroke=cols[idx], stroke_width=1.45, layer="02_Main_Artwork")


# 2. Guilloche Roset Gaya Uang Kertas
@REGISTRY.register("p1_mg_02", "Guilloche Roset Gaya Uang Kertas", PILLAR, CAT, "banknote-guilloche-rosette")
def gen_guilloche_rosette(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    R = min(w, h) * 0.34
    lobes = rng.choice([12, 16, 20, 24])
    n_rings = rng.randint(10, 16)
    ctx.record_structure("p1_mg_02", {"lobes": lobes, "rings": n_rings, "s": ctx.seed % 877})

    for r_i in range(n_rings):
        t = r_i / max(1, n_rings - 1)
        base_r = R * (0.58 + 0.42 * t)
        amp = R * (0.14 * math.sin(t * math.pi) + 0.05)
        phase = t * math.pi
        pts: List[Point] = []
        steps = 240
        for s in range(steps):
            a = math.tau * s / steps
            rad = base_r + amp * math.sin(lobes * a + phase) + amp * 0.35 * math.cos((lobes // 2) * a - phase)
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        col = preblend_hex(pal.primary, pal.accent, t)
        doc.add_polyline(pts, stroke=col, stroke_width=1.15, closed=True, layer="02_Main_Artwork")

    doc.add_circle(cx, cy, R * 0.44, fill=pal.surface, stroke=pal.ink, stroke_width=2.0, layer="03_Accents")
    doc.add_circle(cx, cy, R * 0.38, fill=None, stroke=pal.accent, stroke_width=1.2, layer="03_Accents")


# 3. Mandala Simetri 8-16 Lipatan
@REGISTRY.register("p1_mg_03", "Mandala Simetri 8-16 Lipatan", PILLAR, CAT, "sacred-symmetry-mandala")
def gen_mandala_symmetry(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    folds = rng.choice([8, 12, 16])
    max_r = min(w, h) * 0.42
    ctx.record_structure("p1_mg_03", {"folds": folds, "s": ctx.seed % 863})

    # Outer star aura
    doc.add_polygon(star_polygon_points(cx, cy, max_r, max_r * 0.84, folds), fill=pal.surface, stroke=pal.ink, stroke_width=1.6, layer="02_Main_Artwork")
    doc.add_circle(cx, cy, max_r * 0.82, fill=None, stroke=pal.primary, stroke_width=2.0, layer="02_Main_Artwork")

    for ring_idx, r_frac in enumerate((0.76, 0.56, 0.38, 0.22)):
        rr = max_r * r_frac
        col = [pal.primary, pal.secondary, pal.accent, pal.primary][ring_idx]
        for k in range(folds):
            a = math.tau * k / folds + (math.pi / folds if ring_idx % 2 == 1 else 0.0)
            p_base = (cx + rr * 0.55 * math.cos(a), cy + rr * 0.55 * math.sin(a))
            p_tip = (cx + rr * math.cos(a), cy + rr * math.sin(a))
            da = math.pi / folds * 0.72
            p_l = (cx + rr * 0.78 * math.cos(a - da), cy + rr * 0.78 * math.sin(a - da))
            p_r = (cx + rr * 0.78 * math.cos(a + da), cy + rr * 0.78 * math.sin(a + da))
            doc.add_polygon([p_base, p_l, p_tip, p_r], fill=col, stroke=pal.ink, stroke_width=1.3, layer="02_Main_Artwork")
            doc.add_circle(cx + rr * 0.86 * math.cos(a), cy + rr * 0.86 * math.sin(a), max_r * 0.018, fill=pal.accent, layer="03_Accents")
    doc.add_circle(cx, cy, max_r * 0.09, fill=pal.accent, stroke=pal.ink, stroke_width=1.8, layer="03_Accents")


# 4. Ornamen Medali Art Deco
@REGISTRY.register("p1_mg_04", "Ornamen Medali Art Deco", PILLAR, CAT, "art-deco-medallion")
def gen_art_deco_medallion(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    R = min(w, h) * 0.41
    rays = rng.choice([16, 20, 24])
    ctx.record_structure("p1_mg_04", {"rays": rays, "s": ctx.seed % 859})

    # Sunburst geometric rays
    for i in range(rays):
        a0 = math.tau * i / rays
        a1 = a0 + math.tau / (rays * 2.2)
        len_r = R if i % 2 == 0 else R * 0.82
        tri = [(cx, cy), (cx + len_r * math.cos(a0), cy + len_r * math.sin(a0)), (cx + len_r * math.cos(a1), cy + len_r * math.sin(a1))]
        doc.add_polygon(tri, fill=pal.primary if i % 2 == 0 else pal.accent, layer="02_Main_Artwork")

    # Stepped octagonal Art Deco core
    for frac, fill_c in ((0.64, pal.bg), (0.58, pal.surface), (0.46, pal.primary), (0.34, pal.bg), (0.20, pal.accent)):
        pts = regular_polygon_points(cx, cy, R * frac, 8, math.pi / 8)
        doc.add_polygon(pts, fill=fill_c, stroke=pal.ink, stroke_width=2.0, layer="03_Accents")


# 5. Spiral Fibonacci / Phyllotaxis
@REGISTRY.register("p1_mg_05", "Spiral Fibonacci & Phyllotaxis", PILLAR, CAT, "fibonacci-phyllotaxis-spiral")
def gen_fibonacci_phyllotaxis(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    n_seeds = rng.randint(180, 320)
    shape_mode = rng.choice(["circle", "diamond"])
    ctx.record_structure("p1_mg_05", {"n": n_seeds, "shape": shape_mode, "s": ctx.seed % 857})

    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    scale = min(w, h) * 0.42 / math.sqrt(n_seeds)

    for i in range(1, n_seeds + 1):
        r = scale * math.sqrt(i)
        a = i * golden_angle
        px = cx + r * math.cos(a)
        py = cy + r * math.sin(a)
        t = i / n_seeds
        sz = scale * (0.28 + 0.42 * t)
        col = preblend_hex(pal.accent, pal.primary, t) if i % 5 != 0 else pal.secondary
        if shape_mode == "circle":
            doc.add_circle(px, py, sz, fill=col, stroke=pal.bg, stroke_width=0.8, layer="02_Main_Artwork")
        else:
            pts = regular_polygon_points(px, py, sz * 1.25, 4, a)
            doc.add_polygon(pts, fill=col, stroke=pal.bg, stroke_width=0.8, layer="02_Main_Artwork")


# 6. Bingkai Filigree Geometris
@REGISTRY.register("p1_mg_06", "Bingkai Filigree Geometris", PILLAR, CAT, "geometric-filigree-frame")
def gen_filigree_frame(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    pad = min(w, h) * 0.08
    steps_x = rng.randint(10, 16)
    steps_y = max(6, int(round(steps_x * h / w)))
    ctx.record_structure("p1_mg_06", {"sx": steps_x, "sy": steps_y, "s": ctx.seed % 853})

    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.ink, stroke_width=2.2, layer="02_Main_Artwork")
    doc.add_rect(pad + 26, pad + 26, w - 2 * (pad + 26), h - 2 * (pad + 26), fill=pal.bg, stroke=pal.accent, stroke_width=1.6, layer="02_Main_Artwork")

    # Interlocking diamond filigree along all 4 borders
    bx_w = (w - 2 * pad) / steps_x
    for i in range(steps_x):
        mx = pad + (i + 0.5) * bx_w
        for my in (pad + 13, h - pad - 13):
            doc.add_polygon([(mx, my - 10), (mx + 12, my), (mx, my + 10), (mx - 12, my)], fill=pal.primary if i % 2 == 0 else pal.accent, stroke=pal.ink, stroke_width=1.0, layer="03_Accents")
    by_h = (h - 2 * pad) / steps_y
    for j in range(steps_y):
        my = pad + (j + 0.5) * by_h
        for mx in (pad + 13, w - pad - 13):
            doc.add_polygon([(mx, my - 12), (mx + 10, my), (mx, my + 12), (mx - 10, my)], fill=pal.primary if j % 2 == 0 else pal.accent, stroke=pal.ink, stroke_width=1.0, layer="03_Accents")

    # Corner rosettes
    for cx, cy in ((pad + 13, pad + 13), (w - pad - 13, pad + 13), (w - pad - 13, h - pad - 13), (pad + 13, h - pad - 13)):
        doc.add_polygon(star_polygon_points(cx, cy, 24.0, 11.0, 8), fill=pal.accent, stroke=pal.ink, stroke_width=1.4, layer="03_Accents")


# 7. Spirograph Berlapis (Hypotrochoid + Epitrochoid)
@REGISTRY.register("p1_mg_07", "Spirograph Berlapis", PILLAR, CAT, "layered-spirograph")
def gen_layered_spirograph(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    scale = min(w, h) * 0.39
    p_set = rng.choice([(7, 3), (9, 4), (11, 5), (13, 5), (12, 5)])
    ctx.record_structure("p1_mg_07", {"R": p_set[0], "r": p_set[1], "s": ctx.seed % 839})

    R_n, r_n = float(p_set[0]), float(p_set[1])
    colors = [pal.primary, pal.secondary, pal.accent]
    for idx, d_ratio in enumerate((0.88, 0.65, 0.42)):
        pts: List[Point] = []
        d = r_n * d_ratio
        max_t = math.tau * r_n
        steps = 480
        norm = (R_n - r_n) + d
        for s in range(steps + 1):
            t = max_t * s / steps
            x = (R_n - r_n) * math.cos(t) + d * math.cos((R_n - r_n) / r_n * t)
            y = (R_n - r_n) * math.sin(t) - d * math.sin((R_n - r_n) / r_n * t)
            pts.append((cx + x / norm * scale * (1.0 - idx * 0.14), cy + y / norm * scale * (1.0 - idx * 0.14)))
        doc.add_polyline(pts, stroke=colors[idx], stroke_width=2.0 - idx * 0.3, closed=True, layer="02_Main_Artwork")


# 8. Segel Emas Simetris (Symmetric Gold Wax/Ribbon Seal)
@REGISTRY.register("p1_mg_08", "Segel Emas Simetris", PILLAR, CAT, "symmetric-gold-seal")
def gen_gold_seal(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.44
    R = min(w, h) * 0.28
    teeth = rng.choice([20, 24, 30])
    ctx.record_structure("p1_mg_08", {"teeth": teeth, "s": ctx.seed % 829})

    # Dual downward award ribbons
    for side in (-1.0, 1.0):
        rx = cx + side * R * 0.34
        rw = R * 0.42
        rb_top = cy + R * 0.45
        rb_bot = cy + R * 1.48
        pts = [
            (rx - rw * 0.5, rb_top),
            (rx + rw * 0.5, rb_top),
            (rx + rw * 0.5, rb_bot),
            (rx, rb_bot - rw * 0.45),
            (rx - rw * 0.5, rb_bot),
        ]
        doc.add_polygon(pts, fill=pal.primary if side < 0 else pal.secondary, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")

    # Scalloped starburst seal disc
    doc.add_polygon(star_polygon_points(cx, cy, R * 1.06, R * 0.90, teeth), fill=pal.accent, stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork")
    doc.add_circle(cx, cy, R * 0.80, fill=adjust_lightness(pal.accent, 0.10), stroke=pal.ink, stroke_width=1.8, layer="03_Accents")
    doc.add_circle(cx, cy, R * 0.66, fill=pal.surface, stroke=pal.ink, stroke_width=1.4, layer="03_Accents")
    doc.add_polygon(star_polygon_points(cx, cy, R * 0.38, R * 0.18, 8), fill=pal.primary, stroke=pal.ink, stroke_width=1.5, layer="03_Accents")
