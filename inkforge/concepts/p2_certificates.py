"""Pillar 2, Category 2: Sertifikat, Piagam & Award Frame (8 Sub-Concepts on 12-Col Grid)."""

from __future__ import annotations

import math
from typing import List

from ..core.art_director import Grid12
from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import regular_polygon_points, star_polygon_points
from ..core.scene import Point
from ..core.text_outline import render_paragraph_bars, render_text_or_bars
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 2: Template"
CAT = "Sertifikat, Piagam & Award Frame"


def _certificate_body_layout(
    ctx: GenerationContext,
    g: Grid12,
    seal_pos: str = "bottom_center",
    cx_ratio: float = 0.5,
) -> None:
    """Standard high-craft certificate typography slots, signature lines & vector award seal."""
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    cx = w * cx_ratio
    div_style = rng.choice(["bar", "diamond", "crest_dots", "double_bar"])
    y_shift = rng.uniform(-0.025, 0.025)

    render_text_or_bars(doc, "CERTIFICATE", cx, h * (0.24 + y_shift), 44, pal.ink, ctx.text_mode, align="center")
    render_text_or_bars(doc, "OF APPRECIATION", cx, h * (0.31 + y_shift), 18, pal.primary, ctx.text_mode, align="center")

    dy = h * (0.355 + y_shift)
    if div_style == "bar":
        doc.add_rect(cx - 84, dy, 168, 3.5, fill=pal.accent, layer="03_Accents")
    elif div_style == "diamond":
        doc.add_polyline([(cx - 110, dy), (cx + 110, dy)], stroke=pal.accent, stroke_width=1.6, layer="03_Accents")
        doc.add_polygon([(cx - 9, dy), (cx, dy - 7), (cx + 9, dy), (cx, dy + 7)], fill=pal.primary, layer="03_Accents")
    elif div_style == "crest_dots":
        for k in (-2, -1, 0, 1, 2):
            doc.add_circle(cx + k * 22, dy, 5.5 if k == 0 else 3.2, fill=pal.accent if k % 2 == 0 else pal.primary, layer="03_Accents")
    else:
        doc.add_rect(cx - 96, dy - 3, 192, 2.2, fill=pal.primary, layer="03_Accents")
        doc.add_rect(cx - 56, dy + 4, 112, 2.2, fill=pal.accent, layer="03_Accents")

    # Recipient name line
    render_text_or_bars(doc, "RECIPIENT NAME", cx, h * (0.465 + y_shift), 30, pal.primary, ctx.text_mode, align="center")
    doc.add_polyline([(cx - w * 0.24, h * (0.515 + y_shift)), (cx + w * 0.24, h * (0.515 + y_shift))], stroke=preblend_hex(pal.ink, pal.bg, 0.45), stroke_width=1.4, layer="04_Placeholder")
    render_paragraph_bars(doc, cx - w * 0.22, h * (0.555 + y_shift), w * 0.44, 2, 18, 6, preblend_hex(pal.ink, pal.bg, 0.35), align="center")

    # Signature lines
    sig_y = h * 0.78
    sig_span = w * 0.21
    for sx in (cx - sig_span, cx + sig_span):
        doc.add_polyline([(sx - 86, sig_y), (sx + 86, sig_y)], stroke=pal.ink, stroke_width=1.5, layer="04_Placeholder")
        render_text_or_bars(doc, "SIGNATURE", sx, sig_y + 18, 12, preblend_hex(pal.ink, pal.bg, 0.6), ctx.text_mode, align="center")

    # Vector award seal with dual ribbons
    if seal_pos == "bottom_center":
        scx, scy = cx, h * 0.77
    elif seal_pos == "right":
        scx, scy = w * 0.82, h * 0.72
    elif seal_pos == "left":
        scx, scy = w * 0.18, h * 0.72
    else:
        scx, scy = w * 0.82, h * 0.25

    sr = min(w, h) * rng.uniform(0.060, 0.076)
    for side in (-1.0, 1.0):
        rx = scx + side * sr * 0.32
        doc.add_polygon(
            [(rx - sr * 0.26, scy + sr * 0.4), (rx + sr * 0.26, scy + sr * 0.4), (rx + sr * 0.26, scy + sr * 1.45), (rx, scy + sr * 1.15), (rx - sr * 0.26, scy + sr * 1.45)],
            fill=pal.primary,
            layer="03_Accents",
        )
    rays = rng.choice([16, 20, 24])
    doc.add_polygon(star_polygon_points(scx, scy, sr, sr * 0.85, rays), fill=pal.accent, stroke=pal.ink, stroke_width=1.4, layer="03_Accents")
    doc.add_circle(scx, scy, sr * 0.68, fill=pal.surface, stroke=pal.ink, stroke_width=1.2, layer="03_Accents")
    doc.add_polygon(star_polygon_points(scx, scy, sr * 0.34, sr * 0.16, 5), fill=pal.accent, layer="03_Accents")


