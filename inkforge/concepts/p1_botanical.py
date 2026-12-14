"""Pillar 1, Category 2: Botani & Flora (10 Structurally Distinct Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List, Tuple

from ..core.art_director import select_focal_anchor, tapered_ribbon_polygon
from ..core.color import adjust_lightness, preblend_hex
from ..core.scene import Point
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 1: Visual & Presentasi"
CAT = "Botani & Flora"


def _leaf_polygon(cx: float, cy: float, length: float, width: float, angle: float, curve: float = 0.0) -> List[Point]:
    ca, sa = math.cos(angle), math.sin(angle)
    pts_top: List[Point] = []
    pts_bot: List[Point] = []
    steps = 12
    for i in range(steps + 1):
        t = i / steps
        lx = t * length
        w_t = math.sin(t * math.pi) ** 0.85 * width * 0.5
        bend = curve * length * (t * t)
        pts_top.append((cx + lx * ca - (bend + w_t) * sa, cy + lx * sa + (bend + w_t) * ca))
        pts_bot.append((cx + lx * ca - (bend - w_t) * sa, cy + lx * sa + (bend - w_t) * ca))
    return pts_top + list(reversed(pts_bot[1:-1]))


# 1. Pertumbuhan Organik L-System Bercabang
@REGISTRY.register("p1_bo_01", "Pertumbuhan Organik L-System Bercabang", PILLAR, CAT, "botanical-lsystem-branch")
def gen_lsystem_branch(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    depth = rng.randint(4, 5)
    angle_deg = rng.uniform(20.0, 32.0)
    decay = rng.uniform(0.66, 0.76)
    ctx.record_structure("p1_bo_01", {"depth": depth, "ang": angle_deg, "dec": decay, "s": ctx.seed % 953})

    # Recursive stochastic L-system turtle with tapered branches & terminal leaves
    def grow(x: float, y: float, length: float, ang: float, thickness: float, d: int) -> None:
        if d <= 0 or length < 8.0:
            leaf = _leaf_polygon(x, y, max(16.0, length * 1.4), max(8.0, length * 0.62), ang, rng.uniform(-0.1, 0.1))
            doc.add_polygon(leaf, fill=pal.accent if rng.random() < 0.35 else pal.primary, layer="02_Main_Artwork")
            return
        nx = x + math.cos(ang) * length
        ny = y + math.sin(ang) * length
        mid = ((x + nx) * 0.5 + rng.uniform(-5, 5), (y + ny) * 0.5 + rng.uniform(-5, 5))
        ribbon = tapered_ribbon_polygon([(x, y), mid, (nx, ny)], thickness, thickness * 0.8, thickness * 0.55)
        doc.add_polygon(ribbon, fill=pal.ink, layer="02_Main_Artwork")
        da = math.radians(angle_deg)
        grow(nx, ny, length * decay, ang - da * rng.uniform(0.8, 1.2), thickness * 0.68, d - 1)
        grow(nx, ny, length * decay, ang + da * rng.uniform(0.8, 1.2), thickness * 0.68, d - 1)
        if d >= 3 and rng.random() < 0.6:
            grow(nx, ny, length * decay * 0.85, ang + rng.uniform(-0.18, 0.18), thickness * 0.6, d - 1)

    base_x = w * rng.uniform(0.35, 0.65)
    grow(base_x, h * 0.94, min(w, h) * 0.24, -math.pi / 2 + rng.uniform(-0.12, 0.12), 14.0, depth)


# 2. Daun Tropis Monstera / Palem
@REGISTRY.register("p1_bo_02", "Daun Tropis Monstera & Palem", PILLAR, CAT, "tropical-monstera-palm")
def gen_tropical_monstera(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_fronds = rng.randint(4, 7)
    n_leaflets = rng.randint(9, 14)
    ctx.record_structure("p1_bo_02", {"fronds": n_fronds, "leaflets": n_leaflets, "s": ctx.seed % 947})

    for f_i in range(n_fronds):
        edge = f_i % 2
        sx = w * (0.05 if edge == 0 else 0.95)
        sy = h * rng.uniform(0.18, 0.88)
        base_ang = rng.uniform(-0.65, 0.35) if edge == 0 else (math.pi + rng.uniform(-0.35, 0.65))
        frond_len = min(w, h) * rng.uniform(0.45, 0.72)
        spine: List[Point] = []
        for s in range(18):
            t = s / 17.0
            a = base_ang + (0.35 if edge == 0 else -0.35) * t
            px = sx + math.cos(a) * frond_len * t
            py = sy + math.sin(a) * frond_len * t
            spine.append((px, py))
        col = [pal.primary, pal.secondary, adjust_lightness(pal.primary, -0.10)][f_i % 3]
        doc.add_polygon(tapered_ribbon_polygon(spine, 8.0, 5.0, 1.5), fill=pal.ink, layer="02_Main_Artwork")
        for k in range(2, len(spine) - 1):
            t = k / len(spine)
            px, py = spine[k]
            dx = spine[k][0] - spine[k - 1][0]
            dy = spine[k][1] - spine[k - 1][1]
            tang = math.atan2(dy, dx)
            llen = frond_len * 0.24 * math.sin(t * math.pi) + 24.0
            lw = llen * 0.26
            for side in (-1.0, 1.0):
                la = tang + side * (1.05 - 0.35 * t)
                leaf = _leaf_polygon(px, py, llen, lw, la, side * 0.14)
                doc.add_polygon(leaf, fill=col, stroke=pal.bg, stroke_width=1.4, layer="02_Main_Artwork")


# 3. Ranting Pakis Simetris
@REGISTRY.register("p1_bo_03", "Ranting Pakis Simetris", PILLAR, CAT, "symmetric-fern-frond")
def gen_fern_frond(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_stems = rng.randint(3, 5)
    pairs = rng.randint(14, 22)
    ctx.record_structure("p1_bo_03", {"stems": n_stems, "pairs": pairs, "s": ctx.seed % 941})

    for s_i in range(n_stems):
        ox = w * (0.22 + 0.56 * (s_i / max(1, n_stems - 1)))
        oy = h * 0.94
        length = h * rng.uniform(0.65, 0.84)
        bend = rng.uniform(-0.28, 0.28)
        spine: List[Point] = []
        for i in range(pairs + 1):
            t = i / pairs
            x = ox + math.sin(t * math.pi * 0.85) * w * 0.08 * bend
            y = oy - length * t
            spine.append((x, y))
        doc.add_polygon(tapered_ribbon_polygon(spine, 6.0, 3.2, 0.8), fill=pal.ink, layer="02_Main_Artwork")
        col = pal.primary if s_i % 2 == 0 else pal.secondary
        for i in range(2, pairs):
            t = i / pairs
            px, py = spine[i]
            env = math.sin(t * math.pi) ** 0.7 * (1.0 - 0.35 * t)
            plen = min(w, h) * 0.13 * env + 10.0
            for side in (-1.0, 1.0):
                ang = -math.pi / 2 + side * (1.12 - 0.32 * t)
                leaf = _leaf_polygon(px, py, plen, plen * 0.32, ang, side * 0.06)
                doc.add_polygon(leaf, fill=col, layer="02_Main_Artwork")


# 4. Kipas Daun Ginkgo
@REGISTRY.register("p1_bo_04", "Kipas Daun Ginkgo", PILLAR, CAT, "ginkgo-fan-leaves")
def gen_ginkgo_fans(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_leaves = rng.randint(9, 16)
    ctx.record_structure("p1_bo_04", {"n": n_leaves, "s": ctx.seed % 937})

    for i in range(n_leaves):
        cx = w * rng.uniform(0.14, 0.86)
        cy = h * rng.uniform(0.18, 0.84)
        r = min(w, h) * rng.uniform(0.08, 0.17)
        rot = rng.uniform(-math.pi, math.pi)
        fan_span = math.radians(rng.uniform(95.0, 130.0))
        # Stem
        stem_end = (cx - math.cos(rot) * r * 0.85, cy - math.sin(rot) * r * 0.85)
        doc.add_polyline([stem_end, (cx, cy)], stroke=pal.ink, stroke_width=2.2, layer="02_Main_Artwork")
        # Bilobed ginkgo fan polygon with center cleft
        pts: List[Point] = [(cx, cy)]
        steps = 28
        for s in range(steps + 1):
            u = s / steps
            a = rot - fan_span * 0.5 + u * fan_span
            cleft = 1.0 - 0.24 * math.exp(-((u - 0.5) / 0.08) ** 2)
            ripple = 1.0 + 0.03 * math.sin(u * math.tau * 5)
            rad = r * cleft * ripple
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        col = [pal.accent, pal.primary, pal.secondary][i % 3]
        doc.add_polygon(pts, fill=col, stroke=pal.ink, stroke_width=1.4, layer="02_Main_Artwork")
        # Radiating veins
        for v in range(5):
            va = rot - fan_span * 0.35 + fan_span * 0.7 * (v / 4.0)
            doc.add_polyline([(cx, cy), (cx + r * 0.72 * math.cos(va), cy + r * 0.72 * math.sin(va))], stroke=adjust_lightness(col, -0.22), stroke_width=0.9, layer="03_Accents")


# 5. Ranting Zaitun Minimalis
@REGISTRY.register("p1_bo_05", "Ranting Zaitun Minimalis", PILLAR, CAT, "minimalist-olive-branch")
def gen_olive_branch(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_branches = rng.randint(2, 4)
    ctx.record_structure("p1_bo_05", {"branches": n_branches, "s": ctx.seed % 929})

    for b_i in range(n_branches):
        x0 = w * rng.uniform(0.18, 0.38) if b_i % 2 == 0 else w * rng.uniform(0.62, 0.82)
        y0 = h * 0.88
        dir_x = 1.0 if x0 < w * 0.5 else -1.0
        spine: List[Point] = []
        steps = 20
        for s in range(steps + 1):
            t = s / steps
            px = x0 + dir_x * w * 0.26 * t + math.sin(t * math.pi) * w * 0.06 * dir_x
            py = y0 - h * 0.68 * t
            spine.append((px, py))
        doc.add_polygon(tapered_ribbon_polygon(spine, 5.5, 3.2, 1.2), fill=pal.ink, layer="02_Main_Artwork")
        for i in range(3, steps, 2):
            px, py = spine[i]
            tang = math.atan2(spine[i][1] - spine[i - 1][1], spine[i][0] - spine[i - 1][0])
            for side in (-1.0, 1.0):
                leaf = _leaf_polygon(px, py, min(w, h) * 0.085, min(w, h) * 0.024, tang + side * 0.65, side * 0.05)
                doc.add_polygon(leaf, fill=pal.primary if i % 4 == 1 else pal.secondary, layer="02_Main_Artwork")
            if i % 4 == 3:
                # Olive berry
                ox = px + math.cos(tang + 1.2) * 18.0
                oy = py + math.sin(tang + 1.2) * 18.0
                doc.add_ellipse(ox, oy, 9.0, 12.0, fill=pal.accent, stroke=pal.ink, stroke_width=1.2, layer="03_Accents")


# 6. Karangan Bunga (Wreath) Melingkar
@REGISTRY.register("p1_bo_06", "Karangan Bunga (Wreath) Melingkar", PILLAR, CAT, "circular-botanical-wreath")
def gen_botanical_wreath(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * rng.uniform(0.28, 0.36)
    n_pairs = rng.randint(18, 28)
    ctx.record_structure("p1_bo_06", {"r": rad / min(w, h), "pairs": n_pairs, "s": ctx.seed % 919})

    # Delicate double stem ring
    doc.add_circle(cx, cy, rad, fill=None, stroke=pal.ink, stroke_width=2.4, layer="02_Main_Artwork")
    doc.add_circle(cx, cy, rad * 0.94, fill=None, stroke=preblend_hex(pal.accent, pal.bg, 0.65), stroke_width=1.2, layer="02_Main_Artwork")

    for i in range(n_pairs):
        a = math.tau * i / n_pairs
        px = cx + rad * math.cos(a)
        py = cy + rad * math.sin(a)
        tang = a + math.pi * 0.5
        llen = rad * rng.uniform(0.18, 0.25)
        lw = llen * 0.36
        outer_leaf = _leaf_polygon(px, py, llen, lw, tang - 0.45, 0.08)
        inner_leaf = _leaf_polygon(px, py, llen * 0.85, lw * 0.9, tang + 0.50, -0.08)
        doc.add_polygon(outer_leaf, fill=pal.primary if i % 2 == 0 else pal.secondary, layer="02_Main_Artwork")
        doc.add_polygon(inner_leaf, fill=pal.secondary if i % 2 == 0 else pal.primary, layer="02_Main_Artwork")
        if i % 3 == 0:
            bx = cx + (rad + llen * 0.38) * math.cos(a + 0.08)
            by = cy + (rad + llen * 0.38) * math.sin(a + 0.08)
            doc.add_circle(bx, by, rad * 0.025, fill=pal.accent, layer="03_Accents")


# 7. Bingkai Sudut Botani
@REGISTRY.register("p1_bo_07", "Bingkai Sudut Botani", PILLAR, CAT, "botanical-corner-frame")
def gen_botanical_corner_frame(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    pad = min(w, h) * 0.09
    corners = rng.choice(["all4", "diagonal2"])
    ctx.record_structure("p1_bo_07", {"corners": corners, "s": ctx.seed % 911})

    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork")
    doc.add_rect(pad + 12, pad + 12, w - 2 * (pad + 12), h - 2 * (pad + 12), fill=None, stroke=pal.accent, stroke_width=1.0, layer="02_Main_Artwork")

    corner_specs = [(pad, pad, 0.0, math.pi / 2), (w - pad, h - pad, math.pi, -math.pi / 2)]
    if corners == "all4":
        corner_specs.extend([(w - pad, pad, math.pi, math.pi / 2), (pad, h - pad, 0.0, -math.pi / 2)])

    span = min(w, h) * 0.24
    for cx, cy, ax, ay in corner_specs:
        for branch_ang in (ax, ay):
            for k in range(1, 6):
                t = k / 5.0
                px = cx + math.cos(branch_ang) * span * t
                py = cy + math.sin(branch_ang) * span * t
                llen = span * (0.28 - 0.10 * t)
                for side in (-1.0, 1.0):
                    leaf = _leaf_polygon(px, py, llen, llen * 0.38, branch_ang + side * 0.62)
                    doc.add_polygon(leaf, fill=pal.primary if k % 2 == 0 else pal.secondary, layer="02_Main_Artwork")
        doc.add_circle(cx, cy, 10.0, fill=pal.accent, stroke=pal.ink, stroke_width=1.5, layer="03_Accents")


# 8. Spesimen Herbarium Editorial
@REGISTRY.register("p1_bo_08", "Spesimen Herbarium Editorial", PILLAR, CAT, "editorial-herbarium-specimen")
def gen_herbarium_specimen(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    cols = rng.choice([2, 3])
    ctx.record_structure("p1_bo_08", {"cols": cols, "s": ctx.seed % 907})

    pad_x, pad_y = w * 0.08, h * 0.10
    gap = w * 0.04
    card_w = (w - 2 * pad_x - (cols - 1) * gap) / cols
    card_h = h - 2 * pad_y

    for i in range(cols):
        cx0 = pad_x + i * (card_w + gap)
        doc.add_rect(cx0, pad_y, card_w, card_h, fill=pal.surface, stroke=pal.ink, stroke_width=1.4, layer="01_Background")
        # Mounting tape strips
        mx = cx0 + card_w * 0.5
        doc.add_rect(mx - 22, pad_y + card_h * 0.72, 44, 12, fill=preblend_hex(pal.accent, pal.surface, 0.5), layer="03_Accents")
        # Distinct botanical stem per specimen card
        stem_top = pad_y + card_h * 0.14
        stem_bot = pad_y + card_h * 0.84
        spine = [(mx + math.sin(s * 0.6 + i) * 14.0, stem_bot - (stem_bot - stem_top) * (s / 12.0)) for s in range(13)]
        doc.add_polygon(tapered_ribbon_polygon(spine, 4.5, 2.8, 1.0), fill=pal.ink, layer="02_Main_Artwork")
        for k in range(2, 12, 2):
            px, py = spine[k]
            for side in (-1.0, 1.0):
                llen = card_w * (0.26 - 0.08 * (k / 12.0))
                leaf = _leaf_polygon(px, py, llen, llen * (0.45 if i % 2 == 0 else 0.25), -math.pi / 2 + side * 0.85)
                doc.add_polygon(leaf, fill=pal.primary if (k + i) % 2 == 0 else pal.secondary, stroke=pal.ink, stroke_width=0.9, layer="02_Main_Artwork")
        # Archival specimen label bar
        doc.add_rect(cx0 + card_w * 0.18, pad_y + card_h * 0.89, card_w * 0.64, 5.0, fill=pal.ink, layer="04_Placeholder")


# 9. Bunga Liar Line-Art Meruncing (Tapered Wildflower Line-Art)
@REGISTRY.register("p1_bo_09", "Bunga Liar Line-Art Meruncing", PILLAR, CAT, "wildflower-tapered-lineart")
def gen_wildflower_lineart(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    n_stems = rng.randint(5, 8)
    ctx.record_structure("p1_bo_09", {"stems": n_stems, "s": ctx.seed % 887})

    for i in range(n_stems):
        bx = w * (0.16 + 0.68 * (i / max(1, n_stems - 1))) + rng.uniform(-25, 25)
        by = h * 0.94
        top_y = h * rng.uniform(0.16, 0.44)
        sway = rng.uniform(-w * 0.08, w * 0.08)
        spine: List[Point] = []
        for s in range(16):
            t = s / 15.0
            spine.append((bx + sway * math.sin(t * math.pi * 0.8), by - (by - top_y) * t))
        doc.add_polygon(tapered_ribbon_polygon(spine, 4.2, 2.4, 1.0), fill=pal.ink, layer="02_Main_Artwork")
        # Fine tapered blossom petals at tip
        tx, ty = spine[-1]
        petals = rng.randint(5, 8)
        pr = min(w, h) * rng.uniform(0.045, 0.075)
        for p in range(petals):
            pa = math.tau * p / petals + i * 0.3
            petal_poly = _leaf_polygon(tx, ty, pr, pr * 0.42, pa)
            doc.add_polygon(petal_poly, fill=None, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
        doc.add_circle(tx, ty, pr * 0.22, fill=pal.accent, stroke=pal.ink, stroke_width=1.5, layer="03_Accents")
        # Side buds
        for k in (5, 9):
            px, py = spine[k]
            leaf = _leaf_polygon(px, py, pr * 1.1, pr * 0.34, -math.pi / 2 + (0.75 if k == 5 else -0.75))
            doc.add_polygon(leaf, fill=None, stroke=pal.primary, stroke_width=1.6, layer="02_Main_Artwork")


# 10. Kaktus & Sukulen Geometris
@REGISTRY.register("p1_bo_10", "Kaktus & Sukulen Geometris", PILLAR, CAT, "geometric-cactus-succulent")
def gen_geometric_cactus(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    style = rng.choice(["rosette_succulent", "saguaro_trio"])
    ctx.record_structure("p1_bo_10", {"style": style, "s": ctx.seed % 883})

    if style == "rosette_succulent":
        cx, cy = w * 0.5, h * 0.5
        rings = 5
        for r_i in range(rings, 0, -1):
            n_pet = 6 + r_i * 2
            rad = min(w, h) * 0.075 * r_i
            col = preblend_hex(pal.primary, pal.secondary, r_i / rings)
            for k in range(n_pet):
                a = math.tau * k / n_pet + r_i * 0.28
                tip = (cx + rad * 1.38 * math.cos(a), cy + rad * 1.38 * math.sin(a))
                l_pt = (cx + rad * 0.78 * math.cos(a - 0.28), cy + rad * 0.78 * math.sin(a - 0.28))
                r_pt = (cx + rad * 0.78 * math.cos(a + 0.28), cy + rad * 0.78 * math.sin(a + 0.28))
                doc.add_polygon([(cx, cy), l_pt, tip, r_pt], fill=col, stroke=pal.ink, stroke_width=1.6, layer="02_Main_Artwork")
        doc.add_circle(cx, cy, min(w, h) * 0.032, fill=pal.accent, stroke=pal.ink, stroke_width=1.5, layer="03_Accents")
    else:
        # Three geometric potted cacti with ribbed lines and terracotta pots
        for idx, frac_x in enumerate((0.26, 0.50, 0.74)):
            cx = w * frac_x
            pot_w = min(w, h) * 0.16
            pot_h = min(w, h) * 0.15
            pot_y = h * 0.72
            # Pot trapezoid
            pot = [(cx - pot_w * 0.5, pot_y), (cx + pot_w * 0.5, pot_y), (cx + pot_w * 0.36, pot_y + pot_h), (cx - pot_w * 0.36, pot_y + pot_h)]
            doc.add_polygon(pot, fill=pal.accent, stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork")
            doc.add_rect(cx - pot_w * 0.55, pot_y - 14, pot_w * 1.1, 16, fill=adjust_lightness(pal.accent, -0.08), stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork", rx=4.0)
            # Cactus body
            cw = pot_w * (0.55 if idx == 1 else 0.48)
            ch = min(w, h) * (0.44 if idx == 1 else 0.32)
            doc.add_rect(cx - cw * 0.5, pot_y - ch, cw, ch, fill=pal.primary if idx % 2 == 0 else pal.secondary, stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork", rx=cw * 0.48)
            # Vertical ribs
            for rx_off in (-cw * 0.2, 0.0, cw * 0.2):
                doc.add_polyline([(cx + rx_off, pot_y - ch + cw * 0.4), (cx + rx_off, pot_y - 16)], stroke=pal.ink, stroke_width=1.3, layer="03_Accents")
            # Geometric bloom on top
            doc.add_circle(cx, pot_y - ch - 6, 10.0, fill=pal.accent, stroke=pal.ink, stroke_width=1.5, layer="03_Accents")
