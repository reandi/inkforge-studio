"""Pillar 2, Category 4: Banner Web, Flyer, Poster & Feed/Story Sosmed (8 Sub-Concepts).

Every template uses Grid12, includes clean Vector Photo Placeholders (arch/circle/diagonal/rounded),
accent ribbons, and crisp CTA buttons, with Blank Dummy Bars or Outlined Vector Text mode.
"""

from __future__ import annotations

from ..core.art_director import Grid12, add_vector_photo_placeholder
from ..core.color import adjust_lightness, preblend_hex
from ..core.text_outline import render_paragraph_bars, render_text_or_bars
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 2: Template"
CAT = "Banner Web, Flyer, Poster & Feed/Story Sosmed"


def _cta_button(ctx: GenerationContext, x: float, y: float, w: float, h: float, label: str, fill_c: str, text_c: str) -> None:
    ctx.doc.add_rect(x, y, w, h, fill=fill_c, rx=h * 0.5, layer="03_Accents")
    render_text_or_bars(ctx.doc, label, x + w * 0.5, y + h * 0.5, min(20.0, h * 0.42), text_c, ctx.text_mode, align="center", max_width=w - 24)


# 1. Poster Swiss Grid
@REGISTRY.register("p2_mk_01", "Poster Swiss Grid", PILLAR, CAT, "poster-swiss-grid-template", supports_text_mode=True)
def gen_poster_swiss(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_01", {"tm": ctx.text_mode, "s": ctx.seed % 467})

    # Left Swiss typographic column (cols 0..5)
    doc.add_rect(g.col_x(0), g.margin_y, g.span_w(3), 12, fill=pal.accent, layer="03_Accents")
    render_text_or_bars(doc, "DESIGN", g.col_x(0), g.margin_y + 72, 56, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "SUMMIT 2026", g.col_x(0), g.margin_y + 132, 34, pal.primary, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0), g.margin_y + 188, g.span_w(5), 4, 22, 7, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, g.col_x(0), h - g.margin_y - 64, 220, 56, "REGISTER NOW", pal.primary, pal.bg)

    # Right vector photo placeholder (cols 6..11)
    add_vector_photo_placeholder(doc, g.col_x(6), g.margin_y, g.span_w(6), g.content_h, pal, shape="rounded")
    # Accent ribbon badge
    doc.add_polygon([(g.col_x(6) - 18, g.margin_y + 36), (g.col_x(8), g.margin_y + 36), (g.col_x(8) - 18, g.margin_y + 84), (g.col_x(6) - 18, g.margin_y + 84)], fill=pal.accent, layer="03_Accents")


# 2. Flyer Korporat Diagonal
@REGISTRY.register("p2_mk_02", "Flyer Korporat Diagonal", PILLAR, CAT, "flyer-corporate-diagonal", supports_text_mode=True)
def gen_flyer_corporate(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_02", {"tm": ctx.text_mode, "s": ctx.seed % 463})

    # Diagonal hero structural backdrop
    doc.add_polygon([(0, 0), (w * 0.56, 0), (w * 0.44, h), (0, h)], fill=pal.primary, layer="02_Main_Artwork")
    doc.add_polygon([(w * 0.54, 0), (w * 0.58, 0), (w * 0.46, h), (w * 0.42, h)], fill=pal.accent, layer="03_Accents")

    # Left hero copy
    render_text_or_bars(doc, "BUSINESS", g.col_x(0), h * 0.28, 46, pal.bg, ctx.text_mode, align="left")
    render_text_or_bars(doc, "GROWTH PLAN", g.col_x(0), h * 0.37, 30, pal.accent, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0), h * 0.46, g.span_w(4), 4, 22, 6, preblend_hex(pal.bg, pal.primary, 0.72))
    _cta_button(ctx, g.col_x(0), h * 0.72, 224, 54, "LEARN MORE", pal.accent, pal.ink)

    # Right diagonal photo placeholder
    add_vector_photo_placeholder(doc, g.col_x(6), g.margin_y + 24, g.span_w(6), g.content_h - 48, pal, shape="diagonal")