# 1. Bingkai Guilloche Klasik
@REGISTRY.register("p2_ce_01", "Sertifikat Bingkai Guilloche Klasik", PILLAR, CAT, "certificate-classic-guilloche", supports_text_mode=True)
def gen_cert_guilloche(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    pad = rng.uniform(30.0, 52.0)
    band_style = rng.choice(["top_bottom", "all_sides", "header_band", "left_right"])
    seal_pos = rng.choice(["bottom_center", "right", "left", "top_right"])
    freq = rng.uniform(0.32, 0.58)
    ctx.record_structure("p2_ce_01", {"tm": ctx.text_mode, "pad": round(pad, 1), "band": band_style, "seal": seal_pos, "s": ctx.seed % 587})

    if band_style == "header_band":
        doc.add_rect(0, 0, w, h * rng.uniform(0.12, 0.18), fill=pal.primary, layer="02_Main_Artwork")
    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.primary, stroke_width=4.0, layer="02_Main_Artwork")
    doc.add_rect(pad + 18, pad + 18, w - 2 * (pad + 18), h - 2 * (pad + 18), fill=pal.bg, stroke=pal.accent, stroke_width=1.8, layer="02_Main_Artwork")

    if band_style in ("top_bottom", "all_sides", "header_band"):
        for by in (pad + 9, h - pad - 9):
            for ph in (0.0, math.pi):
                pts = [(pad + (w - 2 * pad) * s / 120, by + 6.5 * math.sin(s * freq + ph)) for s in range(121)]
                doc.add_polyline(pts, stroke=pal.accent if ph == 0 else pal.primary, stroke_width=1.3, layer="02_Main_Artwork")
    if band_style in ("left_right", "all_sides"):
        for bx in (pad + 9, w - pad - 9):
            for ph in (0.0, math.pi):
                pts = [(bx + 6.5 * math.sin(s * freq + ph), pad + (h - 2 * pad) * s / 90) for s in range(91)]
                doc.add_polyline(pts, stroke=pal.primary if ph == 0 else pal.accent, stroke_width=1.3, layer="02_Main_Artwork")

    # Corner rosette medallions
    if rng.random() > 0.35:
        rr = rng.uniform(18.0, 28.0)
        for cx, cy in ((pad + 20, pad + 20), (w - pad - 20, pad + 20), (w - pad - 20, h - pad - 20), (pad + 20, h - pad - 20)):
            doc.add_polygon(star_polygon_points(cx, cy, rr, rr * 0.55, 8), fill=pal.primary, stroke=pal.accent, stroke_width=1.1, layer="03_Accents")
    _certificate_body_layout(ctx, g, seal_pos=seal_pos)


