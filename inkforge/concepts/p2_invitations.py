"""Pillar 2, Category 5: Kartu Undangan & Ucapan (6 Sub-Concepts on 12-Col Grid)."""

from __future__ import annotations

import math
from typing import List

from ..core.art_director import Grid12
from ..core.color import preblend_hex
from ..core.geometry import star_polygon_points
from ..core.scene import Point
from ..core.text_outline import render_paragraph_bars, render_text_or_bars
from .base import GenerationContext, REGISTRY
from .p1_botanical import _leaf_polygon

PILLAR = "Pilar 2: Template"
CAT = "Kartu Undangan & Ucapan"


def _invite_center_text(
    ctx: GenerationContext,
    heading: str,
    sub: str,
    cx_ratio: float = 0.5,
    y_offset: float = 0.0,
) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    cx = w * cx_ratio
    div_type = rng.choice(["bar", "diamond", "stars"])
    render_text_or_bars(doc, "YOU ARE INVITED", cx, h * (0.29 + y_offset), 15, pal.accent, ctx.text_mode, align="center")
    render_text_or_bars(doc, heading, cx, h * (0.43 + y_offset), 42, pal.ink, ctx.text_mode, align="center")
    dy = h * (0.505 + y_offset)
    if div_type == "bar":
        doc.add_rect(cx - 56, dy, 112, 3, fill=pal.accent, layer="03_Accents")
    elif div_type == "diamond":
        doc.add_polyline([(cx - 80, dy), (cx + 80, dy)], stroke=pal.accent, stroke_width=1.4, layer="03_Accents")
        doc.add_polygon([(cx - 8, dy), (cx, dy - 7), (cx + 8, dy), (cx, dy + 7)], fill=pal.primary, layer="03_Accents")
    else:
        for k in (-1, 0, 1):
            doc.add_polygon(star_polygon_points(cx + k * 28, dy, 8 if k == 0 else 5, 3, 6), fill=pal.accent, layer="03_Accents")
    render_text_or_bars(doc, sub, cx, h * (0.58 + y_offset), 20, pal.primary, ctx.text_mode, align="center")
    render_paragraph_bars(doc, cx - min(w * 0.21, 230), h * (0.66 + y_offset), min(w * 0.42, 460), 3, 20, 6, preblend_hex(pal.ink, pal.bg, 0.38), align="center")


