"""Pillar 2, Category 3: Kartu Nama, Kop Surat & Stationery (8 Sub-Concepts on 12-Col Grid)."""

from __future__ import annotations

import math

from ..core.art_director import Grid12
from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import regular_polygon_points
from ..core.text_outline import render_paragraph_bars, render_text_or_bars
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 2: Template"
CAT = "Kartu Nama, Kop Surat & Stationery"


def _logo_mark(doc, cx: float, cy: float, r: float, pal) -> None:
    doc.add_polygon(regular_polygon_points(cx, cy, r, 6, -math.pi / 6), fill=pal.accent, stroke=pal.ink, stroke_width=1.6, layer="03_Accents")
    doc.add_circle(cx, cy, r * 0.42, fill=pal.bg, layer="03_Accents")


# 1. Kartu Nama Depan-Belakang Korporat
@REGISTRY.register("p2_st_01", "Kartu Nama Depan-Belakang Korporat", PILLAR, CAT, "business-card-front-back", supports_text_mode=True)
def gen_bcard_front_back(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.surface)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_st_01", {"tm": ctx.text_mode, "s": ctx.seed % 523})

    cw = min(w * 0.42, 620.0)
    ch = cw * (55.0 / 90.0)
    cy = (h - ch) * 0.5
    x_front = w * 0.5 - cw - 24.0
    x_back = w * 0.5 + 24.0

    # Front card (dark brand face)
    doc.add_rect(x_front + 8, cy + 10, cw, ch, fill=preblend_hex(pal.ink, pal.surface, 0.18), rx=12.0, layer="01_Background", role="shadow")
    doc.add_rect(x_front, cy, cw, ch, fill=pal.primary, rx=12.0, layer="02_Main_Artwork")
    doc.add_polygon([(x_front + cw * 0.68, cy), (x_front + cw, cy), (x_front + cw, cy + ch), (x_front + cw * 0.82, cy + ch)], fill=pal.accent, layer="02_Main_Artwork")
    _logo_mark(doc, x_front + cw * 0.36, cy + ch * 0.45, 34.0, pal)
    render_text_or_bars(doc, "BRAND STUDIO", x_front + cw * 0.36, cy + ch * 0.74, 18, pal.bg, ctx.text_mode, align="center")

    # Back card (clean contact face)
    doc.add_rect(x_back + 8, cy + 10, cw, ch, fill=preblend_hex(pal.ink, pal.surface, 0.18), rx=12.0, layer="01_Background", role="shadow")
    doc.add_rect(x_back, cy, cw, ch, fill=pal.bg, rx=12.0, layer="02_Main_Artwork")
    doc.add_rect(x_back, cy, 14, ch, fill=pal.primary, layer="03_Accents")
    render_text_or_bars(doc, "ALEXANDER", x_back + 40, cy + 56, 22, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "CREATIVE DIRECTOR", x_back + 40, cy + 84, 12, pal.accent, ctx.text_mode, align="left")
    doc.add_rect(x_back + 40, cy + 106, 96, 3, fill=pal.primary, layer="03_Accents")
    render_paragraph_bars(doc, x_back + 40, cy + 132, cw * 0.56, 4, 22, 6, preblend_hex(pal.ink, pal.bg, 0.48))


# 2. Kartu Nama Minimalis Swiss
@REGISTRY.register("p2_st_02", "Kartu Nama Minimalis Swiss", PILLAR, CAT, "business-card-swiss-minimal", supports_text_mode=True)
def gen_bcard_swiss(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.surface)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_st_02", {"tm": ctx.text_mode, "s": ctx.seed % 521})

    cw = min(w * 0.62, 760.0)
    ch = cw * (55.0 / 90.0)
    x0, y0 = (w - cw) * 0.5, (h - ch) * 0.5
    doc.add_rect(x0 + 10, y0 + 12, cw, ch, fill=preblend_hex(pal.ink, pal.surface, 0.16), layer="01_Background", role="shadow")
    doc.add_rect(x0, y0, cw, ch, fill=pal.bg, stroke=pal.ink, stroke_width=2.0, layer="02_Main_Artwork")
    # Swiss grid hairline crosshair
    doc.add_polyline([(x0 + cw * 0.36, y0), (x0 + cw * 0.36, y0 + ch)], stroke=preblend_hex(pal.ink, pal.bg, 0.2), stroke_width=1.2, layer="02_Main_Artwork")
    doc.add_rect(x0 + 36, y0 + 36, 44, 44, fill=pal.accent, layer="03_Accents")
    render_text_or_bars(doc, "STUDIO", x0 + 36, y0 + ch - 48, 20, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "NAME SURNAME", x0 + cw * 0.42, y0 + 64, 26, pal.ink, ctx.text_mode, align="left")
    render_paragraph_bars(doc, x0 + cw * 0.42, y0 + ch * 0.52, cw * 0.48, 4, 24, 7, preblend_hex(pal.ink, pal.bg, 0.52))