# 3. Web Hero Banner Lebar
@REGISTRY.register("p2_mk_03", "Web Hero Banner Lebar", PILLAR, CAT, "web-hero-banner-wide", supports_text_mode=True)
def gen_web_hero_banner(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_03", {"tm": ctx.text_mode, "s": ctx.seed % 461})

    # Top sleek accent ribbon
    doc.add_rect(0, 0, w, 12, fill=pal.primary, layer="02_Main_Artwork")
    doc.add_rect(0, 0, w * 0.35, 12, fill=pal.accent, layer="03_Accents")

    # Left headline & dual CTA buttons (cols 0..5)
    doc.add_rect(g.col_x(0), h * 0.20, 148, 30, fill=preblend_hex(pal.accent, pal.bg, 0.28), rx=15.0, layer="03_Accents")
    render_text_or_bars(doc, "NEW PLATFORM", g.col_x(0) + 74, h * 0.20 + 15, 13, pal.ink, ctx.text_mode, align="center")
    render_text_or_bars(doc, "BUILD FASTER", g.col_x(0), h * 0.36, 52, pal.ink, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0), h * 0.46, g.span_w(5), 3, 22, 7, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, g.col_x(0), h * 0.66, 210, 56, "GET STARTED", pal.primary, pal.bg)
    _cta_button(ctx, g.col_x(0) + 230, h * 0.66, 180, 56, "DEMO", pal.surface, pal.ink)

    # Right circular hero visual placeholder (cols 6..11)
    add_vector_photo_placeholder(doc, g.col_x(6), g.margin_y + 16, g.span_w(6), g.content_h - 32, pal, shape="circle")


# 4. Social Media Feed 1:1 Promo
@REGISTRY.register("p2_mk_04", "Social Media Feed 1:1 Promo", PILLAR, CAT, "social-media-feed-promo", supports_text_mode=True)
def gen_social_feed(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_04", {"tm": ctx.text_mode, "s": ctx.seed % 457})

    # Framed editorial promo card with arch photo placeholder on right
    doc.add_rect(g.margin_x, g.margin_y, g.content_w, g.content_h, fill=pal.surface, rx=20.0, layer="01_Background")
    add_vector_photo_placeholder(doc, g.col_x(6), g.margin_y + 40, g.span_w(5), g.content_h - 80, pal, shape="arch")

    # Promo discount burst badge
    bx, by = g.col_x(10) + g.col_w * 0.4, g.margin_y + 92
    doc.add_circle(bx, by, 56, fill=pal.accent, stroke=pal.bg, stroke_width=4.0, layer="03_Accents")
    render_text_or_bars(doc, "30% OFF", bx, by, 18, pal.ink, ctx.text_mode, align="center")

    render_text_or_bars(doc, "SEASONAL", g.col_x(0) + 28, h * 0.30, 40, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "COLLECTION", g.col_x(0) + 28, h * 0.39, 32, pal.primary, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0) + 28, h * 0.49, g.span_w(4), 3, 22, 6, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, g.col_x(0) + 28, h * 0.68, 210, 56, "SHOP NOW", pal.primary, pal.bg)