# 2. Bingkai Art Deco Mewah
@REGISTRY.register("p2_ce_02", "Sertifikat Bingkai Art Deco Mewah", PILLAR, CAT, "certificate-luxury-art-deco", supports_text_mode=True)
def gen_cert_art_deco(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    pad = rng.uniform(28.0, 48.0)
    variant = rng.choice(["stepped_corners", "diagonal_corners", "top_bottom_fans", "pillar_flanks"])
    seal_pos = rng.choice(["bottom_center", "right", "left", "top_right"])
    scale = rng.uniform(0.82, 1.32)
    ctx.record_structure("p2_ce_02", {"tm": ctx.text_mode, "v": variant, "sc": round(scale, 2), "seal": seal_pos, "s": ctx.seed % 577})

    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=pal.accent, stroke_width=3.5, layer="02_Main_Artwork")
    doc.add_rect(pad + 14, pad + 14, w - 2 * (pad + 14), h - 2 * (pad + 14), fill=None, stroke=pal.primary, stroke_width=1.6, layer="02_Main_Artwork")

    if variant == "stepped_corners":
        for cx, cy, sx, sy in ((pad, pad, 1, 1), (w - pad, pad, -1, 1), (w - pad, h - pad, -1, -1), (pad, h - pad, 1, -1)):
            for r in (96.0 * scale, 70.0 * scale, 46.0 * scale):
                pts = [(cx, cy), (cx + sx * r, cy), (cx + sx * r, cy + sy * r * 0.35), (cx + sx * r * 0.35, cy + sy * r), (cx, cy + sy * r)]
                doc.add_polygon(pts, fill=pal.primary if r == 70.0 * scale else pal.accent, stroke=pal.bg, stroke_width=1.5, layer="02_Main_Artwork")
    elif variant == "diagonal_corners":
        corners = ((pad, pad, 1, 1), (w - pad, h - pad, -1, -1)) if rng.random() > 0.5 else ((w - pad, pad, -1, 1), (pad, h - pad, 1, -1))
        for cx, cy, sx, sy in corners:
            for idx, r in enumerate((135.0 * scale, 98.0 * scale, 62.0 * scale)):
                pts = [(cx, cy), (cx + sx * r, cy), (cx, cy + sy * r)]
                doc.add_polygon(pts, fill=pal.primary if idx % 2 == 0 else pal.accent, stroke=pal.bg, stroke_width=1.6, layer="02_Main_Artwork")
    elif variant == "top_bottom_fans":
        for cy, sign in ((pad, 1.0), (h - pad, -1.0)):
            doc.add_polygon([(w * 0.5 - 140 * scale, cy), (w * 0.5 + 140 * scale, cy), (w * 0.5 + 88 * scale, cy + sign * 48 * scale), (w * 0.5 - 88 * scale, cy + sign * 48 * scale)], fill=pal.primary, stroke=pal.accent, stroke_width=2.0, layer="02_Main_Artwork")
            doc.add_polygon([(w * 0.5 - 66 * scale, cy), (w * 0.5 + 66 * scale, cy), (w * 0.5, cy + sign * 64 * scale)], fill=pal.accent, layer="03_Accents")
    else:
        fw = w * rng.uniform(0.08, 0.13)
        for fx in (pad, w - pad - fw):
            doc.add_rect(fx, pad, fw, h - 2 * pad, fill=pal.primary, layer="02_Main_Artwork")
            doc.add_rect(fx + fw * 0.35, pad + 24, fw * 0.30, h - 2 * pad - 48, fill=pal.accent, layer="03_Accents")
    _certificate_body_layout(ctx, g, seal_pos=seal_pos)