# 3. Kartu Nama Vertikal Kreatif
@REGISTRY.register("p2_st_03", "Kartu Nama Vertikal Kreatif", PILLAR, CAT, "business-card-creative-vertical", supports_text_mode=True)
def gen_bcard_vertical(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.surface)
    ctx.record_structure("p2_st_03", {"tm": ctx.text_mode, "s": ctx.seed % 509})

    ch = min(h * 0.76, 660.0)
    cw = ch * (55.0 / 90.0)
    y0 = (h - ch) * 0.5
    for idx, x0 in enumerate((w * 0.5 - cw - 32, w * 0.5 + 32)):
        doc.add_rect(x0 + 8, y0 + 10, cw, ch, fill=preblend_hex(pal.ink, pal.surface, 0.18), rx=14.0, layer="01_Background", role="shadow")
        doc.add_rect(x0, y0, cw, ch, fill=pal.primary if idx == 0 else pal.bg, rx=14.0, layer="02_Main_Artwork")
        if idx == 0:
            doc.add_circle(x0 + cw * 0.5, y0 + ch * 0.36, cw * 0.28, fill=pal.accent, layer="03_Accents")
            _logo_mark(doc, x0 + cw * 0.5, y0 + ch * 0.36, 32.0, pal)
            render_text_or_bars(doc, "CREATIVE", x0 + cw * 0.5, y0 + ch * 0.72, 20, pal.bg, ctx.text_mode, align="center")
        else:
            doc.add_rect(x0, y0, cw, ch * 0.22, fill=pal.primary, rx=14.0, layer="02_Main_Artwork")
            render_text_or_bars(doc, "FULL NAME", x0 + 28, y0 + ch * 0.34, 20, pal.ink, ctx.text_mode, align="left")
            render_paragraph_bars(doc, x0 + 28, y0 + ch * 0.50, cw - 56, 5, 24, 6, preblend_hex(pal.ink, pal.bg, 0.45))


# 4. Kop Surat (Letterhead) Modern
@REGISTRY.register("p2_st_04", "Kop Surat (Letterhead) Modern", PILLAR, CAT, "letterhead-modern-corporate", supports_text_mode=True)
def gen_letterhead_modern(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_st_04", {"tm": ctx.text_mode, "s": ctx.seed % 503})

    # Clean diagonal corporate header + footer
    doc.add_polygon([(0, 0), (w, 0), (w, h * 0.11), (0, h * 0.16)], fill=pal.primary, layer="02_Main_Artwork")
    doc.add_polygon([(w * 0.62, 0), (w, 0), (w, h * 0.11), (w * 0.54, h * 0.13)], fill=pal.accent, layer="03_Accents")
    _logo_mark(doc, g.col_x(0) + 28, h * 0.075, 24.0, pal)
    render_text_or_bars(doc, "COMPANY NAME", g.col_x(1), h * 0.075, 22, pal.bg, ctx.text_mode, align="left")
    # Body content guide bars
    render_text_or_bars(doc, "OFFICIAL CORRESPONDENCE", g.col_x(0), h * 0.25, 20, pal.ink, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0), h * 0.32, g.content_w, 6, 26, 7, preblend_hex(pal.ink, pal.bg, 0.25))
    render_paragraph_bars(doc, g.col_x(0), h * 0.56, g.content_w * 0.85, 4, 26, 7, preblend_hex(pal.ink, pal.bg, 0.25))
    # Footer contact bar
    doc.add_rect(0, h - 42, w, 42, fill=pal.surface, layer="02_Main_Artwork")
    doc.add_rect(0, h - 46, w, 4, fill=pal.accent, layer="03_Accents")
    render_paragraph_bars(doc, g.col_x(0), h - 25, g.span_w(4), 1, 14, 6, preblend_hex(pal.ink, pal.bg, 0.45))


