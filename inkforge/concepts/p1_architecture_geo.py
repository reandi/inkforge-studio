"""Pillar 1, Category 4: Arsitektur Geometris, Swiss/Bauhaus & Isometrik (10 Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List, Tuple

from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import regular_polygon_points
from ..core.scene import GradientStop, LinearGradient, Point
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 1: Visual & Presentasi"
CAT = "Arsitektur Geometris, Swiss/Bauhaus & Isometrik"


def _iso_cube(doc, cx: float, cy: float, s: float, h_scale: float, c_top: str, c_left: str, c_right: str, stroke: str) -> None:
    dx = s * math.cos(math.radians(30))
    dy = s * math.sin(math.radians(30))
    hz = s * h_scale
    top = [(cx, cy - hz), (cx + dx, cy - hz + dy), (cx, cy - hz + 2 * dy), (cx - dx, cy - hz + dy)]
    left = [(cx - dx, cy - hz + dy), (cx, cy - hz + 2 * dy), (cx, cy + 2 * dy), (cx - dx, cy + dy)]
    right = [(cx + dx, cy - hz + dy), (cx, cy - hz + 2 * dy), (cx, cy + 2 * dy), (cx + dx, cy + dy)]
    doc.add_polygon(top, fill=c_top, stroke=stroke, stroke_width=1.2, layer="02_Main_Artwork")
    doc.add_polygon(left, fill=c_left, stroke=stroke, stroke_width=1.2, layer="02_Main_Artwork")
    doc.add_polygon(right, fill=c_right, stroke=stroke, stroke_width=1.2, layer="02_Main_Artwork")


# 1. Split-Grammar Poster Bauhaus (Recursive BSP shape grammar)
@REGISTRY.register("p1_ar_01", "Split-Grammar Poster Bauhaus", PILLAR, CAT, "bauhaus-split-grammar")
def gen_bauhaus_split(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    depth = rng.randint(3, 4)
    ctx.record_structure("p1_ar_01", {"depth": depth, "s": ctx.seed % 827})

    pad = min(w, h) * 0.06
    rects: List[Tuple[float, float, float, float]] = [(pad, pad, w - 2 * pad, h - 2 * pad)]
    for _ in range(depth):
        nxt: List[Tuple[float, float, float, float]] = []
        for rx, ry, rw, rh in rects:
            if min(rw, rh) < 110:
                nxt.append((rx, ry, rw, rh))
                continue
            split_v = rw > rh if rng.random() < 0.72 else rng.random() < 0.5
            frac = rng.choice([0.33, 0.42, 0.5, 0.62])
            if split_v:
                w1 = rw * frac
                nxt.extend([(rx, ry, w1, rh), (rx + w1, ry, rw - w1, rh)])
            else:
                h1 = rh * frac
                nxt.extend([(rx, ry, rw, h1), (rx, ry + h1, rw, rh - h1)])
        rects = nxt

    colors = [pal.primary, pal.secondary, pal.accent, pal.surface, pal.ink]
    for idx, (rx, ry, rw, rh) in enumerate(rects):
        motif = idx % 5
        col = colors[idx % len(colors)]
        doc.add_rect(rx, ry, rw, rh, fill=pal.surface if motif == 4 else col, stroke=pal.bg, stroke_width=4.0, layer="02_Main_Artwork")
        cx, cy = rx + rw * 0.5, ry + rh * 0.5
        r = min(rw, rh) * 0.42
        if motif == 0:
            doc.add_circle(cx, cy, r, fill=pal.accent if col != pal.accent else pal.bg, layer="03_Accents")
        elif motif == 1:
            doc.add_polygon([(rx, ry + rh), (rx + rw, ry), (rx + rw, ry + rh)], fill=pal.ink if col != pal.ink else pal.accent, layer="03_Accents")
        elif motif == 2:
            # Quarter arc wedge
            pts = [(rx, ry)] + [(rx + r * 2 * math.cos(math.pi * 0.5 * k / 16), ry + r * 2 * math.sin(math.pi * 0.5 * k / 16)) for k in range(17)]
            doc.add_polygon(pts, fill=pal.bg if col != pal.surface else pal.primary, layer="03_Accents")
        elif motif == 3:
            for k in range(4):
                sy = ry + (k + 0.5) * (rh / 4.0)
                doc.add_polyline([(rx + 12, sy), (rx + rw - 12, sy)], stroke=pal.bg, stroke_width=4.0, layer="03_Accents")


# 2. Lengkungan Koloni (Archway) Modern
@REGISTRY.register("p1_ar_02", "Lengkungan Koloni (Archway) Modern", PILLAR, CAT, "modern-architectural-archway")
def gen_archway_colonnade(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_arches = rng.randint(3, 5)
    ctx.record_structure("p1_ar_02", {"arches": n_arches, "s": ctx.seed % 823})

    # Perspective receding arches with warm floor reflection
    horizon_y = h * 0.78
    doc.add_rect(0, horizon_y, w, h - horizon_y, fill=pal.surface, layer="01_Background")

    for i in range(n_arches):
        t = i / max(1, n_arches - 1)
        scale = 1.0 - t * 0.52
        aw = w * 0.44 * scale
        ah = h * 0.68 * scale
        cx = w * (0.5 + (t - 0.5) * 0.16)
        base_y = horizon_y - t * h * 0.08
        top_y = base_y - ah
        r = aw * 0.5
        col = preblend_hex(pal.primary, pal.bg, 0.28 + 0.65 * (1.0 - t))

        # Outer arch facade
        outer: List[Point] = [(cx - r, base_y), (cx - r, top_y + r)]
        for k in range(25):
            a = math.pi + math.pi * k / 24.0
            outer.append((cx + r * math.cos(a), top_y + r + r * math.sin(a)))
        outer.append((cx + r, base_y))
        doc.add_polygon(outer, fill=col, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")

        # Recessed doorway inner shadow
        ir = r * 0.72
        inner: List[Point] = [(cx - ir, base_y), (cx - ir, top_y + r + (r - ir) * 0.5)]
        for k in range(25):
            a = math.pi + math.pi * k / 24.0
            inner.append((cx + ir * math.cos(a), top_y + r + (r - ir) * 0.5 + ir * math.sin(a)))
        inner.append((cx + ir, base_y))
        doc.add_polygon(inner, fill=pal.bg if i == n_arches - 1 else adjust_lightness(col, -0.14), layer="02_Main_Artwork")

    # Sun orb inside deepest arch
    doc.add_circle(w * 0.54, horizon_y - h * 0.34, min(w, h) * 0.075, fill=pal.accent, layer="03_Accents")


# 3. Tangga Isometrik Mustahil (Escher-inspired Penrose Stairs)
@REGISTRY.register("p1_ar_03", "Tangga Isometrik Mustahil (Escher)", PILLAR, CAT, "escher-isometric-stairs")
def gen_escher_stairs(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    steps_side = rng.randint(5, 8)
    ctx.record_structure("p1_ar_03", {"steps": steps_side, "s": ctx.seed % 821})

    cx, cy = w * 0.5, h * 0.52
    u = min(w, h) * 0.068
    c_top = pal.surface
    c_left = pal.primary
    c_right = adjust_lightness(pal.primary, -0.16)

    # 4 flights arranged in a cyclic isometric Penrose loop
    dx = u * math.cos(math.radians(30))
    dy = u * math.sin(math.radians(30))
    coords: List[Tuple[float, float, float]] = []
    # Back-left to top
    for i in range(steps_side):
        coords.append((cx - (steps_side - i) * dx, cy - (steps_side - i) * dy - i * u * 0.16, 1.3 + i * 0.12))
    # Top to right
    for i in range(1, steps_side):
        coords.append((cx + i * dx, cy - (steps_side - i) * dy - (steps_side - 1) * u * 0.16 + i * u * 0.12, 1.4))
    # Bottom-left to bottom
    for i in range(1, steps_side):
        coords.append((cx - (steps_side - i) * dx, cy + i * dy, 1.1 + i * 0.1))
    # Bottom to right
    for i in range(1, steps_side + 1):
        coords.append((cx + i * dx, cy + (steps_side - i) * dy, 1.2 + i * 0.08))

    for px, py, hs in coords:
        _iso_cube(doc, px, py, u * 0.96, hs, c_top, c_left, c_right, pal.ink)

    # Central glowing architectural monolith accent
    _iso_cube(doc, cx, cy, u * 1.15, 2.2, pal.accent, adjust_lightness(pal.accent, -0.12), adjust_lightness(pal.accent, -0.24), pal.ink)


# 4. Kubus & Menara Isometrik Bertingkat
@REGISTRY.register("p1_ar_04", "Kubus & Menara Isometrik Bertingkat", PILLAR, CAT, "isometric-towers-cubes")
def gen_isometric_towers(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    grid_n = rng.randint(5, 7)
    ctx.record_structure("p1_ar_04", {"n": grid_n, "s": ctx.seed % 811})

    s = min(w, h) / (grid_n * 2.2)
    dx = s * math.cos(math.radians(30))
    dy = s * math.sin(math.radians(30))
    ox, oy = w * 0.5, h * 0.34

    for r in range(grid_n):
        for c in range(grid_n):
            if rng.random() < 0.18:
                continue
            cx = ox + (c - r) * dx * 1.05
            cy = oy + (c + r) * dy * 1.05
            hs = rng.uniform(0.7, 3.4)
            is_acc = (r + c) % 5 == 0
            base_c = pal.accent if is_acc else (pal.primary if (r + c) % 2 == 0 else pal.secondary)
            _iso_cube(
                doc, cx, cy, s, hs,
                adjust_lightness(base_c, 0.14),
                base_c,
                adjust_lightness(base_c, -0.16),
                pal.ink,
            )


# 5. Lipatan Origami 3D
@REGISTRY.register("p1_ar_05", "Lipatan Origami 3D", PILLAR, CAT, "3d-origami-folds")
def gen_origami_folds(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cols = rng.randint(6, 10)
    rows = rng.randint(4, 7)
    fold_depth = rng.uniform(0.20, 0.38)
    ctx.record_structure("p1_ar_05", {"cols": cols, "rows": rows, "fd": fold_depth})

    # Miura-ori origami tessellation folds
    cw = w / cols
    ch = h / rows
    pts: List[List[Point]] = []
    for r in range(rows + 1):
        row_p: List[Point] = []
        shift_x = cw * fold_depth if r % 2 == 1 else 0.0
        for c in range(cols + 1):
            shift_y = ch * fold_depth if c % 2 == 1 else 0.0
            row_p.append((c * cw + shift_x - cw * 0.15, r * ch + shift_y - ch * 0.15))
        pts.append(row_p)

    for r in range(rows):
        for c in range(cols):
            p00, p10 = pts[r][c], pts[r][c + 1]
            p01, p11 = pts[r + 1][c], pts[r + 1][c + 1]
            base = pal.primary if (r + c) % 3 != 0 else pal.secondary
            if (r * 3 + c) % 7 == 0:
                base = pal.accent
            c1 = adjust_lightness(base, 0.12 if (r + c) % 2 == 0 else -0.04)
            c2 = adjust_lightness(base, -0.10 if (r + c) % 2 == 0 else 0.06)
            doc.add_polygon([p00, p10, p11], fill=c1, stroke=pal.bg, stroke_width=1.0, layer="02_Main_Artwork")
            doc.add_polygon([p00, p11, p01], fill=c2, stroke=pal.bg, stroke_width=1.0, layer="02_Main_Artwork")


# 6. Lanskap Gunung & Matahari Minimalis
@REGISTRY.register("p1_ar_06", "Lanskap Gunung & Matahari Minimalis", PILLAR, CAT, "minimalist-mountain-sun")
def gen_mountain_sun(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    sky = LinearGradient(doc.next_gradient_id("sky"), 0, 0, 0, h * 0.72, (
        GradientStop(0.0, pal.bg), GradientStop(1.0, pal.surface),
    ))
    doc.add_background(sky)

    n_ranges = rng.randint(4, 6)
    sun_x = w * rng.uniform(0.32, 0.68)
    sun_y = h * rng.uniform(0.24, 0.38)
    sun_r = min(w, h) * rng.uniform(0.10, 0.16)
    ctx.record_structure("p1_ar_06", {"ranges": n_ranges, "sx": sun_x / w, "sy": sun_y / h, "s": ctx.seed % 809})

    doc.add_circle(sun_x, sun_y, sun_r, fill=pal.accent, layer="02_Main_Artwork")
    # Concentric atmospheric solar halo rings
    doc.add_circle(sun_x, sun_y, sun_r * 1.24, fill=None, stroke=preblend_hex(pal.accent, pal.bg, 0.45), stroke_width=1.6, layer="02_Main_Artwork")

    for r_i in range(n_ranges):
        t = (r_i + 1) / n_ranges
        base_y = h * (0.42 + 0.46 * t)
        n_peaks = rng.randint(4, 7)
        pts: List[Point] = [(0.0, h), (0.0, base_y)]
        for k in range(1, n_peaks):
            px = w * (k / n_peaks) + rng.uniform(-w * 0.04, w * 0.04)
            py = base_y - h * rng.uniform(0.06, 0.22) * (1.2 - 0.5 * t)
            pts.append((px, py))
            # Valley
            if k < n_peaks - 1:
                vx = w * ((k + 0.5) / n_peaks)
                vy = base_y - h * rng.uniform(0.01, 0.07)
                pts.append((vx, vy))
        pts.extend([(w, base_y), (w, h)])
        col = preblend_hex(pal.primary, pal.bg, 0.25 + 0.75 * t) if r_i < n_ranges - 1 else pal.ink
        doc.add_polygon(pts, fill=col, layer="02_Main_Artwork")


# 7. Ziggurat Bertingkat
@REGISTRY.register("p1_ar_07", "Ziggurat Bertingkat", PILLAR, CAT, "stepped-architectural-ziggurat")
def gen_stepped_ziggurat(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    tiers = rng.randint(6, 10)
    ctx.record_structure("p1_ar_07", {"tiers": tiers, "s": ctx.seed % 797})

    cx = w * 0.5
    max_w = w * 0.80
    total_h = h * 0.72
    tier_h = total_h / tiers
    base_y = h * 0.88

    for i in range(tiers):
        t = i / max(1, tiers - 1)
        tw = max_w * (1.0 - t * 0.82)
        ty = base_y - (i + 1) * tier_h
        col = preblend_hex(pal.primary, pal.secondary, t)
        doc.add_rect(cx - tw * 0.5, ty, tw, tier_h + 1.0, fill=col, stroke=pal.ink, stroke_width=1.6, layer="02_Main_Artwork")
        # Illuminated left highlight bevel & shadow right bevel
        doc.add_rect(cx - tw * 0.5, ty, tw * 0.14, tier_h, fill=adjust_lightness(col, 0.12), layer="02_Main_Artwork")
        doc.add_rect(cx + tw * 0.36, ty, tw * 0.14, tier_h, fill=adjust_lightness(col, -0.14), layer="02_Main_Artwork")

    # Central monumental staircase
    stair_w = max_w * 0.12
    doc.add_rect(cx - stair_w * 0.5, base_y - total_h, stair_w, total_h, fill=pal.surface, stroke=pal.ink, stroke_width=1.6, layer="03_Accents")
    for s in range(tiers * 2):
        sy = base_y - (s + 0.5) * (total_h / (tiers * 2))
        doc.add_polyline([(cx - stair_w * 0.45, sy), (cx + stair_w * 0.45, sy)], stroke=pal.ink, stroke_width=1.2, layer="03_Accents")
    doc.add_circle(cx, base_y - total_h - min(w, h) * 0.08, min(w, h) * 0.055, fill=pal.accent, layer="03_Accents")


# 8. Mozaik Swiss Grid
@REGISTRY.register("p1_ar_08", "Mozaik Swiss Grid", PILLAR, CAT, "swiss-grid-mosaic")
def gen_swiss_grid_mosaic(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cols = rng.choice([6, 8, 10])
    rows = max(4, int(round(cols * h / w)))
    ctx.record_structure("p1_ar_08", {"cols": cols, "rows": rows, "s": ctx.seed % 787})

    pad = min(w, h) * 0.06
    cw = (w - 2 * pad) / cols
    ch = (h - 2 * pad) / rows

    for r in range(rows):
        for c in range(cols):
            x = pad + c * cw
            y = pad + r * ch
            kind = rng.randrange(6)
            col = [pal.primary, pal.secondary, pal.accent, pal.surface, pal.ink][(r * 3 + c + kind) % 5]
            if kind == 0:
                doc.add_rect(x + 2, y + 2, cw - 4, ch - 4, fill=col, layer="02_Main_Artwork")
            elif kind == 1:
                doc.add_circle(x + cw * 0.5, y + ch * 0.5, min(cw, ch) * 0.42, fill=col, layer="02_Main_Artwork")
            elif kind == 2:
                doc.add_polygon([(x + 2, y + 2), (x + cw - 2, y + 2), (x + 2, y + ch - 2)], fill=col, layer="02_Main_Artwork")
            elif kind == 3:
                doc.add_polygon([(x + cw - 2, y + 2), (x + cw - 2, y + ch - 2), (x + 2, y + ch - 2)], fill=col, layer="02_Main_Artwork")
            elif kind == 4:
                # Half-pill horizontal
                doc.add_rect(x + 4, y + ch * 0.25, cw - 8, ch * 0.5, fill=col, rx=min(cw, ch) * 0.24, layer="02_Main_Artwork")
            else:
                # Swiss cross / plus
                t = min(cw, ch) * 0.22
                doc.add_rect(x + cw * 0.5 - t * 0.5, y + 8, t, ch - 16, fill=col, layer="02_Main_Artwork")
                doc.add_rect(x + 8, y + ch * 0.5 - t * 0.5, cw - 16, t, fill=col, layer="02_Main_Artwork")


# 9. Op-Art Kinetik (Non-seamless focal optical warp)
@REGISTRY.register("p1_ar_09", "Op-Art Kinetik", PILLAR, CAT, "kinetic-op-art-illusion")
def gen_kinetic_op_art(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cols = rng.randint(14, 22)
    rows = max(10, int(round(cols * h / w)))
    warp_strength = rng.uniform(0.28, 0.46)
    ctx.record_structure("p1_ar_09", {"cols": cols, "rows": rows, "warp": warp_strength})

    cx, cy = w * 0.5, h * 0.5
    max_r = min(w, h) * 0.46

    def warp(px: float, py: float) -> Point:
        dx, dy = px - cx, py - cy
        d = math.hypot(dx, dy)
        if d < max_r and d > 1e-4:
            u = d / max_r
            factor = 1.0 + warp_strength * math.sin(u * math.pi)
            return (cx + dx * factor, cy + dy * factor)
        return (px, py)

    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                p00 = warp(c * cw, r * ch)
                p10 = warp((c + 1) * cw, r * ch)
                p11 = warp((c + 1) * cw, (r + 1) * ch)
                p01 = warp(c * cw, (r + 1) * ch)
                dist = math.hypot((c + 0.5) * cw - cx, (r + 0.5) * ch - cy)
                col = pal.accent if dist < max_r * 0.35 else pal.ink
                doc.add_polygon([p00, p10, p11, p01], fill=col, layer="02_Main_Artwork")


# 10. Blueprint Arsitektur Presisi
@REGISTRY.register("p1_ar_10", "Blueprint Arsitektur Presisi", PILLAR, CAT, "precision-architectural-blueprint")
def gen_architectural_blueprint(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    grid_step = rng.choice([40.0, 50.0, 60.0])
    ctx.record_structure("p1_ar_10", {"grid": grid_step, "s": ctx.seed % 773})

    # Technical millimeter grid
    grid_c = preblend_hex(pal.primary, pal.bg, 0.22)
    x = 0.0
    while x <= w:
        doc.add_polyline([(x, 0), (x, h)], stroke=grid_c, stroke_width=0.7, layer="01_Background")
        x += grid_step
    y = 0.0
    while y <= h:
        doc.add_polyline([(0, y), (w, y)], stroke=grid_c, stroke_width=0.7, layer="01_Background")
        y += grid_step

    # Architectural floorplan & dome elevation geometry
    pad = min(w, h) * 0.12
    fw, fh = w - 2 * pad, h - 2 * pad
    doc.add_rect(pad, pad, fw, fh, fill=None, stroke=pal.ink, stroke_width=2.6, layer="02_Main_Artwork")
    doc.add_rect(pad + 14, pad + 14, fw - 28, fh - 28, fill=None, stroke=pal.primary, stroke_width=1.2, layer="02_Main_Artwork")

    # Central rotunda & structural cross-axes
    cx, cy = w * 0.5, h * 0.5
    rad = min(fw, fh) * 0.34
    for r_m in (1.0, 0.78, 0.52, 0.25):
        doc.add_circle(cx, cy, rad * r_m, fill=None, stroke=pal.ink if r_m == 1.0 else pal.primary, stroke_width=1.8 if r_m == 1.0 else 1.1, layer="02_Main_Artwork")
    for k in range(8):
        a = math.tau * k / 8
        doc.add_polyline([(cx + rad * 0.25 * math.cos(a), cy + rad * 0.25 * math.sin(a)), (cx + rad * 1.15 * math.cos(a), cy + rad * 1.15 * math.sin(a))], stroke=pal.primary, stroke_width=1.0, layer="02_Main_Artwork")
    # Structural wing bays & dimension callout ticks
    for side in (-1.0, 1.0):
        bx = cx + side * (rad * 1.18) - (0 if side > 0 else fw * 0.16)
        doc.add_rect(bx, cy - rad * 0.65, fw * 0.16, rad * 1.3, fill=None, stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork")
        doc.add_polyline([(bx, cy - rad * 0.65), (bx + fw * 0.16, cy + rad * 0.65)], stroke=pal.accent, stroke_width=1.0, layer="03_Accents")
    # Dimension guide ticks
    doc.add_polyline([(pad, pad - 24), (w - pad, pad - 24)], stroke=pal.accent, stroke_width=1.3, layer="03_Accents")
    for tx in (pad, cx, w - pad):
        doc.add_polyline([(tx, pad - 32), (tx, pad - 16)], stroke=pal.accent, stroke_width=1.5, layer="03_Accents")