# 3. Bingkai Korporat Modern Diagonal
@REGISTRY.register("p2_ce_03", "Sertifikat Korporat Modern Diagonal", PILLAR, CAT, "certificate-modern-diagonal", supports_text_mode=True)
def gen_cert_modern_diagonal(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    orient = rng.choice(["tl_br", "tr_bl", "left_wedge", "right_wedge", "top_chevron"])
    dx = rng.uniform(0.20, 0.34)
    dy = rng.uniform(0.36, 0.56)
    seal_pos = rng.choice(["bottom_center", "right", "left"])
    ctx.record_structure("p2_ce_03", {"tm": ctx.text_mode, "o": orient, "dx": round(dx, 2), "seal": seal_pos, "s": ctx.seed % 571})

    if orient == "tl_br":
        doc.add_polygon([(0, 0), (w * dx, 0), (0, h * dy)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * (dx - 0.04), 0), (w * (dx + 0.03), 0), (0, h * (dy + 0.06)), (0, h * (dy - 0.03))], fill=pal.accent, layer="03_Accents")
        doc.add_polygon([(w, h), (w * (1 - dx), h), (w, h * (1 - dy))], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * (1 - dx + 0.04), h), (w * (1 - dx - 0.03), h), (w, h * (1 - dy - 0.06)), (w, h * (1 - dy + 0.03))], fill=pal.accent, layer="03_Accents")
    elif orient == "tr_bl":
        doc.add_polygon([(w, 0), (w * (1 - dx), 0), (w, h * dy)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * (1 - dx - 0.03), 0), (w * (1 - dx + 0.04), 0), (w, h * (dy - 0.03)), (w, h * (dy + 0.06))], fill=pal.accent, layer="03_Accents")
        doc.add_polygon([(0, h), (w * dx, h), (0, h * (1 - dy))], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * (dx + 0.03), h), (w * (dx - 0.04), h), (0, h * (1 - dy + 0.03)), (0, h * (1 - dy - 0.06))], fill=pal.accent, layer="03_Accents")
    elif orient == "left_wedge":
        doc.add_polygon([(0, 0), (w * dx, 0), (w * (dx * 0.55), h), (0, h)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * dx, 0), (w * (dx + 0.035), 0), (w * (dx * 0.55 + 0.035), h), (w * (dx * 0.55), h)], fill=pal.accent, layer="03_Accents")
    elif orient == "right_wedge":
        doc.add_polygon([(w, 0), (w * (1 - dx), 0), (w * (1 - dx * 0.55), h), (w, h)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * (1 - dx), 0), (w * (1 - dx - 0.035), 0), (w * (1 - dx * 0.55 - 0.035), h), (w * (1 - dx * 0.55), h)], fill=pal.accent, layer="03_Accents")
    else:
        doc.add_polygon([(0, 0), (w, 0), (w, h * 0.14), (w * 0.5, h * 0.21), (0, h * 0.14)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(0, h * 0.14), (w * 0.5, h * 0.21), (w, h * 0.14), (w, h * 0.165), (w * 0.5, h * 0.235), (0, h * 0.165)], fill=pal.accent, layer="03_Accents")

    doc.add_rect(32, 32, w - 64, h - 64, fill=None, stroke=preblend_hex(pal.ink, pal.bg, 0.3), stroke_width=1.4, layer="02_Main_Artwork")
    cx_r = 0.56 if orient == "left_wedge" else (0.44 if orient == "right_wedge" else 0.50)
    _certificate_body_layout(ctx, g, seal_pos=seal_pos, cx_ratio=cx_r)