# 5. Kop Surat Eksekutif Elegan
@REGISTRY.register("p2_st_05", "Kop Surat Eksekutif Elegan", PILLAR, CAT, "letterhead-executive-elegant", supports_text_mode=True)
def gen_letterhead_executive(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_st_05", {"tm": ctx.text_mode, "s": ctx.seed % 499})

    doc.add_rect(0, 0, 22, h, fill=pal.primary, layer="02_Main_Artwork")
    doc.add_rect(22, 0, 5, h, fill=pal.accent, layer="03_Accents")
    _logo_mark(doc, g.col_x(0) + 40, g.margin_y + 32, 26.0, pal)
    render_text_or_bars(doc, "EXECUTIVE OFFICE", g.col_x(1) + 24, g.margin_y + 32, 24, pal.ink, ctx.text_mode, align="left")
    doc.add_polyline([(g.col_x(0), g.margin_y + 78), (w - g.margin_x, g.margin_y + 78)], stroke=pal.accent, stroke_width=2.0, layer="03_Accents")
    render_paragraph_bars(doc, g.col_x(0), g.margin_y + 128, g.content_w, 8, 30, 7, preblend_hex(pal.ink, pal.bg, 0.24))
    doc.add_polyline([(g.col_x(0), h - g.margin_y - 36), (w - g.margin_x, h - g.margin_y - 36)], stroke=preblend_hex(pal.ink, pal.bg, 0.25), stroke_width=1.2, layer="03_Accents")


# 6. Amplop & Kartu Ucapan Bisnis
@REGISTRY.register("p2_st_06", "Amplop & Kartu Ucapan Bisnis", PILLAR, CAT, "envelope-business-card-set", supports_text_mode=True)
def gen_envelope_set(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.surface)
    ctx.record_structure("p2_st_06", {"tm": ctx.text_mode, "s": ctx.seed % 491})

    ew, eh = min(w * 0.68, 860.0), min(h * 0.56, 460.0)
    ex, ey = (w - ew) * 0.5, (h - eh) * 0.5 + 32
    # Envelope shadow & body
    doc.add_rect(ex + 10, ey + 12, ew, eh, fill=preblend_hex(pal.ink, pal.surface, 0.16), layer="01_Background", role="shadow")
    doc.add_rect(ex, ey, ew, eh, fill=pal.bg, stroke=pal.ink, stroke_width=1.8, layer="02_Main_Artwork")
    # Open envelope flap accent
    doc.add_polygon([(ex, ey), (ex + ew, ey), (ex + ew * 0.5, ey + eh * 0.48)], fill=pal.primary, stroke=pal.ink, stroke_width=1.6, layer="02_Main_Artwork")
    doc.add_polygon([(ex, ey + eh), (ex + ew * 0.5, ey + eh * 0.44), (ex + ew, ey + eh)], fill=adjust_lightness(pal.bg, -0.04), stroke=preblend_hex(pal.ink, pal.bg, 0.3), stroke_width=1.2, layer="02_Main_Artwork")
    # Wax seal at flap apex
    _logo_mark(doc, ex + ew * 0.5, ey + eh * 0.48, 28.0, pal)
    render_text_or_bars(doc, "BUSINESS GREETINGS", ex + ew * 0.5, ey - 42, 24, pal.ink, ctx.text_mode, align="center")


# 7. ID Card / Lanyard Vertikal
@REGISTRY.register("p2_st_07", "ID Card & Lanyard Vertikal", PILLAR, CAT, "vertical-id-card-lanyard", supports_text_mode=True)
def gen_id_card(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.surface)
    ctx.record_structure("p2_st_07", {"tm": ctx.text_mode, "s": ctx.seed % 487})

    ch = min(h * 0.78, 680.0)
    cw = ch * 0.62
    x0, y0 = (w - cw) * 0.5, (h - ch) * 0.5 + 16
    # Lanyard strap top
    doc.add_polygon([(w * 0.5 - 32, 0), (w * 0.5 + 32, 0), (w * 0.5 + 18, y0 + 24), (w * 0.5 - 18, y0 + 24)], fill=pal.primary, layer="02_Main_Artwork")
    # ID Card body
    doc.add_rect(x0 + 8, y0 + 10, cw, ch, fill=preblend_hex(pal.ink, pal.surface, 0.16), rx=18.0, layer="01_Background", role="shadow")
    doc.add_rect(x0, y0, cw, ch, fill=pal.bg, rx=18.0, layer="02_Main_Artwork")
    doc.add_polygon([(x0, y0), (x0 + cw, y0), (x0 + cw, y0 + ch * 0.30), (x0, y0 + ch * 0.38)], fill=pal.primary, layer="02_Main_Artwork")
    # Punch slot
    doc.add_rect(w * 0.5 - 26, y0 + 18, 52, 10, fill=pal.surface, rx=5.0, layer="03_Accents")
    # Avatar circular placeholder
    av_r = cw * 0.24
    doc.add_circle(w * 0.5, y0 + ch * 0.36, av_r + 6, fill=pal.bg, layer="03_Accents")
    doc.add_circle(w * 0.5, y0 + ch * 0.36, av_r, fill=preblend_hex(pal.ink, pal.bg, 0.18), stroke=pal.accent, stroke_width=3.0, layer="04_Placeholder")
    render_text_or_bars(doc, "STAFF MEMBER", w * 0.5, y0 + ch * 0.60, 20, pal.ink, ctx.text_mode, align="center")
    render_text_or_bars(doc, "ID 004829", w * 0.5, y0 + ch * 0.68, 14, pal.accent, ctx.text_mode, align="center")
    # Vector barcode stripes
    bx = x0 + cw * 0.22
    bw = cw * 0.56
    for k in range(22):
        sw = 3.0 if k % 3 == 0 else (6.0 if k % 5 == 0 else 2.0)
        doc.add_rect(bx + k * (bw / 22.0), y0 + ch * 0.78, sw, 46, fill=pal.ink, layer="04_Placeholder")


# 8. Set Stationery Terpadu (Letterhead + Business Card + Envelope)
@REGISTRY.register("p2_st_08", "Set Stationery Terpadu", PILLAR, CAT, "unified-brand-stationery-set", supports_text_mode=True)
def gen_stationery_set(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.surface)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_st_08", {"tm": ctx.text_mode, "s": ctx.seed % 479})

    # Left: A4 Letterhead sheet (cols 0..5)
    lx, ly, lw, lh = g.col_x(0), g.margin_y, g.span_w(6), g.content_h
    doc.add_rect(lx + 8, ly + 8, lw, lh, fill=preblend_hex(pal.ink, pal.surface, 0.14), layer="01_Background", role="shadow")
    doc.add_rect(lx, ly, lw, lh, fill=pal.bg, layer="02_Main_Artwork")
    doc.add_rect(lx, ly, lw, lh * 0.12, fill=pal.primary, layer="02_Main_Artwork")
    _logo_mark(doc, lx + 42, ly + lh * 0.06, 20.0, pal)
    render_paragraph_bars(doc, lx + 36, ly + lh * 0.22, lw - 72, 7, 26, 7, preblend_hex(pal.ink, pal.bg, 0.28))

    # Top-Right: DL Envelope (cols 6..11)
    ex, ey, ew, eh = g.col_x(6), g.margin_y, g.span_w(6), g.content_h * 0.44
    doc.add_rect(ex + 8, ey + 8, ew, eh, fill=preblend_hex(pal.ink, pal.surface, 0.14), layer="01_Background", role="shadow")
    doc.add_rect(ex, ey, ew, eh, fill=pal.bg, layer="02_Main_Artwork")
    doc.add_rect(ex, ey, 16, eh, fill=pal.accent, layer="03_Accents")
    _logo_mark(doc, ex + 52, ey + 42, 18.0, pal)
    render_paragraph_bars(doc, ex + ew * 0.42, ey + eh * 0.56, ew * 0.46, 3, 18, 6, preblend_hex(pal.ink, pal.bg, 0.35))

    # Bottom-Right: Front + Back Business Cards
    by = ey + eh + 32
    bh = g.content_h - eh - 32
    bw = (ew - 20) * 0.5
    doc.add_rect(ex, by, bw, bh, fill=pal.primary, rx=10.0, layer="02_Main_Artwork")
    _logo_mark(doc, ex + bw * 0.5, by + bh * 0.44, 24.0, pal)
    doc.add_rect(ex + bw + 20, by, bw, bh, fill=pal.bg, stroke=pal.primary, stroke_width=1.5, rx=10.0, layer="02_Main_Artwork")
    render_text_or_bars(doc, "CONTACT", ex + bw + 40, by + 44, 16, pal.ink, ctx.text_mode, align="left")
    render_paragraph_bars(doc, ex + bw + 40, by + 72, bw - 40, 3, 18, 6, preblend_hex(pal.ink, pal.bg, 0.42))
