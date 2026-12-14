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


def _certificate_body_layout(ctx: GenerationContext, g: Grid12, seal_pos: str = "bottom_center") -> None:
    """Standard high-craft certificate typography slots, signature lines & vector award seal."""
    doc, pal = ctx.doc, ctx.palette
    w, h = doc.width, doc.height
    cx = w * 0.5

    render_text_or_bars(doc, "CERTIFICATE", cx, h * 0.25, 44, pal.ink, ctx.text_mode, align="center")
    render_text_or_bars(doc, "OF APPRECIATION", cx, h * 0.32, 18, pal.primary, ctx.text_mode, align="center")
    doc.add_rect(cx - 80, h * 0.36, 160, 3.0, fill=pal.accent, layer="03_Accents")
    # Recipient name line
    render_text_or_bars(doc, "RECIPIENT NAME", cx, h * 0.47, 30, pal.primary, ctx.text_mode, align="center")
    doc.add_polyline([(cx - w * 0.26, h * 0.52), (cx + w * 0.26, h * 0.52)], stroke=preblend_hex(pal.ink, pal.bg, 0.45), stroke_width=1.4, layer="04_Placeholder")
    render_paragraph_bars(doc, cx - w * 0.24, h * 0.56, w * 0.48, 2, 18, 6, preblend_hex(pal.ink, pal.bg, 0.35), align="center")

    # Signature lines (left & right)
    sig_y = h * 0.78
    for sx in (w * 0.28, w * 0.72):
        doc.add_polyline([(sx - 96, sig_y), (sx + 96, sig_y)], stroke=pal.ink, stroke_width=1.5, layer="04_Placeholder")
        render_text_or_bars(doc, "SIGNATURE", sx, sig_y + 18, 12, preblend_hex(pal.ink, pal.bg, 0.6), ctx.text_mode, align="center")

    # Vector award seal with dual ribbons
    scx = cx if seal_pos == "bottom_center" else (w * 0.80 if seal_pos == "right" else w * 0.20)
    scy = h * 0.77 if seal_pos == "bottom_center" else h * 0.72
    sr = min(w, h) * 0.068
    for side in (-1.0, 1.0):
        rx = scx + side * sr * 0.32
        doc.add_polygon([(rx - sr * 0.26, scy + sr * 0.4), (rx + sr * 0.26, scy + sr * 0.4), (rx + sr * 0.26, scy + sr * 1.45), (rx, scy + sr * 1.15), (rx - sr * 0.26, scy + sr * 1.45)], fill=pal.primary, layer="03_Accents")
    doc.add_polygon(star_polygon_points(scx, scy, sr, sr * 0.85, 20), fill=pal.accent, stroke=pal.ink, stroke_width=1.4, layer="03_Accents")
    doc.add_circle(scx, scy, sr * 0.68, fill=pal.surface, stroke=pal.ink, stroke_width=1.2, layer="03_Accents")
    doc.add_polygon(star_polygon_points(scx, scy, sr * 0.34, sr * 0.16, 5), fill=pal.accent, layer="03_Accents")


# 1. Bingkai Guilloche Klasik
@REGISTRY.register("p2_ce_01", "Sertifikat Bingkai Guilloche Klasik", PILLAR, CAT, "certificate-classic-guilloche", supports_text_mode=True)
def gen_cert_guilloche(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_01", {"tm": ctx.text_mode, "s": ctx.seed % 587})

    pad = 40.0
    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=pal.surface, stroke=pal.primary, stroke_width=4.0, layer="02_Main_Artwork")
    doc.add_rect(pad + 18, pad + 18, w - 2 * (pad + 18), h - 2 * (pad + 18), fill=pal.bg, stroke=pal.accent, stroke_width=1.8, layer="02_Main_Artwork")
    # Woven guilloche sine border wave along top & bottom
    for by in (pad + 9, h - pad - 9):
        for ph in (0.0, math.pi):
            pts = [(pad + (w - 2 * pad) * s / 120, by + 6.5 * math.sin(s * 0.45 + ph)) for s in range(121)]
            doc.add_polyline(pts, stroke=pal.accent if ph == 0 else pal.primary, stroke_width=1.2, layer="02_Main_Artwork")
    _certificate_body_layout(ctx, g)


