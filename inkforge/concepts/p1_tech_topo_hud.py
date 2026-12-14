"""Pillar 1, Category 5: Teknologi, Data, Topografi & Sci-Fi HUD (10 Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List, Tuple

import numpy as np

from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import regular_polygon_points
from ..core.scene import Point
from .base import GenerationContext, REGISTRY
from .p1_abstract_fluid import _marching_squares_contours

PILLAR = "Pilar 1: Visual & Presentasi"
CAT = "Teknologi, Data, Topografi & Sci-Fi HUD"


# 1. Peta Kontur Topografi (Marching Squares)
@REGISTRY.register("p1_tc_01", "Peta Kontur Topografi (Marching Squares)", PILLAR, CAT, "topographic-contour-map")
def gen_topographic_contours(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    nx, ny = 64, 42
    n_peaks = rng.randint(4, 7)
    n_levels = rng.randint(11, 17)
    ctx.record_structure("p1_tc_01", {"peaks": n_peaks, "levels": n_levels, "s": ctx.seed % 769})

    xs = np.linspace(0.0, 1.0, nx)
    ys = np.linspace(0.0, 1.0, ny)
    X, Y = np.meshgrid(xs, ys)
    Z = np.zeros_like(X)
    for _ in range(n_peaks):
        px, py = rng.uniform(0.12, 0.88), rng.uniform(0.12, 0.88)
        sx, sy = rng.uniform(0.10, 0.28), rng.uniform(0.10, 0.28)
        amp = rng.uniform(0.5, 1.3)
        Z += amp * np.exp(-(((X - px) ** 2) / (2 * sx * sx) + ((Y - py) ** 2) / (2 * sy * sy)))

    zmin, zmax = float(Z.min()), float(Z.max())
    for lv_i in range(1, n_levels):
        t = lv_i / n_levels
        level = zmin + (zmax - zmin) * t
        chains = _marching_squares_contours(Z, level, w, h)
        is_index = lv_i % 4 == 0
        col = pal.accent if is_index else preblend_hex(pal.primary, pal.bg, 0.35 + 0.6 * t)
        sw = 2.4 if is_index else 1.25
        for ch in chains:
            doc.add_polyline(ch, stroke=col, stroke_width=sw, layer="02_Main_Artwork")


# 2. Radar Sci-Fi HUD Telemetri
@REGISTRY.register("p1_tc_02", "Radar Sci-Fi HUD Telemetri", PILLAR, CAT, "scifi-radar-hud-telemetry")
def gen_scifi_hud(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    R = min(w, h) * 0.40
    n_rings = rng.randint(5, 8)
    n_ticks = rng.choice([36, 48, 72])
    ctx.record_structure("p1_tc_02", {"rings": n_rings, "ticks": n_ticks, "s": ctx.seed % 761})

    # Concentric radar circles
    for i in range(1, n_rings + 1):
        rr = R * i / n_rings
        doc.add_circle(cx, cy, rr, fill=None, stroke=preblend_hex(pal.primary, pal.bg, 0.35 + 0.5 * (i / n_rings)), stroke_width=1.8 if i == n_rings else 1.0, layer="02_Main_Artwork")

    # Degree dial ticks
    for k in range(n_ticks):
        a = math.tau * k / n_ticks
        is_major = k % 6 == 0
        r0 = R * (0.91 if is_major else 0.95)
        r1 = R * 1.02
        doc.add_polyline([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], stroke=pal.accent if is_major else pal.primary, stroke_width=2.0 if is_major else 1.0, layer="02_Main_Artwork")

    # Segmented telemetry arcs
    for arc_i in range(4):
        rr = R * rng.uniform(0.45, 0.85)
        a0 = rng.uniform(0, math.tau)
        span = rng.uniform(0.4, 1.3)
        pts = [(cx + rr * math.cos(a0 + span * s / 20), cy + rr * math.sin(a0 + span * s / 20)) for s in range(21)]
        doc.add_polyline(pts, stroke=pal.accent if arc_i % 2 == 0 else pal.secondary, stroke_width=5.5, layer="03_Accents")

    # Crosshair & corner HUD brackets
    doc.add_polyline([(cx - R * 1.12, cy), (cx + R * 1.12, cy)], stroke=preblend_hex(pal.primary, pal.bg, 0.45), stroke_width=1.0, layer="02_Main_Artwork")
    doc.add_polyline([(cx, cy - R * 1.12), (cx, cy + R * 1.12)], stroke=preblend_hex(pal.primary, pal.bg, 0.45), stroke_width=1.0, layer="02_Main_Artwork")
    pad = min(w, h) * 0.08
    bl = 48.0
    for bx, by, sx, sy in ((pad, pad, 1, 1), (w - pad, pad, -1, 1), (w - pad, h - pad, -1, -1), (pad, h - pad, 1, -1)):
        doc.add_polyline([(bx, by + sy * bl), (bx, by), (bx + sx * bl, by)], stroke=pal.accent, stroke_width=2.6, layer="03_Accents")


# 3. Sirkuit PCB Presisi (45-degree Manhattan + Octilinear traces & pads)
@REGISTRY.register("p1_tc_03", "Sirkuit PCB Presisi", PILLAR, CAT, "precision-pcb-circuit")
def gen_pcb_circuit(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_traces = rng.randint(28, 44)
    grid = rng.choice([24.0, 32.0])
    ctx.record_structure("p1_tc_03", {"traces": n_traces, "grid": grid, "s": ctx.seed % 757})

    # Central microchip hub
    cx, cy = round((w * 0.5) / grid) * grid, round((h * 0.5) / grid) * grid
    chip_s = grid * 4
    doc.add_rect(cx - chip_s * 0.5, cy - chip_s * 0.5, chip_s, chip_s, fill=pal.surface, stroke=pal.accent, stroke_width=2.8, layer="03_Accents", rx=6.0)
    doc.add_rect(cx - chip_s * 0.28, cy - chip_s * 0.28, chip_s * 0.56, chip_s * 0.56, fill=pal.primary, layer="03_Accents", rx=3.0)

    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
    for i in range(n_traces):
        gx = rng.randint(2, int(w // grid) - 2) * grid
        gy = rng.randint(2, int(h // grid) - 2) * grid
        pts: List[Point] = [(gx, gy)]
        d_idx = rng.randrange(4)
        for _ in range(rng.randint(3, 6)):
            dx, dy = dirs[d_idx]
            steps = rng.randint(2, 5)
            nx = max(grid, min(w - grid, gx + dx * steps * grid))
            ny = max(grid, min(h - grid, gy + dy * steps * grid))
            if (nx, ny) != (gx, gy):
                pts.append((nx, ny))
                gx, gy = nx, ny
            # 45-degree turn
            d_idx = rng.randrange(8)
        col = pal.primary if i % 3 != 0 else pal.secondary
        doc.add_polyline(pts, stroke=col, stroke_width=2.6 if i % 4 == 0 else 1.7, layer="02_Main_Artwork")
        # Solder vias at start and end
        for px, py in (pts[0], pts[-1]):
            doc.add_circle(px, py, 6.5, fill=pal.bg, stroke=pal.accent if i % 3 == 0 else col, stroke_width=2.2, layer="03_Accents")


# 4. Konstelasi Jaringan Partikel
@REGISTRY.register("p1_tc_04", "Konstelasi Jaringan Partikel", PILLAR, CAT, "particle-network-constellation")
def gen_particle_constellation(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_nodes = rng.randint(42, 68)
    threshold = min(w, h) * rng.uniform(0.18, 0.25)
    ctx.record_structure("p1_tc_04", {"nodes": n_nodes, "thr": threshold / min(w, h), "s": ctx.seed % 751})

    nodes = [(rng.uniform(w * 0.05, w * 0.95), rng.uniform(h * 0.05, h * 0.95)) for _ in range(n_nodes)]
    for i in range(n_nodes):
        x1, y1 = nodes[i]
        for j in range(i + 1, n_nodes):
            x2, y2 = nodes[j]
            d = math.hypot(x2 - x1, y2 - y1)
            if d < threshold:
                strength = 1.0 - d / threshold
                col = preblend_hex(pal.primary, pal.bg, 0.22 + 0.65 * strength)
                doc.add_polyline([(x1, y1), (x2, y2)], stroke=col, stroke_width=0.8 + 1.4 * strength, layer="02_Main_Artwork")

    for i, (nx, ny) in enumerate(nodes):
        r = rng.uniform(3.2, 8.5)
        is_hub = i % 7 == 0
        doc.add_circle(nx, ny, r * (1.5 if is_hub else 1.0), fill=pal.accent if is_hub else pal.primary, stroke=pal.bg, stroke_width=1.5, layer="03_Accents")
        if is_hub:
            doc.add_circle(nx, ny, r * 2.5, fill=None, stroke=preblend_hex(pal.accent, pal.bg, 0.55), stroke_width=1.2, layer="03_Accents")


# 5. Heliks DNA / Molekul Abstrak
@REGISTRY.register("p1_tc_05", "Heliks DNA & Molekul Abstrak", PILLAR, CAT, "dna-helix-molecular")
def gen_dna_helix(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    turns = rng.uniform(2.0, 3.2)
    n_rungs = rng.randint(24, 36)
    tilt = rng.uniform(-0.22, 0.22)
    ctx.record_structure("p1_tc_05", {"turns": turns, "rungs": n_rungs, "tilt": tilt})

    amp = min(w, h) * 0.20
    s1: List[Point] = []
    s2: List[Point] = []
    for i in range(n_rungs + 1):
        t = i / n_rungs
        x = w * (0.08 + 0.84 * t)
        cy = h * (0.5 + (t - 0.5) * tilt)
        ang = t * math.tau * turns
        y1 = cy + amp * math.sin(ang)
        y2 = cy - amp * math.sin(ang)
        s1.append((x, y1))
        s2.append((x, y2))
        if i % 2 == 0:
            depth = abs(math.cos(ang))
            doc.add_polyline([(x, y1), (x, y2)], stroke=preblend_hex(pal.secondary, pal.bg, 0.35 + 0.6 * depth), stroke_width=2.0 + 1.5 * depth, layer="02_Main_Artwork")
            doc.add_circle(x, y1, 5.5 + 3.5 * depth, fill=pal.primary, stroke=pal.bg, stroke_width=1.2, layer="03_Accents")
            doc.add_circle(x, y2, 5.5 + 3.5 * depth, fill=pal.accent, stroke=pal.bg, stroke_width=1.2, layer="03_Accents")

    doc.add_polyline(s1, stroke=pal.primary, stroke_width=4.0, layer="02_Main_Artwork")
    doc.add_polyline(s2, stroke=pal.accent, stroke_width=4.0, layer="02_Main_Artwork")


# 6. Spektrum Audio & Equalizer
@REGISTRY.register("p1_tc_06", "Spektrum Audio & Equalizer", PILLAR, CAT, "audio-spectrum-equalizer")
def gen_audio_spectrum(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_bars = rng.randint(40, 68)
    f1, f2 = rng.uniform(2.0, 4.5), rng.uniform(5.0, 9.0)
    ph = rng.uniform(0, math.tau)
    ctx.record_structure("p1_tc_06", {"bars": n_bars, "f1": f1, "f2": f2})

    pad_x = w * 0.08
    usable_w = w - 2 * pad_x
    bar_step = usable_w / n_bars
    bar_w = bar_step * 0.58
    cy = h * 0.5

    for i in range(n_bars):
        u = i / max(1, n_bars - 1)
        env = math.sin(u * math.pi) ** 0.75
        amp = env * (0.32 + 0.45 * abs(math.sin(u * math.tau * f1 + ph)) + 0.23 * abs(math.cos(u * math.tau * f2)))
        bh = max(14.0, h * 0.68 * amp)
        bx = pad_x + i * bar_step
        col = preblend_hex(pal.primary, pal.accent, u)
        doc.add_rect(bx, cy - bh * 0.5, bar_w, bh, fill=col, rx=bar_w * 0.45, layer="02_Main_Artwork")
        # Peak indicator caps
        doc.add_circle(bx + bar_w * 0.5, cy - bh * 0.5 - 12.0, bar_w * 0.35, fill=pal.accent, layer="03_Accents")
        doc.add_circle(bx + bar_w * 0.5, cy + bh * 0.5 + 12.0, bar_w * 0.35, fill=pal.secondary, layer="03_Accents")


# 7. Grid Perspektif 3D Synth / Tech
@REGISTRY.register("p1_tc_07", "Grid Perspektif 3D Synth & Tech", PILLAR, CAT, "3d-perspective-tech-grid")
def gen_perspective_grid(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    horizon = h * rng.uniform(0.42, 0.54)
    n_rays = rng.randint(16, 26)
    n_rows = rng.randint(12, 18)
    ctx.record_structure("p1_tc_07", {"hor": horizon / h, "rays": n_rays, "rows": n_rows})

    vp_x = w * 0.5
    # Segmented retro-tech horizon sun
    sun_r = min(w, h) * 0.19
    sun_cy = horizon - sun_r * 0.35
    doc.add_circle(vp_x, sun_cy, sun_r, fill=pal.accent, layer="02_Main_Artwork")
    for s in range(5):
        sy = horizon - s * (sun_r * 0.17)
        sh = 3.0 + (5 - s) * 1.6
        doc.add_rect(vp_x - sun_r * 1.1, sy - sh, sun_r * 2.2, sh, fill=pal.bg, layer="02_Main_Artwork")

    # Mask below horizon solidly
    doc.add_rect(0, horizon, w, h - horizon, fill=adjust_lightness(pal.bg, -0.04), layer="02_Main_Artwork")
    # Perspective rays from vanishing point
    for i in range(-n_rays // 2, n_rays // 2 + 1):
        bx = vp_x + i * (w * 1.6 / n_rays)
        doc.add_polyline([(vp_x, horizon), (bx, h)], stroke=pal.primary, stroke_width=1.5, layer="03_Accents")
    # Exponentially spaced depth horizontals
    for j in range(1, n_rows + 1):
        t = (j / n_rows) ** 2.1
        y = horizon + (h - horizon) * t
        doc.add_polyline([(0, y), (w, y)], stroke=preblend_hex(pal.accent, pal.primary, t), stroke_width=1.0 + 1.8 * t, layer="03_Accents")
    doc.add_polyline([(0, horizon), (w, horizon)], stroke=pal.accent, stroke_width=2.6, layer="03_Accents")


# 8. Mesh Delaunay Triangulasi (Bowyer-Watson 2D Delaunay triangulation)
@REGISTRY.register("p1_tc_08", "Mesh Delaunay Triangulasi", PILLAR, CAT, "delaunay-triangulation-mesh")
def gen_delaunay_mesh(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_pts = rng.randint(28, 45)
    ctx.record_structure("p1_tc_08", {"pts": n_pts, "s": ctx.seed % 743})

    # Seed points + canvas boundary anchors
    pts: List[Point] = [(0, 0), (w * 0.5, 0), (w, 0), (w, h * 0.5), (w, h), (w * 0.5, h), (0, h), (0, h * 0.5)]
    for _ in range(n_pts):
        pts.append((rng.uniform(w * 0.04, w * 0.96), rng.uniform(h * 0.04, h * 0.96)))

    # Pure Python Bowyer-Watson Delaunay triangulation
    big = max(w, h) * 4.0
    st = [(-big, -big), (big * 3, -big), (0, big * 3)]
    all_pts = pts + st
    s0, s1, s2 = len(pts), len(pts) + 1, len(pts) + 2
    triangles: List[Tuple[int, int, int]] = [(s0, s1, s2)]

    def in_circumcircle(p: Point, a: Point, b: Point, c: Point) -> bool:
        ax, ay = a[0] - p[0], a[1] - p[1]
        bx, by = b[0] - p[0], b[1] - p[1]
        cx, cy = c[0] - p[0], c[1] - p[1]
        det = (ax * ax + ay * ay) * (bx * cy - cx * by) - (bx * bx + by * by) * (ax * cy - cx * ay) + (cx * cx + cy * cy) * (ax * by - bx * ay)
        orient = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return det > 0 if orient > 0 else det < 0

    for idx in range(len(pts)):
        p = all_pts[idx]
        bad = [tri for tri in triangles if in_circumcircle(p, all_pts[tri[0]], all_pts[tri[1]], all_pts[tri[2]])]
        edge_count: dict[Tuple[int, int], int] = {}
        for a, b, c in bad:
            for e in ((a, b), (b, c), (c, a)):
                key = (min(e), max(e))
                edge_count[key] = edge_count.get(key, 0) + 1
        triangles = [tri for tri in triangles if tri not in bad]
        for (ea, eb), cnt in edge_count.items():
            if cnt == 1:
                triangles.append((ea, eb, idx))

    final_tris = [t for t in triangles if t[0] < len(pts) and t[1] < len(pts) and t[2] < len(pts)]
    for i, (a, b, c) in enumerate(final_tris):
        pa, pb, pc = pts[a], pts[b], pts[c]
        u = (pa[0] + pb[0] + pc[0]) / (3.0 * w)
        v = (pa[1] + pb[1] + pc[1]) / (3.0 * h)
        fill_c = preblend_hex(pal.primary, pal.secondary, 0.5 * u + 0.5 * v)
        if i % 9 == 0:
            fill_c = preblend_hex(pal.accent, fill_c, 0.55)
        doc.add_polygon([pa, pb, pc], fill=fill_c, stroke=pal.bg, stroke_width=1.4, layer="02_Main_Artwork")
    for px, py in pts[8:]:
        doc.add_circle(px, py, 3.6, fill=pal.accent, layer="03_Accents")


# 9. Gelombang Sinyal Data (Multi-channel harmonic telemetry waves)
@REGISTRY.register("p1_tc_09", "Gelombang Sinyal Data", PILLAR, CAT, "data-signal-waves")
def gen_data_signal_waves(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    channels = rng.randint(5, 8)
    ctx.record_structure("p1_tc_09", {"ch": channels, "s": ctx.seed % 739})

    # Subtle vertical grid ticks
    for k in range(1, 12):
        gx = w * k / 12.0
        doc.add_polyline([(gx, h * 0.08), (gx, h * 0.92)], stroke=preblend_hex(pal.ink, pal.bg, 0.12), stroke_width=0.9, layer="01_Background")

    for ch in range(channels):
        t = (ch + 1) / (channels + 1)
        cy = h * (0.14 + 0.72 * t)
        f1 = rng.uniform(2.0, 5.0)
        f2 = rng.uniform(7.0, 14.0)
        amp = h * 0.048
        pts: List[Point] = []
        steps = 120
        for s in range(steps + 1):
            u = s / steps
            env = math.exp(-((u - rng.uniform(0.45, 0.55)) ** 2) * 0.8)
            y = cy + amp * (0.65 * math.sin(u * math.tau * f1 + ch) + 0.35 * math.sin(u * math.tau * f2)) * (0.5 + 0.5 * env)
            pts.append((u * w, y))
        col = [pal.primary, pal.secondary, pal.accent][ch % 3]
        doc.add_polyline(pts, stroke=col, stroke_width=2.6 if ch % 2 == 0 else 1.6, layer="02_Main_Artwork")
        # Highlight data markers along signal
        for m in range(10, steps, 22):
            doc.add_circle(pts[m][0], pts[m][1], 4.5, fill=pal.bg, stroke=col, stroke_width=2.0, layer="03_Accents")


# 10. Orbital Quantum Rings (3D tilted atomic/quantum ellipses & nodes)
@REGISTRY.register("p1_tc_10", "Orbital Quantum Rings", PILLAR, CAT, "orbital-quantum-rings")
def gen_orbital_quantum_rings(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    n_orbits = rng.randint(5, 9)
    ctx.record_structure("p1_tc_10", {"orbits": n_orbits, "s": ctx.seed % 733})

    rx_max = min(w, h) * 0.42
    ry_base = min(w, h) * 0.16

    for i in range(n_orbits):
        tilt = math.pi * i / n_orbits + rng.uniform(-0.08, 0.08)
        rx = rx_max * rng.uniform(0.72, 1.0)
        ry = ry_base * rng.uniform(0.65, 1.25)
        ca, sa = math.cos(tilt), math.sin(tilt)
        pts: List[Point] = []
        steps = 80
        for s in range(steps):
            a = math.tau * s / steps
            lx, ly = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
        col = [pal.primary, pal.secondary, pal.accent][i % 3]
        doc.add_polyline(pts, stroke=col, stroke_width=1.8 if i % 2 == 0 else 1.2, closed=True, layer="02_Main_Artwork")
        # Quantum particles on orbit
        for p_idx in (rng.randrange(steps), (rng.randrange(steps) + steps // 2) % steps):
            px, py = pts[p_idx]
            doc.add_circle(px, py, 6.5, fill=pal.accent if i % 2 == 0 else pal.primary, stroke=pal.bg, stroke_width=1.6, layer="03_Accents")

    # Central nucleus core
    doc.add_circle(cx, cy, min(w, h) * 0.055, fill=pal.accent, stroke=pal.ink, stroke_width=2.0, layer="03_Accents")
    doc.add_circle(cx, cy, min(w, h) * 0.025, fill=pal.bg, layer="03_Accents")