# 5. Social Media Story 9:16
@REGISTRY.register("p2_mk_05", "Social Media Story 9:16", PILLAR, CAT, "social-media-story-vertical", supports_text_mode=True)
def gen_social_story(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_05", {"tm": ctx.text_mode, "s": ctx.seed % 449})

    # Top arch photo showcase + bottom swipe-up CTA panel
    doc.add_rect(0, 0, w, h * 0.56, fill=pal.primary, layer="01_Background")
    ph_w = min(g.content_w * 0.78, h * 0.44)
    ph_h = h * 0.48
    add_vector_photo_placeholder(doc, (w - ph_w) * 0.5, g.margin_y + 16, ph_w, ph_h, pal, shape="arch")

    # Bottom story content
    render_text_or_bars(doc, "NEW ARRIVAL", w * 0.5, h * 0.66, 36, pal.ink, ctx.text_mode, align="center")
    render_paragraph_bars(doc, w * 0.22, h * 0.73, w * 0.56, 2, 20, 6, preblend_hex(pal.ink, pal.bg, 0.42), align="center")
    _cta_button(ctx, w * 0.5 - 120, h * 0.84, 240, 54, "SWIPE UP", pal.accent, pal.ink)


# 6. Poster Event Geometris
@REGISTRY.register("p2_mk_06", "Poster Event Geometris", PILLAR, CAT, "geometric-event-poster", supports_text_mode=True)
def gen_event_poster(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_06", {"tm": ctx.text_mode, "s": ctx.seed % 443})

    # Bold geometric accent ribbon blocks
    doc.add_polygon([(0, 0), (w * 0.40, 0), (w * 0.26, h * 0.34), (0, h * 0.34)], fill=pal.accent, layer="02_Main_Artwork")
    doc.add_rect(w * 0.72, h * 0.68, w * 0.28, h * 0.32, fill=pal.primary, layer="02_Main_Artwork")
    add_vector_photo_placeholder(doc, g.col_x(5), g.margin_y + 24, g.span_w(6), g.content_h * 0.68, pal, shape="circle")

    render_text_or_bars(doc, "ANNUAL", g.col_x(0), h * 0.44, 46, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "CONFERENCE", g.col_x(0), h * 0.54, 34, pal.primary, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0), h * 0.62, g.span_w(4), 3, 20, 6, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, g.col_x(0), h * 0.78, 220, 54, "BOOK TICKET", pal.primary, pal.bg)


# 7. Brosur Cover Modern
@REGISTRY.register("p2_mk_07", "Brosur Cover Modern", PILLAR, CAT, "modern-brochure-cover", supports_text_mode=True)
def gen_brochure_cover(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_07", {"tm": ctx.text_mode, "s": ctx.seed % 439})

    # Large hero image placeholder occupying top 58%
    add_vector_photo_placeholder(doc, g.col_x(0), g.margin_y, g.content_w, g.content_h * 0.56, pal, shape="rounded")
    # Floating accent ribbon overlapping bottom of image
    doc.add_rect(g.col_x(0), g.margin_y + g.content_h * 0.52, g.span_w(4), 48, fill=pal.accent, rx=6.0, layer="03_Accents")
    render_text_or_bars(doc, "ANNUAL REPORT", g.col_x(0) + 20, g.margin_y + g.content_h * 0.52 + 24, 18, pal.ink, ctx.text_mode, align="left")

    # Bottom structured info + CTA
    by = g.margin_y + g.content_h * 0.66
    render_text_or_bars(doc, "COMPANY PROFILE", g.col_x(0), by + 20, 36, pal.ink, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0), by + 62, g.span_w(7), 3, 20, 6, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, g.col_x(9), by + 56, g.span_w(3), 56, "EXPLORE", pal.primary, pal.bg)


# 8. Banner Diskon / CTA
@REGISTRY.register("p2_mk_08", "Banner Diskon & CTA", PILLAR, CAT, "discount-cta-promo-banner", supports_text_mode=True)
def gen_discount_cta_banner(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.primary)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_mk_08", {"tm": ctx.text_mode, "s": ctx.seed % 433})

    # High-impact split banner with vector photo panel + bold CTA pill
    doc.add_polygon([(w * 0.56, 0), (w, 0), (w, h), (w * 0.48, h)], fill=pal.bg, layer="02_Main_Artwork")
    doc.add_polygon([(w * 0.54, 0), (w * 0.57, 0), (w * 0.49, h), (w * 0.46, h)], fill=pal.accent, layer="03_Accents")

    render_text_or_bars(doc, "FLASH SALE", g.col_x(0), h * 0.28, 22, pal.accent, ctx.text_mode, align="left")
    render_text_or_bars(doc, "UP TO 50%", g.col_x(0), h * 0.44, 52, pal.bg, ctx.text_mode, align="left")
    render_paragraph_bars(doc, g.col_x(0), h * 0.54, g.span_w(4), 2, 20, 6, preblend_hex(pal.bg, pal.primary, 0.72))
    _cta_button(ctx, g.col_x(0), h * 0.68, 230, 58, "CLAIM OFFER", pal.accent, pal.ink)

    add_vector_photo_placeholder(doc, g.col_x(7), g.margin_y + 24, g.span_w(5), g.content_h - 48, pal, shape="rounded")