# 2. Bingkai Art Deco Mewah
@REGISTRY.register("p2_ce_02", "Sertifikat Bingkai Art Deco Mewah", PILLAR, CAT, "certificate-luxury-art-deco", supports_text_mode=True)
def gen_cert_art_deco(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_02", {"tm": ctx.text_mode, "s": ctx.seed % 577})

    pad = 36.0
    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=pal.accent, stroke_width=3.5, layer="02_Main_Artwork")
    doc.add_rect(pad + 14, pad + 14, w - 2 * (pad + 14), h - 2 * (pad + 14), fill=None, stroke=pal.primary, stroke_width=1.6, layer="02_Main_Artwork")
    # Art Deco stepped corner fans
    for cx, cy, sx, sy in ((pad, pad, 1, 1), (w - pad, pad, -1, 1), (w - pad, h - pad, -1, -1), (pad, h - pad, 1, -1)):
        for r in (96.0, 72.0, 48.0):
            pts = [(cx, cy), (cx + sx * r, cy), (cx + sx * r, cy + sy * r * 0.35), (cx + sx * r * 0.35, cy + sy * r), (cx, cy + sy * r)]
            doc.add_polygon(pts, fill=pal.primary if r == 72.0 else pal.accent, stroke=pal.bg, stroke_width=1.5, layer="02_Main_Artwork")
    _certificate_body_layout(ctx, g)