# 1. Undangan Bingkai Botani Line-Art
@REGISTRY.register("p2_iv_01", "Undangan Bingkai Botani Line-Art", PILLAR, CAT, "invitation-botanical-lineart", supports_text_mode=True)
def gen_inv_botanical(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    pad = min(w, h) * rng.uniform(0.07, 0.12)
    layout = rng.choice(["diag_tl_br", "diag_tr_bl", "all_corners", "left_branch", "right_branch", "top_garland"])
    leaf_n = rng.randint(6, 10)
    ctx.record_structure("p2_iv_01", {"tm": ctx.text_mode, "lay": layout, "n": leaf_n, "s": ctx.seed % 431})

    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
    doc.add_rect(pad + 12, pad + 12, w - 2 * (pad + 12), h - 2 * (pad + 12), fill=None, stroke=pal.accent, stroke_width=1.1, layer="02_Main_Artwork")

    cx_r = 0.5
    if layout == "diag_tl_br":
        anchors = ((pad + 14, pad + 14, math.pi * 0.25), (w - pad - 14, h - pad - 14, -math.pi * 0.75))
    elif layout == "diag_tr_bl":
        anchors = ((w - pad - 14, pad + 14, math.pi * 0.75), (pad + 14, h - pad - 14, -math.pi * 0.25))
    elif layout == "all_corners":
        anchors = (
            (pad + 14, pad + 14, math.pi * 0.25), (w - pad - 14, pad + 14, math.pi * 0.75),
            (w - pad - 14, h - pad - 14, -math.pi * 0.75), (pad + 14, h - pad - 14, -math.pi * 0.25),
        )
    elif layout == "left_branch":
        doc.add_rect(0, 0, w * 0.26, h, fill=pal.primary, layer="02_Main_Artwork")
        anchors = ((w * 0.26, h * 0.25, 0.2), (w * 0.26, h * 0.75, -0.2))
        cx_r = 0.61
    elif layout == "right_branch":
        doc.add_rect(w * 0.74, 0, w * 0.26, h, fill=pal.primary, layer="02_Main_Artwork")
        anchors = ((w * 0.74, h * 0.25, math.pi - 0.2), (w * 0.74, h * 0.75, math.pi + 0.2))
        cx_r = 0.39
    else:
        doc.add_rect(0, 0, w, h * 0.22, fill=pal.primary, layer="02_Main_Artwork")
        anchors = ((w * 0.30, h * 0.22, math.pi * 0.5), (w * 0.70, h * 0.22, math.pi * 0.5))

    for cx, cy, base_a in anchors:
        for k in range(leaf_n):
            a = base_a + (k - leaf_n * 0.5) * 0.20
            l_len = min(w, h) * rng.uniform(0.11, 0.19)
            leaf = _leaf_polygon(cx, cy, l_len, l_len * 0.34, a)
            doc.add_polygon(leaf, fill=pal.primary if k % 2 == 0 else pal.accent, stroke=pal.ink, stroke_width=1.3, layer="03_Accents")
    _invite_center_text(ctx, "CELEBRATION", "SAVE THE DATE", cx_ratio=cx_r)


# 2. Undangan Archway Emas
@REGISTRY.register("p2_iv_02", "Undangan Archway Emas", PILLAR, CAT, "invitation-gold-archway", supports_text_mode=True)
def gen_inv_gold_arch(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    arch_pos = rng.choice(["center", "left_split", "right_split", "double_nested", "backdrop_block"])
    aw_frac = rng.uniform(0.46, 0.68)
    ctx.record_structure("p2_iv_02", {"tm": ctx.text_mode, "pos": arch_pos, "aw": round(aw_frac, 2), "s": ctx.seed % 421})

    if arch_pos == "left_split":
        doc.add_rect(w * 0.58, 0, w * 0.42, h, fill=pal.primary, layer="02_Main_Artwork")
        cx = w * 0.34
    elif arch_pos == "right_split":
        doc.add_rect(0, 0, w * 0.42, h, fill=pal.primary, layer="02_Main_Artwork")
        cx = w * 0.66
    elif arch_pos == "backdrop_block":
        doc.add_rect(0, h * 0.52, w, h * 0.48, fill=pal.primary, layer="02_Main_Artwork")
        cx = w * 0.5
    else:
        cx = w * 0.5

    aw = min(w * aw_frac, h * 0.72)
    ah = h * rng.uniform(0.74, 0.86)
    top_y = (h - ah) * 0.5
    bot_y = top_y + ah
    r = aw * 0.5
    rings = ((0.0, 3.0, pal.surface, pal.accent), (-14.0, 1.4, None, pal.primary))
    if arch_pos == "double_nested":
        rings = ((18.0, 2.0, pal.primary, pal.accent), (0.0, 3.0, pal.surface, pal.accent), (-14.0, 1.4, None, pal.primary))

    for dr, sw, fill_c, stroke_c in rings:
        rr = max(20.0, r + dr)
        pts: List[Point] = [(cx - rr, bot_y + dr), (cx - rr, top_y + r)]
        for k in range(33):
            a = math.pi + math.pi * k / 32.0
            pts.append((cx + rr * math.cos(a), top_y + r + rr * math.sin(a)))
        pts.append((cx + rr, bot_y + dr))
        doc.add_polygon(pts, fill=fill_c, stroke=stroke_c, stroke_width=sw, layer="02_Main_Artwork")
    doc.add_polygon(star_polygon_points(cx, top_y + 24, 18, 7, 8), fill=pal.accent, layer="03_Accents")
    _invite_center_text(ctx, "GALA DINNER", "EVENING RECEPTION", cx_ratio=cx / w)


# 3. Undangan Art Deco Formal
@REGISTRY.register("p2_iv_03", "Undangan Art Deco Formal", PILLAR, CAT, "invitation-art-deco-formal", supports_text_mode=True)
def gen_inv_art_deco(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    pad = min(w, h) * rng.uniform(0.06, 0.11)
    motif = rng.choice(["top_bottom_sun", "left_right_sun", "corner_fans", "top_crown_panel", "side_columns"])
    rays = rng.randint(5, 11)
    ctx.record_structure("p2_iv_03", {"tm": ctx.text_mode, "m": motif, "r": rays, "s": ctx.seed % 419})

    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=pal.accent, stroke_width=3.0, layer="02_Main_Artwork")
    doc.add_rect(pad + 16, pad + 16, w - 2 * (pad + 16), h - 2 * (pad + 16), fill=None, stroke=pal.primary, stroke_width=1.4, layer="02_Main_Artwork")

    cx = w * 0.5
    if motif == "top_bottom_sun":
        for cy, sign in ((pad + 16, 1.0), (h - pad - 16, -1.0)):
            for k in range(-rays // 2, rays // 2 + 1):
                ang = sign * (math.pi * 0.5) + k * 0.20
                doc.add_polyline([(cx, cy), (cx + 68 * math.cos(ang), cy + 68 * math.sin(ang))], stroke=pal.accent, stroke_width=2.0, layer="03_Accents")
            doc.add_polygon([(cx - 38, cy), (cx, cy + sign * 28), (cx + 38, cy)], fill=pal.primary, stroke=pal.accent, stroke_width=1.5, layer="03_Accents")
    elif motif == "left_right_sun":
        cy = h * 0.5
        for fx, sign in ((pad + 16, 1.0), (w - pad - 16, -1.0)):
            for k in range(-rays // 2, rays // 2 + 1):
                ang = (0.0 if sign > 0 else math.pi) + k * 0.20
                doc.add_polyline([(fx, cy), (fx + 74 * math.cos(ang), cy + 74 * math.sin(ang))], stroke=pal.accent, stroke_width=2.0, layer="03_Accents")
            doc.add_polygon([(fx, cy - 42), (fx + sign * 34, cy), (fx, cy + 42)], fill=pal.primary, stroke=pal.accent, stroke_width=1.5, layer="03_Accents")
    elif motif == "corner_fans":
        for fx, fy, sx, sy in ((pad, pad, 1, 1), (w - pad, pad, -1, 1), (w - pad, h - pad, -1, -1), (pad, h - pad, 1, -1)):
            for r in (92.0, 62.0):
                doc.add_polygon([(fx, fy), (fx + sx * r, fy), (fx + sx * r * 0.7, fy + sy * r * 0.7), (fx, fy + sy * r)], fill=pal.primary if r > 70 else pal.accent, stroke=pal.bg, stroke_width=1.5, layer="02_Main_Artwork")
    elif motif == "top_crown_panel":
        doc.add_polygon([(0, 0), (w, 0), (w, h * 0.20), (w * 0.5, h * 0.28), (0, h * 0.20)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * 0.28, h * 0.20), (w * 0.5, h * 0.28), (w * 0.72, h * 0.20)], fill=pal.accent, layer="03_Accents")
    else:
        col_w = w * rng.uniform(0.11, 0.17)
        doc.add_rect(0, 0, col_w, h, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(w - col_w, 0, col_w, h, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(col_w, 0, 8, h, fill=pal.accent, layer="03_Accents")
        doc.add_rect(w - col_w - 8, 0, 8, h, fill=pal.accent, layer="03_Accents")
    _invite_center_text(ctx, "FORMAL INVITE", "BLACK TIE EVENT")


# 4. Kartu Ucapan Geometris Modern
@REGISTRY.register("p2_iv_04", "Kartu Ucapan Geometris Modern", PILLAR, CAT, "greeting-card-modern-geo", supports_text_mode=True)
def gen_inv_modern_geo(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    variant = rng.choice(["quad_bauhaus", "split_left", "split_right", "diagonal_blocks", "nested_arch_card"])
    ctx.record_structure("p2_iv_04", {"tm": ctx.text_mode, "v": variant, "s": ctx.seed % 409})

    cx_r = 0.5
    if variant == "quad_bauhaus":
        flip = rng.choice([1, -1])
        x_a = w * (0.14 if flip > 0 else 0.86)
        x_b = w * (0.86 if flip > 0 else 0.14)
        doc.add_circle(x_a, h * 0.18, min(w, h) * rng.uniform(0.14, 0.22), fill=pal.accent, layer="02_Main_Artwork")
        doc.add_polygon([(w * 0.76, 0), (w, 0), (w, h * 0.40)] if flip > 0 else [(0, 0), (w * 0.24, 0), (0, h * 0.40)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(0, h * 0.68), (w * 0.28, h), (0, h)] if flip > 0 else [(w, h * 0.68), (w * 0.72, h), (w, h)], fill=pal.secondary, layer="02_Main_Artwork")
        doc.add_circle(x_b, h * 0.82, min(w, h) * rng.uniform(0.10, 0.17), fill=pal.accent, layer="02_Main_Artwork")
        cw, ch = w * 0.66, h * 0.66
        doc.add_rect((w - cw) * 0.5, (h - ch) * 0.5, cw, ch, fill=pal.surface, stroke=pal.ink, stroke_width=2.0, rx=14.0, layer="02_Main_Artwork")
    elif variant == "split_left":
        doc.add_rect(0, 0, w * 0.36, h, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_circle(w * 0.18, h * 0.30, min(w, h) * 0.16, fill=pal.accent, layer="03_Accents")
        doc.add_polygon([(0, h * 0.58), (w * 0.36, h * 0.78), (0, h)], fill=pal.secondary, layer="03_Accents")
        cx_r = 0.67
    elif variant == "split_right":
        doc.add_rect(w * 0.64, 0, w * 0.36, h, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_circle(w * 0.82, h * 0.68, min(w, h) * 0.16, fill=pal.accent, layer="03_Accents")
        doc.add_polygon([(w, 0), (w * 0.64, h * 0.26), (w, h * 0.44)], fill=pal.secondary, layer="03_Accents")
        cx_r = 0.33
    elif variant == "diagonal_blocks":
        doc.add_polygon([(0, 0), (w * 0.45, 0), (0, h * 0.58)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w, h), (w * 0.55, h), (w, h * 0.42)], fill=pal.secondary, layer="02_Main_Artwork")
        doc.add_rect(w * 0.18, h * 0.18, w * 0.64, h * 0.64, fill=pal.surface, stroke=pal.accent, stroke_width=3.0, layer="02_Main_Artwork")
    else:
        doc.add_rect(0, 0, w, h * 0.38, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_circle(w * 0.5, h * 0.5, min(w, h) * 0.36, fill=pal.surface, stroke=pal.accent, stroke_width=4.0, layer="02_Main_Artwork")
    _invite_center_text(ctx, "WARM WISHES", "SPECIAL OCCASION", cx_ratio=cx_r)


# 5. Undangan Karangan Bunga (Wreath)
@REGISTRY.register("p2_iv_05", "Undangan Karangan Bunga (Wreath)", PILLAR, CAT, "invitation-botanical-wreath", supports_text_mode=True)
def gen_inv_wreath(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)

    style = rng.choice(["full_ring", "crescent_left", "crescent_right", "oval_wreath", "band_wreath"])
    n_leaves = rng.randint(18, 30)
    ctx.record_structure("p2_iv_05", {"tm": ctx.text_mode, "st": style, "n": n_leaves, "s": ctx.seed % 401})

    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * rng.uniform(0.35, 0.42)
    if style == "band_wreath":
        doc.add_rect(0, h * 0.36, w, h * 0.28, fill=pal.primary, layer="02_Main_Artwork")
    elif style == "crescent_left":
        cx = w * 0.56
        doc.add_rect(0, 0, w * 0.22, h, fill=pal.primary, layer="02_Main_Artwork")
    elif style == "crescent_right":
        cx = w * 0.44
        doc.add_rect(w * 0.78, 0, w * 0.22, h, fill=pal.primary, layer="02_Main_Artwork")

    rx = rad * (1.25 if style == "oval_wreath" else 1.0)
    ry = rad * (0.86 if style == "oval_wreath" else 1.0)
    ring_pts = [(cx + rx * math.cos(math.tau * k / 48), cy + ry * math.sin(math.tau * k / 48)) for k in range(48)]
    doc.add_polygon(ring_pts, fill=pal.surface, stroke=pal.accent, stroke_width=2.2, layer="02_Main_Artwork")

    for i in range(n_leaves):
        a = math.tau * i / n_leaves
        if style == "crescent_left" and math.cos(a) > 0.35:
            continue
        if style == "crescent_right" and math.cos(a) < -0.35:
            continue
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        leaf = _leaf_polygon(px, py, rad * 0.17, rad * 0.065, a + math.pi * 0.5 - 0.35)
        doc.add_polygon(leaf, fill=pal.primary if i % 2 == 0 else pal.secondary, layer="03_Accents")
    _invite_center_text(ctx, "JOIN US", "GARDEN CEREMONY", cx_ratio=cx / w)


# 6. Kartu Menu / Acara Minimalis
@REGISTRY.register("p2_iv_06", "Kartu Menu & Acara Minimalis", PILLAR, CAT, "minimalist-menu-event-card", supports_text_mode=True)
def gen_inv_menu_card(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    layout = rng.choice(["classic_center", "two_col_menu", "top_banner_menu", "left_sidebar_menu", "right_sidebar_menu"])
    ctx.record_structure("p2_iv_06", {"tm": ctx.text_mode, "lay": layout, "s": ctx.seed % 397})

    pad = min(w, h) * rng.uniform(0.06, 0.09)
    if layout == "top_banner_menu":
        doc.add_rect(0, 0, w, h * 0.24, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(pad, h * 0.28, w - 2 * pad, h * 0.66, fill=pal.surface, stroke=pal.accent, stroke_width=1.8, layer="02_Main_Artwork")
        render_text_or_bars(doc, "EVENT MENU", w * 0.5, h * 0.13, 38, pal.bg, ctx.text_mode, align="center")
        sections = ["STARTERS", "MAIN COURSE", "DESSERT"]
        for idx, label in enumerate(sections):
            sy = h * 0.36 + idx * (h * 0.19)
            render_text_or_bars(doc, label, w * 0.5, sy, 18, pal.primary, ctx.text_mode, align="center")
            render_paragraph_bars(doc, w * 0.25, sy + 24, w * 0.50, 2, 18, 6, preblend_hex(pal.ink, pal.bg, 0.36), align="center")
    elif layout == "two_col_menu":
        doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
        doc.add_rect(w * 0.5 - 1.2, pad + 110, 2.4, h - 2 * pad - 140, fill=pal.accent, layer="03_Accents")
        render_text_or_bars(doc, "TASTING MENU", w * 0.5, pad + 56, 34, pal.ink, ctx.text_mode, align="center")
        for c_idx, col_x in enumerate((w * 0.28, w * 0.72)):
            for r_idx, label in enumerate(("APPETIZER", "ENTREE", "DRINKS") if c_idx == 0 else ("SALADS", "SPECIALS", "DESSERT")):
                sy = pad + 135 + r_idx * ((h - 2 * pad - 170) / 3.0)
                render_text_or_bars(doc, label, col_x, sy, 16, pal.primary, ctx.text_mode, align="center")
                render_paragraph_bars(doc, col_x - w * 0.14, sy + 22, w * 0.28, 2, 16, 5, preblend_hex(pal.ink, pal.bg, 0.38), align="center")
    elif layout in ("left_sidebar_menu", "right_sidebar_menu"):
        sb_w = w * 0.30
        if layout == "left_sidebar_menu":
            doc.add_rect(0, 0, sb_w, h, fill=pal.primary, layer="02_Main_Artwork")
            doc.add_rect(sb_w, 0, 8, h, fill=pal.accent, layer="03_Accents")
            title_x, list_x = sb_w * 0.5, sb_w + (w - sb_w) * 0.5
        else:
            doc.add_rect(w - sb_w, 0, sb_w, h, fill=pal.primary, layer="02_Main_Artwork")
            doc.add_rect(w - sb_w - 8, 0, 8, h, fill=pal.accent, layer="03_Accents")
            title_x, list_x = w - sb_w * 0.5, (w - sb_w) * 0.5
        render_text_or_bars(doc, "MENU", title_x, h * 0.45, 38, pal.bg, ctx.text_mode, align="center")
        render_text_or_bars(doc, "EVENING", title_x, h * 0.55, 18, pal.accent, ctx.text_mode, align="center")
        for idx, label in enumerate(("STARTERS", "MAIN COURSE", "DESSERT")):
            sy = h * 0.22 + idx * (h * 0.24)
            render_text_or_bars(doc, label, list_x, sy, 18, pal.primary, ctx.text_mode, align="center")
            render_paragraph_bars(doc, list_x - w * 0.20, sy + 26, w * 0.40, 2, 18, 6, preblend_hex(pal.ink, pal.bg, 0.36), align="center")
    else:
        doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
        cx = w * 0.5
        render_text_or_bars(doc, "EVENT MENU", cx, pad + 64, 34, pal.ink, ctx.text_mode, align="center")
        doc.add_polyline([(cx - 120, pad + 96), (cx + 120, pad + 96)], stroke=pal.accent, stroke_width=2.2, layer="03_Accents")
        sections = ["STARTERS", "MAIN COURSE", "DESSERT"]
        sec_h = (h - 2 * pad - 150) / 3.0
        for idx, label in enumerate(sections):
            sy = pad + 132 + idx * sec_h
            render_text_or_bars(doc, label, cx, sy, 18, pal.primary, ctx.text_mode, align="center")
            render_paragraph_bars(doc, cx - min(w * 0.25, 260), sy + 24, min(w * 0.50, 520), 2, 18, 6, preblend_hex(pal.ink, pal.bg, 0.36), align="center")
            if idx < 2:
                doc.add_polygon([(cx - 6, sy + sec_h - 26), (cx, sy + sec_h - 32), (cx + 6, sy + sec_h - 26), (cx, sy + sec_h - 20)], fill=pal.accent, layer="03_Accents")