# 4. Bingkai Minimalis Garis Ganda + Segel Pita
@REGISTRY.register("p2_ce_04", "Sertifikat Minimalis Garis Ganda & Segel", PILLAR, CAT, "certificate-minimalist-double-line", supports_text_mode=True)
def gen_cert_minimal_double(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    pad = rng.uniform(34.0, 56.0)
    ribbon_loc = rng.choice(["top_center", "top_left", "top_right", "left_band", "bottom_bar"])
    seal_pos = rng.choice(["bottom_center", "right", "left"])
    ctx.record_structure("p2_ce_04", {"tm": ctx.text_mode, "rib": ribbon_loc, "seal": seal_pos, "s": ctx.seed % 569})

    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=pal.ink, stroke_width=2.5, layer="02_Main_Artwork")
    doc.add_rect(pad + 12, pad + 12, w - 2 * (pad + 12), h - 2 * (pad + 12), fill=None, stroke=pal.accent, stroke_width=1.3, layer="02_Main_Artwork")

    if ribbon_loc in ("top_center", "top_left", "top_right"):
        rx = w * 0.5 if ribbon_loc == "top_center" else (w * 0.18 if ribbon_loc == "top_left" else w * 0.82)
        rw = rng.uniform(28.0, 44.0)
        rh = rng.uniform(76.0, 118.0)
        doc.add_polygon([(rx - rw, pad), (rx + rw, pad), (rx + rw, pad + rh), (rx, pad + rh - 22), (rx - rw, pad + rh)], fill=pal.primary, layer="03_Accents")
    elif ribbon_loc == "left_band":
        doc.add_rect(pad, pad, w * 0.08, h - 2 * pad, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(pad + w * 0.08, pad, 8, h - 2 * pad, fill=pal.accent, layer="03_Accents")
    else:
        doc.add_rect(pad, h - pad - 44, w - 2 * pad, 44, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(pad, h - pad - 50, w - 2 * pad, 6, fill=pal.accent, layer="03_Accents")
    _certificate_body_layout(ctx, g, seal_pos=seal_pos)


# 5. Bingkai Medali Penghargaan
@REGISTRY.register("p2_ce_05", "Sertifikat Bingkai Medali Penghargaan", PILLAR, CAT, "certificate-award-medallion", supports_text_mode=True)
def gen_cert_award_medallion(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    side = rng.choice(["left", "right", "top", "bottom"])
    thick = rng.uniform(0.11, 0.20)
    seal_pos = "right" if side == "left" else ("left" if side == "right" else rng.choice(["bottom_center", "right", "left"]))
    ctx.record_structure("p2_ce_05", {"tm": ctx.text_mode, "side": side, "th": round(thick, 2), "seal": seal_pos, "s": ctx.seed % 563})

    if side == "left":
        doc.add_rect(0, 0, w * thick, h, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(w * thick, 0, 11, h, fill=pal.accent, layer="03_Accents")
        doc.add_rect(w * (thick + 0.03), 36, w * (0.94 - thick), h - 72, fill=None, stroke=preblend_hex(pal.primary, pal.bg, 0.45), stroke_width=1.6, layer="02_Main_Artwork")
        _certificate_body_layout(ctx, g, seal_pos=seal_pos, cx_ratio=0.5 + thick * 0.45)
    elif side == "right":
        doc.add_rect(w * (1 - thick), 0, w * thick, h, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(w * (1 - thick) - 11, 0, 11, h, fill=pal.accent, layer="03_Accents")
        doc.add_rect(w * 0.03, 36, w * (0.94 - thick), h - 72, fill=None, stroke=preblend_hex(pal.primary, pal.bg, 0.45), stroke_width=1.6, layer="02_Main_Artwork")
        _certificate_body_layout(ctx, g, seal_pos=seal_pos, cx_ratio=0.5 - thick * 0.45)
    elif side == "top":
        doc.add_rect(0, 0, w, h * thick, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(0, h * thick, w, 10, fill=pal.accent, layer="03_Accents")
        doc.add_rect(36, h * (thick + 0.03), w - 72, h * (0.94 - thick), fill=None, stroke=preblend_hex(pal.primary, pal.bg, 0.45), stroke_width=1.6, layer="02_Main_Artwork")
        _certificate_body_layout(ctx, g, seal_pos=seal_pos)
    else:
        doc.add_rect(0, h * (1 - thick), w, h * thick, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(0, h * (1 - thick) - 10, w, 10, fill=pal.accent, layer="03_Accents")
        doc.add_rect(36, 36, w - 72, h * (0.94 - thick), fill=None, stroke=preblend_hex(pal.primary, pal.bg, 0.45), stroke_width=1.6, layer="02_Main_Artwork")
        _certificate_body_layout(ctx, g, seal_pos="top_right")


# 6. Bingkai Ornamen Sudut Simetris
@REGISTRY.register("p2_ce_06", "Sertifikat Ornamen Sudut Simetris", PILLAR, CAT, "certificate-corner-ornaments", supports_text_mode=True)
def gen_cert_corner_ornament(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    pad = rng.uniform(32.0, 54.0)
    cut = rng.uniform(34.0, 78.0)
    corner_mode = rng.choice(["stars", "diamonds", "l_brackets", "arcs"])
    seal_pos = rng.choice(["bottom_center", "right", "left", "top_right"])
    ctx.record_structure("p2_ce_06", {"tm": ctx.text_mode, "cut": round(cut, 1), "cm": corner_mode, "seal": seal_pos, "s": ctx.seed % 557})

    oct_frame = [
        (pad + cut, pad), (w - pad - cut, pad), (w - pad, pad + cut), (w - pad, h - pad - cut),
        (w - pad - cut, h - pad), (pad + cut, h - pad), (pad, h - pad - cut), (pad, pad + cut),
    ]
    doc.add_polygon(oct_frame, fill=pal.surface, stroke=pal.primary, stroke_width=3.2, layer="02_Main_Artwork")
    corners = ((pad + 18, pad + 18, 1, 1), (w - pad - 18, pad + 18, -1, 1), (w - pad - 18, h - pad - 18, -1, -1), (pad + 18, h - pad - 18, 1, -1))
    for cx, cy, sx, sy in corners:
        if corner_mode == "stars":
            doc.add_polygon(star_polygon_points(cx, cy, 32, 13, rng.choice([6, 8, 10])), fill=pal.accent, stroke=pal.ink, stroke_width=1.2, layer="03_Accents")
        elif corner_mode == "diamonds":
            doc.add_polygon([(cx, cy - 26), (cx + 26, cy), (cx, cy + 26), (cx - 26, cy)], fill=pal.primary, stroke=pal.accent, stroke_width=2.0, layer="03_Accents")
        elif corner_mode == "l_brackets":
            doc.add_polygon([(cx - sx * 12, cy - sy * 12), (cx + sx * 76, cy - sy * 12), (cx + sx * 76, cy + sy * 8), (cx + sx * 8, cy + sy * 8), (cx + sx * 8, cy + sy * 76), (cx - sx * 12, cy + sy * 76)], fill=pal.primary, layer="03_Accents")
        else:
            doc.add_circle(cx, cy, 28, fill=pal.primary, stroke=pal.accent, stroke_width=2.5, layer="03_Accents")
    _certificate_body_layout(ctx, g, seal_pos=seal_pos)


# 7. Bingkai Akademik Formal
@REGISTRY.register("p2_ce_07", "Sertifikat Bingkai Akademik Formal", PILLAR, CAT, "certificate-formal-academic", supports_text_mode=True)
def gen_cert_academic(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    outer_pad = rng.uniform(18.0, 36.0)
    frame_w = rng.uniform(16.0, 34.0)
    crest_pos = rng.choice(["top_center", "top_left", "top_right", "dual_sides"])
    seal_pos = rng.choice(["bottom_center", "right", "left"])
    ctx.record_structure("p2_ce_07", {"tm": ctx.text_mode, "fw": round(frame_w, 1), "cp": crest_pos, "seal": seal_pos, "s": ctx.seed % 547})

    doc.add_rect(outer_pad, outer_pad, w - 2 * outer_pad, h - 2 * outer_pad, fill=pal.primary, layer="02_Main_Artwork")
    p2 = outer_pad + frame_w
    doc.add_rect(p2, p2, w - 2 * p2, h - 2 * p2, fill=pal.bg, stroke=pal.accent, stroke_width=2.6, layer="02_Main_Artwork")
    doc.add_rect(p2 + 12, p2 + 12, w - 2 * (p2 + 12), h - 2 * (p2 + 12), fill=None, stroke=pal.ink, stroke_width=1.2, layer="02_Main_Artwork")

    # Academic crest shield(s)
    if crest_pos == "dual_sides":
        locs = [(w * 0.16, h * 0.5), (w * 0.84, h * 0.5)]
    elif crest_pos == "top_left":
        locs = [(w * 0.16, p2 + 48)]
    elif crest_pos == "top_right":
        locs = [(w * 0.84, p2 + 48)]
    else:
        locs = [(w * 0.5, p2 + 44)]
    for cx, cy in locs:
        shield = [(cx - 30, cy - 26), (cx + 30, cy - 26), (cx + 30, cy + 14), (cx, cy + 38), (cx - 30, cy + 14)]
        doc.add_polygon(shield, fill=pal.accent, stroke=pal.ink, stroke_width=1.6, layer="03_Accents")
        doc.add_polygon(regular_polygon_points(cx, cy, 12, 6), fill=pal.primary, layer="03_Accents")
    _certificate_body_layout(ctx, g, seal_pos=seal_pos)


# 8. Bingkai Elegan Asimetris
@REGISTRY.register("p2_ce_08", "Sertifikat Bingkai Elegan Asimetris", PILLAR, CAT, "certificate-asymmetric-elegant", supports_text_mode=True)
def gen_cert_asymmetric(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    flank = rng.choice(["right", "left", "bottom_wave", "top_wave"])
    depth = rng.uniform(0.16, 0.28)
    amp = rng.uniform(0.04, 0.09)
    cycles = rng.choice([1.0, 1.5, 2.0])
    ctx.record_structure("p2_ce_08", {"tm": ctx.text_mode, "flank": flank, "d": round(depth, 2), "cyc": cycles, "s": ctx.seed % 541})

    if flank == "right":
        pts: List[Point] = [(w * (1 - depth), 0), (w, 0), (w, h), (w * (1 - depth - 0.04), h)]
        for s in range(25):
            t = 1.0 - s / 24.0
            pts.append((w * (1 - depth - 0.02 + amp * math.sin(t * math.pi * cycles)), h * t))
        doc.add_polygon(pts, fill=pal.primary, layer="02_Main_Artwork")
        cx_r, seal_pos = 0.44, "right"
    elif flank == "left":
        pts = [(w * depth, 0), (0, 0), (0, h), (w * (depth + 0.04), h)]
        for s in range(25):
            t = 1.0 - s / 24.0
            pts.append((w * (depth + 0.02 + amp * math.sin(t * math.pi * cycles)), h * t))
        doc.add_polygon(pts, fill=pal.primary, layer="02_Main_Artwork")
        cx_r, seal_pos = 0.56, "left"
    elif flank == "bottom_wave":
        pts = [(0, h), (w, h), (w, h * (1 - depth))]
        for s in range(25):
            t = 1.0 - s / 24.0
            pts.append((w * t, h * (1 - depth + amp * math.sin(t * math.pi * cycles))))
        doc.add_polygon(pts, fill=pal.primary, layer="02_Main_Artwork")
        cx_r, seal_pos = 0.50, "top_right"
    else:
        pts = [(0, 0), (w, 0), (w, h * depth)]
        for s in range(25):
            t = 1.0 - s / 24.0
            pts.append((w * t, h * (depth + amp * math.sin(t * math.pi * cycles))))
        doc.add_polygon(pts, fill=pal.primary, layer="02_Main_Artwork")
        cx_r, seal_pos = 0.50, "bottom_center"

    doc.add_rect(40, 40, w - 80, h - 80, fill=None, stroke=pal.accent, stroke_width=2.0, layer="03_Accents")
    _certificate_body_layout(ctx, g, seal_pos=seal_pos, cx_ratio=cx_r)
