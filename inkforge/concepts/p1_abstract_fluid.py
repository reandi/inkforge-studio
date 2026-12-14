"""Pillar 1, Category 1: Abstrak Mewah, Fluid & Marmer (10 Structurally Distinct Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List, Tuple

import numpy as np

from ..core.art_director import select_focal_anchor, tapered_ribbon_polygon
from ..core.color import adjust_lightness, preblend_hex
from ..core.scene import GradientStop, LinearGradient, Point, RadialGradient
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 1: Visual & Presentasi"
CAT = "Abstrak Mewah, Fluid & Marmer"


def _marching_squares_contours(field: np.ndarray, level: float, w: float, h: float) -> List[List[Point]]:
    """Extract clean iso-contour polylines from a 2D scalar field using Marching Squares."""
    ny, nx = field.shape
    dx = w / (nx - 1)
    dy = h / (ny - 1)
    segments: List[Tuple[Point, Point]] = []

    def interp(v1: float, v2: float, p1: Point, p2: Point) -> Point:
        denom = v2 - v1
        t = 0.5 if abs(denom) < 1e-8 else max(0.0, min(1.0, (level - v1) / denom))
        return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))

    for j in range(ny - 1):
        y0, y1 = j * dy, (j + 1) * dy
        for i in range(nx - 1):
            x0, x1 = i * dx, (i + 1) * dx
            v00 = float(field[j, i])
            v10 = float(field[j, i + 1])
            v11 = float(field[j + 1, i + 1])
            v01 = float(field[j + 1, i])
            idx = (1 if v00 >= level else 0) | (2 if v10 >= level else 0) | (4 if v11 >= level else 0) | (8 if v01 >= level else 0)
            if idx == 0 or idx == 15:
                continue
            pts: List[Point] = []
            if (idx & 1) != ((idx >> 1) & 1):
                pts.append(interp(v00, v10, (x0, y0), (x1, y0)))
            if ((idx >> 1) & 1) != ((idx >> 2) & 1):
                pts.append(interp(v10, v11, (x1, y0), (x1, y1)))
            if ((idx >> 2) & 1) != ((idx >> 3) & 1):
                pts.append(interp(v11, v01, (x1, y1), (x0, y1)))
            if ((idx >> 3) & 1) != (idx & 1):
                pts.append(interp(v01, v00, (x0, y1), (x0, y0)))
            if len(pts) >= 2:
                segments.append((pts[0], pts[1]))
            if len(pts) == 4:
                segments.append((pts[2], pts[3]))

    # Stitch segments into continuous polylines
    def _q(p: Point) -> Tuple[int, int]:
        return (int(round(p[0] * 4)), int(round(p[1] * 4)))

    adj: dict[Tuple[int, int], List[int]] = {}
    for s_i, (a, b) in enumerate(segments):
        adj.setdefault(_q(a), []).append(s_i)
        adj.setdefault(_q(b), []).append(s_i)

    used = [False] * len(segments)
    chains: List[List[Point]] = []
    for s_i in range(len(segments)):
        if used[s_i]:
            continue
        used[s_i] = True
        a, b = segments[s_i]
        chain = [a, b]
        # Extend forward
        while True:
            key = _q(chain[-1])
            nxt_idx = next((idx for idx in adj.get(key, []) if not used[idx]), None)
            if nxt_idx is None:
                break
            used[nxt_idx] = True
            sa, sb = segments[nxt_idx]
            chain.append(sb if _q(sa) == key else sa)
        # Extend backward
        while True:
            key = _q(chain[0])
            nxt_idx = next((idx for idx in adj.get(key, []) if not used[idx]), None)
            if nxt_idx is None:
                break
            used[nxt_idx] = True
            sa, sb = segments[nxt_idx]
            chain.insert(0, sb if _q(sa) == key else sa)
        if len(chain) >= 4:
            chains.append(chain)
    return chains


# 1. Reaction-Diffusion Marmer / Koral (Gray-Scott PDE simulation -> vector contours)
@REGISTRY.register("p1_ab_01", "Reaction-Diffusion Marmer & Koral", PILLAR, CAT, "reaction-diffusion-marble")
def gen_reaction_diffusion(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    # Fast Gray-Scott PDE simulation on coarse grid -> smooth organic coral/marble bands
    nx, ny = 52, 34
    u = np.ones((ny, nx), dtype=np.float32)
    v = np.zeros((ny, nx), dtype=np.float32)
    n_seeds = rng.randint(6, 12)
    f_param = rng.choice([0.037, 0.042, 0.054])
    k_param = rng.choice([0.060, 0.062, 0.064])
    ctx.record_structure("p1_ab_01", {"seeds": n_seeds, "f": f_param, "k": k_param, "s": ctx.seed % 997})

    for _ in range(n_seeds):
        cx = rng.randint(5, nx - 6)
        cy = rng.randint(5, ny - 6)
        rad = rng.randint(2, 4)
        u[cy - rad:cy + rad, cx - rad:cx + rad] = 0.5
        v[cy - rad:cy + rad, cx - rad:cx + rad] = 0.25

    du, dv = 0.16, 0.08
    for _ in range(180):
        lu = (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1) - 4 * u)
        lv = (np.roll(v, 1, 0) + np.roll(v, -1, 0) + np.roll(v, 1, 1) + np.roll(v, -1, 1) - 4 * v)
        uvv = u * v * v
        u += du * lu - uvv + f_param * (1.0 - u)
        v += dv * lv + uvv - (f_param + k_param) * v
        np.clip(u, 0.0, 1.0, out=u)
        np.clip(v, 0.0, 1.0, out=v)

    levels = [0.10, 0.18, 0.26, 0.34]
    colors = [preblend_hex(pal.secondary, pal.bg, 0.45), pal.secondary, pal.primary, pal.accent]
    widths = [2.0, 3.2, 4.2, 2.2]
    for lv, col, sw in zip(levels, colors, widths):
        chains = _marching_squares_contours(v, lv, w, h)
        for ch in chains:
            if len(ch) >= 5 and math.hypot(ch[0][0] - ch[-1][0], ch[0][1] - ch[-1][1]) < 45.0:
                doc.add_polygon(ch, fill=preblend_hex(col, pal.bg, 0.55), stroke=col, stroke_width=sw * 0.6, layer="02_Main_Artwork")
            else:
                doc.add_polyline(ch, stroke=col, stroke_width=sw, layer="02_Main_Artwork")


# 2. Wave Mesh Jaring Sutra Bezier
@REGISTRY.register("p1_ab_02", "Wave Mesh Jaring Sutra Bézier", PILLAR, CAT, "silk-bezier-wave-mesh")
def gen_wave_mesh(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    grad = LinearGradient(doc.next_gradient_id("bg"), 0, 0, w, h, (
        GradientStop(0.0, pal.bg), GradientStop(1.0, pal.surface),
    ))
    doc.add_background(grad)

    n_lines = rng.randint(24, 38)
    freq1 = rng.uniform(1.2, 2.8)
    freq2 = rng.uniform(0.6, 1.8)
    phase = rng.uniform(0.0, math.tau)
    amp = h * rng.uniform(0.14, 0.26)
    tilt = rng.uniform(-0.22, 0.22)
    ctx.record_structure("p1_ab_02", {"n": n_lines, "f1": freq1, "f2": freq2, "tilt": tilt})

    for i in range(n_lines):
        t = i / max(1, n_lines - 1)
        y_base = h * (0.22 + 0.56 * t)
        pts: List[Point] = []
        steps = 48
        for s in range(steps + 1):
            u = s / steps
            x = u * w
            wave = (
                amp * math.sin(u * math.tau * freq1 + phase + t * 2.2)
                + amp * 0.45 * math.cos(u * math.tau * freq2 - t * 3.1)
            ) * (0.4 + 0.6 * math.sin(u * math.pi))
            y = y_base + wave + (u - 0.5) * h * tilt
            pts.append((x, y))
        col = preblend_hex(pal.primary, pal.accent, t) if i % 3 else pal.accent
        sw = 1.2 + 2.0 * math.sin(t * math.pi)
        doc.add_polyline(pts, stroke=col, stroke_width=sw, layer="02_Main_Artwork")


# 3. 3D Papercut Berlapis Berbayangan Solid
@REGISTRY.register("p1_ab_03", "3D Papercut Berlapis Berbayangan Solid", PILLAR, CAT, "3d-layered-papercut")
def gen_papercut_layers(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_layers = rng.randint(6, 9)
    orientation = rng.choice(["horizontal", "radial", "diagonal"])
    seed_phase = rng.uniform(0.0, math.tau)
    ctx.record_structure("p1_ab_03", {"layers": n_layers, "orient": orientation, "ph": seed_phase})

    dx_s, dy_s = ctx.light.shadow_offset(10.0)
    shades = [preblend_hex(pal.primary, pal.bg, 0.18 + 0.82 * (i / max(1, n_layers - 1))) for i in range(n_layers)]
    shades[-1] = pal.accent

    if orientation == "radial":
        cx, cy = select_focal_anchor(w, h, rng, "thirds")
        max_r = math.hypot(w, h) * 0.62
        for i in range(n_layers):
            r_base = max_r * (1.0 - i / (n_layers + 0.6))
            pts: List[Point] = []
            n_seg = 48
            for k in range(n_seg):
                a = math.tau * k / n_seg
                wobble = 1.0 + 0.14 * math.sin(3 * a + seed_phase + i * 0.7) + 0.08 * math.cos(5 * a - i)
                pts.append((cx + r_base * wobble * math.cos(a), cy + r_base * wobble * math.sin(a)))
            shadow_pts = [(x + dx_s, y + dy_s) for x, y in pts]
            doc.add_polygon(shadow_pts, fill=adjust_lightness(shades[i], -0.22), layer="02_Main_Artwork", role="shadow")
            doc.add_polygon(pts, fill=shades[i], layer="02_Main_Artwork")
    else:
        for i in range(n_layers):
            t = (i + 1) / (n_layers + 1)
            y0 = h * (0.14 + 0.76 * t)
            pts = [(0.0, h), (0.0, y0)]
            steps = 36
            for s in range(steps + 1):
                u = s / steps
                x = u * w
                diag = (u - 0.5) * h * 0.25 if orientation == "diagonal" else 0.0
                y = y0 + diag + h * 0.07 * math.sin(u * math.tau * (1.2 + i * 0.15) + seed_phase + i * 0.9)
                pts.append((x, y))
            pts.append((w, h))
            shadow_pts = [(x + dx_s * 0.6, y - abs(dy_s) * 0.8) for x, y in pts]
            doc.add_polygon(shadow_pts, fill=adjust_lightness(shades[i], -0.24), layer="02_Main_Artwork", role="shadow")
            doc.add_polygon(pts, fill=shades[i], layer="02_Main_Artwork")


# 4. Flow Field Garis Arus Organik (Curl-like trigonometric vector field + tapered ribbons)
@REGISTRY.register("p1_ab_04", "Flow Field Garis Arus Organik", PILLAR, CAT, "organic-flow-field")
def gen_flow_field(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    freq = rng.uniform(1.8, 3.8)
    n_stream = rng.randint(55, 95)
    phase_x = rng.uniform(0.0, math.tau)
    phase_y = rng.uniform(0.0, math.tau)
    ctx.record_structure("p1_ab_04", {"freq": freq, "n": n_stream, "px": phase_x, "py": phase_y})

    def angle_at(x: float, y: float) -> float:
        nx, ny = x / w * freq, y / h * freq
        return (
            math.sin(nx * math.pi + phase_x) * math.cos(ny * math.pi + phase_y) * math.pi
            + 0.65 * math.sin((nx + ny) * 2.1 + phase_x)
        )

    step_len = min(w, h) * 0.018
    for idx in range(n_stream):
        x = rng.uniform(w * 0.03, w * 0.97)
        y = rng.uniform(h * 0.03, h * 0.97)
        spine: List[Point] = [(x, y)]
        for _ in range(rng.randint(18, 38)):
            a = angle_at(x, y)
            x += math.cos(a) * step_len
            y += math.sin(a) * step_len
            if x < -10 or x > w + 10 or y < -10 or y > h + 10:
                break
            spine.append((x, y))
        if len(spine) >= 5:
            col = [pal.primary, pal.secondary, pal.accent, preblend_hex(pal.primary, pal.bg, 0.5)][idx % 4]
            ribbon = tapered_ribbon_polygon(spine, 1.0, rng.uniform(4.5, 11.0), 0.8)
            doc.add_polygon(ribbon, fill=col, layer="02_Main_Artwork")


# 5. Prismatik Glass (Pre-blend solid tanpa opacity)
@REGISTRY.register("p1_ab_05", "Prismatik Glass Pre-Blend Solid", PILLAR, CAT, "prismatic-solid-glass")
def gen_prismatic_glass(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_panels = rng.randint(12, 22)
    slant = rng.uniform(0.12, 0.38)
    ctx.record_structure("p1_ab_05", {"panels": n_panels, "slant": slant, "s": ctx.seed % 991})

    band_w = w / n_panels
    for i in range(n_panels):
        x0 = i * band_w
        x1 = x0 + band_w * rng.uniform(0.95, 1.35)
        skew = h * slant * (1 if i % 2 == 0 else -0.4)
        pts = [(x0, 0.0), (x1, 0.0), (x1 + skew, h), (x0 + skew, h)]
        t = i / max(1, n_panels - 1)
        c1 = preblend_hex(pal.primary, pal.bg, 0.25 + 0.55 * abs(math.sin(t * math.pi)))
        c2 = preblend_hex(pal.accent, pal.surface, 0.35 + 0.45 * abs(math.cos(t * math.pi)))
        grad = LinearGradient(doc.next_gradient_id("prism"), x0, 0, x1 + skew, h, (
            GradientStop(0.0, c1),
            GradientStop(0.5, preblend_hex(c1, c2, 0.5)),
            GradientStop(1.0, c2),
        ))
        doc.add_polygon(pts, fill=grad, stroke=preblend_hex(pal.surface, pal.ink, 0.15), stroke_width=1.0, layer="02_Main_Artwork")

    # Sharp refractive cross-shards pre-blended solidly
    for k in range(5):
        sx = rng.uniform(w * 0.1, w * 0.85)
        sy = rng.uniform(h * 0.1, h * 0.85)
        sr = min(w, h) * rng.uniform(0.10, 0.24)
        ang = rng.uniform(0.0, math.pi)
        tri = [
            (sx + sr * math.cos(ang), sy + sr * math.sin(ang)),
            (sx + sr * math.cos(ang + 2.1), sy + sr * math.sin(ang + 2.1)),
            (sx + sr * 0.7 * math.cos(ang + 4.2), sy + sr * 0.7 * math.sin(ang + 4.2)),
        ]
        shard_col = preblend_hex(pal.accent if k % 2 == 0 else pal.primary, pal.surface, 0.62)
        doc.add_polygon(tri, fill=shard_col, layer="03_Accents")


# 6. Liquid Aurora Tirai Warna
@REGISTRY.register("p1_ab_06", "Liquid Aurora Tirai Warna", PILLAR, CAT, "liquid-aurora-curtain")
def gen_liquid_aurora(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_curtains = rng.randint(5, 8)
    phase = rng.uniform(0.0, math.tau)
    ctx.record_structure("p1_ab_06", {"curtains": n_curtains, "ph": phase})

    for c_i in range(n_curtains):
        t = c_i / max(1, n_curtains - 1)
        top_y = h * (0.08 + 0.32 * t)
        bot_y = h * (0.52 + 0.38 * t)
        top_pts: List[Point] = []
        bot_pts: List[Point] = []
        steps = 40
        for s in range(steps + 1):
            u = s / steps
            x = u * w
            w1 = h * 0.11 * math.sin(u * math.tau * 1.3 + phase + c_i * 0.9)
            w2 = h * 0.08 * math.cos(u * math.tau * 2.1 - phase + c_i * 0.6)
            top_pts.append((x, top_y + w1))
            bot_pts.append((x, bot_y + w2))
        poly = top_pts + list(reversed(bot_pts))
        col_top = preblend_hex(pal.primary, pal.accent, t)
        col_bot = preblend_hex(pal.secondary, pal.bg, 0.35 + 0.4 * t)
        grad = LinearGradient(doc.next_gradient_id("aur"), 0, top_y, 0, bot_y, (
            GradientStop(0.0, col_top),
            GradientStop(0.55, preblend_hex(col_top, col_bot, 0.5)),
            GradientStop(1.0, col_bot),
        ))
        doc.add_polygon(poly, fill=grad, layer="02_Main_Artwork")


# 7. Ribbon Interlace Anyaman Pita
@REGISTRY.register("p1_ab_07", "Ribbon Interlace Anyaman Pita", PILLAR, CAT, "ribbon-interlace-weave")
def gen_ribbon_interlace(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_ribbons = rng.randint(6, 11)
    freq = rng.uniform(1.2, 2.6)
    ctx.record_structure("p1_ab_07", {"n": n_ribbons, "freq": freq, "s": ctx.seed % 983})

    for i in range(n_ribbons):
        t = i / max(1, n_ribbons - 1)
        vertical = i % 2 == 1
        spine: List[Point] = []
        steps = 44
        for s in range(steps + 1):
            u = s / steps
            if not vertical:
                x = u * w
                y = h * (0.15 + 0.70 * t) + h * 0.12 * math.sin(u * math.tau * freq + i * 1.1)
            else:
                y = u * h
                x = w * (0.15 + 0.70 * t) + w * 0.10 * math.cos(u * math.tau * freq + i * 0.9)
            spine.append((x, y))
        rw = min(w, h) * rng.uniform(0.032, 0.058)
        poly = tapered_ribbon_polygon(spine, rw * 0.6, rw, rw * 0.6)
        c_start = pal.primary if i % 3 == 0 else (pal.secondary if i % 3 == 1 else pal.accent)
        c_end = adjust_lightness(c_start, 0.14)
        grad = LinearGradient(doc.next_gradient_id("rib"), spine[0][0], spine[0][1], spine[-1][0], spine[-1][1], (
            GradientStop(0.0, c_start), GradientStop(1.0, c_end),
        ))
        doc.add_polygon(poly, fill=grad, stroke=pal.bg, stroke_width=2.5, layer="02_Main_Artwork")


# 8. Faceted Crystal Pecahan Permata (Low-Poly Voronoi/Delaunay-like faceted mesh)
@REGISTRY.register("p1_ab_08", "Faceted Crystal Pecahan Permata", PILLAR, CAT, "faceted-crystal-gem")
def gen_faceted_crystal(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cols = rng.randint(6, 10)
    rows = rng.randint(4, 7)
    jitter = rng.uniform(0.24, 0.42)
    ctx.record_structure("p1_ab_08", {"cols": cols, "rows": rows, "jit": jitter, "s": ctx.seed % 977})

    grid: List[List[Point]] = []
    cw, ch = w / cols, h / rows
    for r in range(rows + 1):
        row_pts: List[Point] = []
        for c in range(cols + 1):
            x = c * cw
            y = r * ch
            if 0 < c < cols:
                x += rng.uniform(-cw * jitter, cw * jitter)
            if 0 < r < rows:
                y += rng.uniform(-ch * jitter, ch * jitter)
            row_pts.append((x, y))
        grid.append(row_pts)

    lx, ly = math.cos(math.radians(ctx.light.angle_deg)), math.sin(math.radians(ctx.light.angle_deg))
    for r in range(rows):
        for c in range(cols):
            p00, p10 = grid[r][c], grid[r][c + 1]
            p01, p11 = grid[r + 1][c], grid[r + 1][c + 1]
            tris = [(p00, p10, p11), (p00, p11, p01)] if (r + c) % 2 == 0 else [(p00, p10, p01), (p10, p11, p01)]
            for t_idx, tri in enumerate(tris):
                cx = sum(p[0] for p in tri) / 3.0
                cy = sum(p[1] for p in tri) / 3.0
                u = cx / w
                v = cy / h
                shade_val = (u * lx + v * ly) * 0.16 + (0.04 if t_idx == 0 else -0.04)
                base_col = pal.primary if (r + c + t_idx) % 4 != 0 else pal.accent
                if (r + c) % 3 == 0:
                    base_col = pal.secondary
                facet_col = adjust_lightness(preblend_hex(base_col, pal.surface, 0.72), shade_val)
                doc.add_polygon(list(tri), fill=facet_col, stroke=adjust_lightness(facet_col, -0.06), stroke_width=0.7, layer="02_Main_Artwork")


# 9. Soft Bokeh Radial Murni (Solid radial gradients without opacity)
@REGISTRY.register("p1_ab_09", "Soft Bokeh Radial Murni", PILLAR, CAT, "soft-radial-bokeh")
def gen_soft_bokeh(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    bg_grad = LinearGradient(doc.next_gradient_id("bg"), 0, 0, w, h, (
        GradientStop(0.0, pal.bg), GradientStop(1.0, adjust_lightness(pal.bg, -0.06)),
    ))
    doc.add_background(bg_grad)

    n_orbs = rng.randint(18, 30)
    focal = select_focal_anchor(w, h, rng, "golden")
    ctx.record_structure("p1_ab_09", {"orbs": n_orbs, "fx": focal[0] / w, "fy": focal[1] / h, "s": ctx.seed % 971})

    for i in range(n_orbs):
        spread = min(w, h) * rng.uniform(0.12, 0.55)
        ang = rng.uniform(0.0, math.tau)
        cx = focal[0] + math.cos(ang) * spread * rng.uniform(0.4, 1.3)
        cy = focal[1] + math.sin(ang) * spread * rng.uniform(0.4, 1.1)
        r = min(w, h) * rng.uniform(0.04, 0.18)
        base_c = [pal.primary, pal.secondary, pal.accent][i % 3]
        inner = preblend_hex(base_c, pal.surface, 0.75)
        mid = preblend_hex(base_c, pal.bg, 0.42)
        edge = preblend_hex(base_c, pal.bg, 0.08)
        rg = RadialGradient(doc.next_gradient_id("bok"), cx, cy, r, cx - r * 0.2, cy - r * 0.2, (
            GradientStop(0.0, inner),
            GradientStop(0.65, mid),
            GradientStop(1.0, edge),
        ))
        doc.add_circle(cx, cy, r, fill=rg, layer="02_Main_Artwork")
        if i % 4 == 0:
            doc.add_circle(cx, cy, r * 0.86, fill=None, stroke=preblend_hex(pal.accent, pal.bg, 0.55), stroke_width=1.4, layer="03_Accents")


# 10. Organic Fluid Blobs (Superformula / Fourier harmonic organic blobs)
@REGISTRY.register("p1_ab_10", "Organic Fluid Blobs", PILLAR, CAT, "organic-fluid-blobs")
def gen_organic_blobs(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_blobs = rng.randint(5, 9)
    focal = select_focal_anchor(w, h, rng, "thirds")
    ctx.record_structure("p1_ab_10", {"blobs": n_blobs, "fx": focal[0] / w, "s": ctx.seed % 967})

    for b_i in range(n_blobs):
        cx = focal[0] + rng.uniform(-w * 0.34, w * 0.34)
        cy = focal[1] + rng.uniform(-h * 0.32, h * 0.32)
        base_r = min(w, h) * rng.uniform(0.11, 0.28)
        k1, k2 = rng.randint(2, 4), rng.randint(3, 6)
        a1, a2 = rng.uniform(0.10, 0.24), rng.uniform(0.05, 0.14)
        p1, p2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
        pts: List[Point] = []
        n_seg = 64
        for s in range(n_seg):
            ang = math.tau * s / n_seg
            rad = base_r * (1.0 + a1 * math.sin(k1 * ang + p1) + a2 * math.cos(k2 * ang + p2))
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        col = [pal.primary, pal.secondary, pal.accent, preblend_hex(pal.primary, pal.surface, 0.55)][b_i % 4]
        grad = RadialGradient(doc.next_gradient_id("blob"), cx, cy, base_r * 1.2, cx - base_r * 0.25, cy - base_r * 0.25, (
            GradientStop(0.0, adjust_lightness(col, 0.12)),
            GradientStop(1.0, adjust_lightness(col, -0.06)),
        ))
        doc.add_polygon(pts, fill=grad, layer="02_Main_Artwork")
        if b_i % 2 == 0:
            # Fine editorial contour outline offset slightly
            off_pts = [(x + 12.0, y - 10.0) for x, y in pts]
            doc.add_polyline(off_pts, stroke=pal.ink, stroke_width=1.4, closed=True, layer="03_Accents")
