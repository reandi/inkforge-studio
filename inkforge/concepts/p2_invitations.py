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


def _invite_center_text(ctx: GenerationContext, heading: str, sub: str) -> None:
    doc, pal = ctx.doc, ctx.palette
    w, h = doc.width, doc.height
    cx = w * 0.5
    render_text_or_bars(doc, "YOU ARE INVITED", cx, h * 0.30, 15, pal.accent, ctx.text_mode, align="center")
    render_text_or_bars(doc, heading, cx, h * 0.44, 42, pal.ink, ctx.text_mode, align="center")
    doc.add_rect(cx - 56, h * 0.51, 112, 3, fill=pal.accent, layer="03_Accents")
    render_text_or_bars(doc, sub, cx, h * 0.58, 20, pal.primary, ctx.text_mode, align="center")
    render_paragraph_bars(doc, cx - min(w * 0.22, 240), h * 0.66, min(w * 0.44, 480), 3, 20, 6, preblend_hex(pal.ink, pal.bg, 0.38), align="center")


# 1. Undangan Bingkai Botani Line-Art
@REGISTRY.register("p2_iv_01", "Undangan Bingkai Botani Line-Art", PILLAR, CAT, "invitation-botanical-lineart", supports_text_mode=True)
def gen_inv_botanical(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ctx.record_structure("p2_iv_01", {"tm": ctx.text_mode, "s": ctx.seed % 431})

    pad = min(w, h) * 0.09
    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
    doc.add_rect(pad + 12, pad + 12, w - 2 * (pad + 12), h - 2 * (pad + 12), fill=None, stroke=pal.accent, stroke_width=1.0, layer="02_Main_Artwork")
    # Delicate botanical corner sprays
    for cx, cy, base_a in ((pad + 14, pad + 14, math.pi * 0.25), (w - pad - 14, h - pad - 14, -math.pi * 0.75)):
        for k in range(7):
            a = base_a + (k - 3) * 0.22
            leaf = _leaf_polygon(cx, cy, min(w, h) * 0.14, min(w, h) * 0.045, a)
            doc.add_polygon(leaf, fill=pal.primary if k % 2 == 0 else None, stroke=pal.ink, stroke_width=1.4, layer="03_Accents")
    _invite_center_text(ctx, "CELEBRATION", "SAVE THE DATE")


# 2. Undangan Archway Emas
@REGISTRY.register("p2_iv_02", "Undangan Archway Emas", PILLAR, CAT, "invitation-gold-archway", supports_text_mode=True)
def gen_inv_gold_arch(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ctx.record_structure("p2_iv_02", {"tm": ctx.text_mode, "s": ctx.seed % 421})

    cx = w * 0.5
    aw = min(w * 0.64, h * 0.68)
    ah = h * 0.80
    top_y = (h - ah) * 0.5
    bot_y = top_y + ah
    r = aw * 0.5
    for dr, sw, fill_c, stroke_c in ((0.0, 3.0, pal.surface, pal.accent), (-14.0, 1.4, None, pal.primary)):
        rr = r + dr
        pts: List[Point] = [(cx - rr, bot_y + dr), (cx - rr, top_y + r)]
        for k in range(33):
            a = math.pi + math.pi * k / 32.0
            pts.append((cx + rr * math.cos(a), top_y + r + rr * math.sin(a)))
        pts.append((cx + rr, bot_y + dr))
        doc.add_polygon(pts, fill=fill_c, stroke=stroke_c, stroke_width=sw, layer="02_Main_Artwork")
    doc.add_polygon(star_polygon_points(cx, top_y + 22, 16, 6, 8), fill=pal.accent, layer="03_Accents")
    _invite_center_text(ctx, "GALA DINNER", "EVENING RECEPTION")


# 3. Undangan Art Deco Formal
@REGISTRY.register("p2_iv_03", "Undangan Art Deco Formal", PILLAR, CAT, "invitation-art-deco-formal", supports_text_mode=True)
def gen_inv_art_deco(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ctx.record_structure("p2_iv_03", {"tm": ctx.text_mode, "s": ctx.seed % 419})

    pad = min(w, h) * 0.08
    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=pal.accent, stroke_width=3.0, layer="02_Main_Artwork")
    doc.add_rect(pad + 16, pad + 16, w - 2 * (pad + 16), h - 2 * (pad + 16), fill=None, stroke=pal.primary, stroke_width=1.4, layer="02_Main_Artwork")
    # Symmetric top & bottom Art Deco sunburst crowns
    cx = w * 0.5
    for cy, sign in ((pad + 16, 1.0), (h - pad - 16, -1.0)):
        for k in range(-4, 5):
            ang = sign * (math.pi * 0.5) + k * 0.22
            doc.add_polyline([(cx, cy), (cx + 62 * math.cos(ang), cy + 62 * math.sin(ang))], stroke=pal.accent, stroke_width=2.0, layer="03_Accents")
        doc.add_polygon([(cx - 32, cy), (cx, cy + sign * 24), (cx + 32, cy)], fill=pal.primary, stroke=pal.accent, stroke_width=1.5, layer="03_Accents")
    _invite_center_text(ctx, "FORMAL INVITE", "BLACK TIE EVENT")


# 4. Kartu Ucapan Geometris Modern
@REGISTRY.register("p2_iv_04", "Kartu Ucapan Geometris Modern", PILLAR, CAT, "greeting-card-modern-geo", supports_text_mode=True)
def gen_inv_modern_geo(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ctx.record_structure("p2_iv_04", {"tm": ctx.text_mode, "s": ctx.seed % 409})

    # Balanced Bauhaus-inspired geometric greeting border
    doc.add_circle(w * 0.14, h * 0.18, min(w, h) * 0.16, fill=pal.accent, layer="02_Main_Artwork")
    doc.add_polygon([(w * 0.80, 0), (w, 0), (w, h * 0.36)], fill=pal.primary, layer="02_Main_Artwork")
    doc.add_polygon([(0, h * 0.72), (w * 0.24, h), (0, h)], fill=pal.secondary, layer="02_Main_Artwork")
    doc.add_circle(w * 0.86, h * 0.82, min(w, h) * 0.12, fill=pal.accent, layer="02_Main_Artwork")
    # Crisp floating card in center
    cw, ch = w * 0.68, h * 0.68
    doc.add_rect((w - cw) * 0.5, (h - ch) * 0.5, cw, ch, fill=pal.surface, stroke=pal.ink, stroke_width=2.0, rx=14.0, layer="02_Main_Artwork")
    _invite_center_text(ctx, "WARM WISHES", "SPECIAL OCCASION")


# 5. Undangan Karangan Bunga (Wreath)
@REGISTRY.register("p2_iv_05", "Undangan Karangan Bunga (Wreath)", PILLAR, CAT, "invitation-botanical-wreath", supports_text_mode=True)
def gen_inv_wreath(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ctx.record_structure("p2_iv_05", {"tm": ctx.text_mode, "s": ctx.seed % 401})

    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * 0.39
    doc.add_circle(cx, cy, rad, fill=pal.surface, stroke=pal.accent, stroke_width=2.0, layer="02_Main_Artwork")
    doc.add_circle(cx, cy, rad * 0.94, fill=None, stroke=pal.ink, stroke_width=1.2, layer="02_Main_Artwork")
    for i in range(24):
        a = math.tau * i / 24
        px, py = cx + rad * math.cos(a), cy + rad * math.sin(a)
        leaf = _leaf_polygon(px, py, rad * 0.16, rad * 0.06, a + math.pi * 0.5 - 0.35)
        doc.add_polygon(leaf, fill=pal.primary if i % 2 == 0 else pal.secondary, layer="03_Accents")
    _invite_center_text(ctx, "JOIN US", "GARDEN CEREMONY")


# 6. Kartu Menu / Acara Minimalis
@REGISTRY.register("p2_iv_06", "Kartu Menu & Acara Minimalis", PILLAR, CAT, "minimalist-menu-event-card", supports_text_mode=True)
def gen_inv_menu_card(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_iv_06", {"tm": ctx.text_mode, "s": ctx.seed % 397})

    pad = min(w, h) * 0.08
    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
    cx = w * 0.5
    render_text_or_bars(doc, "EVENT MENU", cx, pad + 64, 34, pal.ink, ctx.text_mode, align="center")
    doc.add_polyline([(cx - 120, pad + 96), (cx + 120, pad + 96)], stroke=pal.accent, stroke_width=2.2, layer="03_Accents")

    # 3 structured course sections with ornamental dividers
    sections = ["STARTERS", "MAIN COURSE", "DESSERT"]
    sec_h = (h - 2 * pad - 150) / 3.0
    for idx, label in enumerate(sections):
        sy = pad + 132 + idx * sec_h
        render_text_or_bars(doc, label, cx, sy, 18, pal.primary, ctx.text_mode, align="center")
        render_paragraph_bars(doc, cx - min(w * 0.25, 260), sy + 24, min(w * 0.50, 520), 2, 18, 6, preblend_hex(pal.ink, pal.bg, 0.36), align="center")
        if idx < 2:
            doc.add_polygon([(cx - 6, sy + sec_h - 26), (cx, sy + sec_h - 32), (cx + 6, sy + sec_h - 26), (cx, sy + sec_h - 20)], fill=pal.accent, layer="03_Accents")