# 3. Bingkai Korporat Modern Diagonal
@REGISTRY.register("p2_ce_03", "Sertifikat Korporat Modern Diagonal", PILLAR, CAT, "certificate-modern-diagonal", supports_text_mode=True)
def gen_cert_modern_diagonal(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_03", {"tm": ctx.text_mode, "s": ctx.seed % 571})

    doc.add_polygon([(0, 0), (w * 0.28, 0), (0, h * 0.45)], fill=pal.primary, layer="02_Main_Artwork")
    doc.add_polygon([(w * 0.24, 0), (w * 0.30, 0), (0, h * 0.50), (0, h * 0.42)], fill=pal.accent, layer="03_Accents")
    doc.add_polygon([(w, h), (w * 0.72, h), (w, h * 0.55)], fill=pal.primary, layer="02_Main_Artwork")
    doc.add_polygon([(w * 0.76, h), (w * 0.70, h), (w, h * 0.50), (w, h * 0.58)], fill=pal.accent, layer="03_Accents")
    doc.add_rect(32, 32, w - 64, h - 64, fill=None, stroke=preblend_hex(pal.ink, pal.bg, 0.3), stroke_width=1.4, layer="02_Main_Artwork")
    _certificate_body_layout(ctx, g)


# 4. Bingkai Minimalis Garis Ganda + Segel Pita
@REGISTRY.register("p2_ce_04", "Sertifikat Minimalis Garis Ganda & Segel", PILLAR, CAT, "certificate-minimalist-double-line", supports_text_mode=True)
def gen_cert_minimal_double(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_04", {"tm": ctx.text_mode, "s": ctx.seed % 569})

    doc.add_rect(44, 44, w - 88, h - 88, fill=None, stroke=pal.ink, stroke_width=2.5, layer="02_Main_Artwork")
    doc.add_rect(54, 54, w - 108, h - 108, fill=None, stroke=pal.accent, stroke_width=1.2, layer="02_Main_Artwork")
    # Top accent ribbon bookmark
    doc.add_polygon([(w * 0.5 - 32, 44), (w * 0.5 + 32, 44), (w * 0.5 + 32, 118), (w * 0.5, 98), (w * 0.5 - 32, 118)], fill=pal.primary, layer="03_Accents")
    _certificate_body_layout(ctx, g)


# 5. Bingkai Medali Penghargaan
@REGISTRY.register("p2_ce_05", "Sertifikat Bingkai Medali Penghargaan", PILLAR, CAT, "certificate-award-medallion", supports_text_mode=True)
def gen_cert_award_medallion(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_05", {"tm": ctx.text_mode, "s": ctx.seed % 563})

    # Left vertical prestige column
    doc.add_rect(0, 0, w * 0.14, h, fill=pal.primary, layer="02_Main_Artwork")
    doc.add_rect(w * 0.14, 0, 10, h, fill=pal.accent, layer="03_Accents")
    doc.add_rect(w * 0.17, 36, w * 0.80, h - 72, fill=None, stroke=preblend_hex(pal.primary, pal.bg, 0.45), stroke_width=1.6, layer="02_Main_Artwork")
    _certificate_body_layout(ctx, g, seal_pos="right")


# 6. Bingkai Ornamen Sudut Simetris
@REGISTRY.register("p2_ce_06", "Sertifikat Ornamen Sudut Simetris", PILLAR, CAT, "certificate-corner-ornaments", supports_text_mode=True)
def gen_cert_corner_ornament(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_06", {"tm": ctx.text_mode, "s": ctx.seed % 557})

    pad = 42.0
    cut = 44.0
    oct_frame = [(pad + cut, pad), (w - pad - cut, pad), (w - pad, pad + cut), (w - pad, h - pad - cut), (w - pad - cut, h - pad), (pad + cut, h - pad), (pad, h - pad - cut), (pad, pad + cut)]
    doc.add_polygon(oct_frame, fill=pal.surface, stroke=pal.primary, stroke_width=3.2, layer="02_Main_Artwork")
    for cx, cy in ((pad + 18, pad + 18), (w - pad - 18, pad + 18), (w - pad - 18, h - pad - 18), (pad + 18, h - pad - 18)):
        doc.add_polygon(star_polygon_points(cx, cy, 28, 12, 8), fill=pal.accent, stroke=pal.ink, stroke_width=1.2, layer="03_Accents")
    _certificate_body_layout(ctx, g)


# 7. Bingkai Akademik Formal
@REGISTRY.register("p2_ce_07", "Sertifikat Bingkai Akademik Formal", PILLAR, CAT, "certificate-formal-academic", supports_text_mode=True)
def gen_cert_academic(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_07", {"tm": ctx.text_mode, "s": ctx.seed % 547})

    doc.add_rect(28, 28, w - 56, h - 56, fill=pal.primary, layer="02_Main_Artwork")
    doc.add_rect(48, 48, w - 96, h - 96, fill=pal.bg, stroke=pal.accent, stroke_width=2.5, layer="02_Main_Artwork")
    doc.add_rect(60, 60, w - 120, h - 120, fill=None, stroke=pal.ink, stroke_width=1.2, layer="02_Main_Artwork")
    # Academic top crest shield
    cx = w * 0.5
    shield = [(cx - 28, 72), (cx + 28, 72), (cx + 28, 112), (cx, 134), (cx - 28, 112)]
    doc.add_polygon(shield, fill=pal.accent, stroke=pal.ink, stroke_width=1.6, layer="03_Accents")
    _certificate_body_layout(ctx, g)


# 8. Bingkai Elegan Asimetris
@REGISTRY.register("p2_ce_08", "Sertifikat Bingkai Elegan Asimetris", PILLAR, CAT, "certificate-asymmetric-elegant", supports_text_mode=True)
def gen_cert_asymmetric(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_ce_08", {"tm": ctx.text_mode, "s": ctx.seed % 541})

    # Sweeping asymmetric wave right flank
    pts: List[Point] = [(w * 0.80, 0), (w, 0), (w, h), (w * 0.74, h)]
    for s in range(25):
        t = 1.0 - s / 24.0
        pts.append((w * (0.76 + 0.06 * math.sin(t * math.pi)), h * t))
    doc.add_polygon(pts, fill=pal.primary, layer="02_Main_Artwork")
    doc.add_rect(40, 40, w - 80, h - 80, fill=None, stroke=pal.accent, stroke_width=2.0, layer="03_Accents")
    _certificate_body_layout(ctx, g, seal_pos="right")
