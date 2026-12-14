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

    flip = rng.choice([False, True])
    ph_shape = rng.choice(["rounded", "arch", "circle", "diagonal"])
    band_pos = rng.choice(["top", "bottom", "left_strip", "none"])
    ctx.record_structure("p2_mk_01", {"tm": ctx.text_mode, "flip": flip, "sh": ph_shape, "bp": band_pos, "s": ctx.seed % 467})

    if band_pos == "top":
        doc.add_rect(0, 0, w, h * 0.10, fill=pal.primary, layer="01_Background")
    elif band_pos == "bottom":
        doc.add_rect(0, h * 0.90, w, h * 0.10, fill=pal.primary, layer="01_Background")
    elif band_pos == "left_strip":
        doc.add_rect(0 if not flip else w * 0.94, 0, w * 0.06, h, fill=pal.primary, layer="01_Background")

    tx = g.col_x(0) if not flip else g.col_x(6)
    px = g.col_x(6) if not flip else g.col_x(0)
    doc.add_rect(tx, g.margin_y, g.span_w(3), 12, fill=pal.accent, layer="03_Accents")
    render_text_or_bars(doc, "DESIGN", tx, g.margin_y + 72, 56, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "SUMMIT 2026", tx, g.margin_y + 132, 34, pal.primary, ctx.text_mode, align="left")
    render_paragraph_bars(doc, tx, g.margin_y + 188, g.span_w(5), 4, 22, 7, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, tx, h - g.margin_y - 64, 220, 56, "REGISTER NOW", pal.primary, pal.bg)

    add_vector_photo_placeholder(doc, px, g.margin_y, g.span_w(6), g.content_h, pal, shape=ph_shape)
    badge_x = px - 18 if not flip else px + g.span_w(4)
    doc.add_polygon([(badge_x, g.margin_y + 36), (badge_x + g.span_w(2), g.margin_y + 36), (badge_x + g.span_w(2) - 18, g.margin_y + 84), (badge_x, g.margin_y + 84)], fill=pal.accent, layer="03_Accents")


# 2. Flyer Korporat Diagonal
@REGISTRY.register("p2_mk_02", "Flyer Korporat Diagonal", PILLAR, CAT, "flyer-corporate-diagonal", supports_text_mode=True)
def gen_flyer_corporate(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    flip = rng.choice([False, True])
    split_top = rng.uniform(0.48, 0.62)
    split_bot = rng.uniform(0.36, 0.52)
    ph_shape = rng.choice(["diagonal", "rounded", "circle"])
    ctx.record_structure("p2_mk_02", {"tm": ctx.text_mode, "flip": flip, "st": round(split_top, 2), "sh": ph_shape, "s": ctx.seed % 463})

    if not flip:
        doc.add_polygon([(0, 0), (w * split_top, 0), (w * split_bot, h), (0, h)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * (split_top - 0.02), 0), (w * (split_top + 0.025), 0), (w * (split_bot + 0.025), h), (w * (split_bot - 0.02), h)], fill=pal.accent, layer="03_Accents")
        tx, px = g.col_x(0), g.col_x(6)
    else:
        doc.add_polygon([(w, 0), (w * (1 - split_top), 0), (w * (1 - split_bot), h), (w, h)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * (1 - split_top + 0.02), 0), (w * (1 - split_top - 0.025), 0), (w * (1 - split_bot - 0.025), h), (w * (1 - split_bot + 0.02), h)], fill=pal.accent, layer="03_Accents")
        tx, px = g.col_x(7), g.col_x(0)

    render_text_or_bars(doc, "BUSINESS", tx, h * 0.28, 46, pal.bg, ctx.text_mode, align="left")
    render_text_or_bars(doc, "GROWTH PLAN", tx, h * 0.37, 30, pal.accent, ctx.text_mode, align="left")
    render_paragraph_bars(doc, tx, h * 0.46, g.span_w(4), 4, 22, 6, preblend_hex(pal.bg, pal.primary, 0.72))
    _cta_button(ctx, tx, h * 0.72, 224, 54, "LEARN MORE", pal.accent, pal.ink)
    add_vector_photo_placeholder(doc, px, g.margin_y + 24, g.span_w(6), g.content_h - 48, pal, shape=ph_shape)


# 3. Web Hero Banner Lebar
@REGISTRY.register("p2_mk_03", "Web Hero Banner Lebar", PILLAR, CAT, "web-hero-banner-wide", supports_text_mode=True)
def gen_web_hero_banner(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    flip = rng.choice([False, True])
    ph_shape = rng.choice(["circle", "arch", "rounded", "diagonal"])
    bg_block = rng.choice(["top_bar", "side_arc", "corner_panel", "bottom_bar"])
    ctx.record_structure("p2_mk_03", {"tm": ctx.text_mode, "flip": flip, "sh": ph_shape, "bb": bg_block, "s": ctx.seed % 461})

    if bg_block == "top_bar":
        doc.add_rect(0, 0, w, 16, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(0, 0, w * 0.35, 16, fill=pal.accent, layer="03_Accents")
    elif bg_block == "bottom_bar":
        doc.add_rect(0, h - 18, w, 18, fill=pal.primary, layer="02_Main_Artwork")
        doc.add_rect(w * 0.65, h - 18, w * 0.35, 18, fill=pal.accent, layer="03_Accents")
    elif bg_block == "side_arc":
        doc.add_circle(w * (0.95 if not flip else 0.05), h * 0.5, min(w, h) * 0.55, fill=pal.surface, layer="01_Background")
    else:
        doc.add_polygon([(w * 0.68, 0), (w, 0), (w, h), (w * 0.52, h)] if not flip else [(0, 0), (w * 0.32, 0), (w * 0.48, h), (0, h)], fill=pal.surface, layer="01_Background")

    tx = g.col_x(0) if not flip else g.col_x(6)
    px = g.col_x(6) if not flip else g.col_x(0)

    doc.add_rect(tx, h * 0.20, 148, 30, fill=preblend_hex(pal.accent, pal.bg, 0.28), rx=15.0, layer="03_Accents")
    render_text_or_bars(doc, "NEW PLATFORM", tx + 74, h * 0.20 + 15, 13, pal.ink, ctx.text_mode, align="center")
    render_text_or_bars(doc, "BUILD FASTER", tx, h * 0.36, 52, pal.ink, ctx.text_mode, align="left")
    render_paragraph_bars(doc, tx, h * 0.46, g.span_w(5), 3, 22, 7, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, tx, h * 0.66, 210, 56, "GET STARTED", pal.primary, pal.bg)
    _cta_button(ctx, tx + 230, h * 0.66, 175, 56, "DEMO", pal.surface, pal.ink)

    add_vector_photo_placeholder(doc, px, g.margin_y + 16, g.span_w(6), g.content_h - 32, pal, shape=ph_shape)


# 4. Social Media Feed 1:1 Promo
@REGISTRY.register("p2_mk_04", "Social Media Feed 1:1 Promo", PILLAR, CAT, "social-media-feed-promo", supports_text_mode=True)
def gen_social_feed(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    flip = rng.choice([False, True])
    ph_shape = rng.choice(["arch", "circle", "rounded", "diagonal"])
    badge_corner = rng.choice(["tr", "br", "tl", "bl"])
    ctx.record_structure("p2_mk_04", {"tm": ctx.text_mode, "flip": flip, "sh": ph_shape, "bc": badge_corner, "s": ctx.seed % 457})

    doc.add_rect(g.margin_x, g.margin_y, g.content_w, g.content_h, fill=pal.surface, rx=20.0, layer="01_Background")
    if flip:
        doc.add_rect(g.margin_x, g.margin_y, g.content_w * 0.48, g.content_h, fill=pal.primary, rx=20.0, layer="01_Background")
    px = g.col_x(6) if not flip else g.col_x(1)
    tx = g.col_x(0) + 28 if not flip else g.col_x(7)
    add_vector_photo_placeholder(doc, px, g.margin_y + 40, g.span_w(5), g.content_h - 80, pal, shape=ph_shape)

    bx = g.col_x(10) + g.col_w * 0.4 if badge_corner in ("tr", "br") else g.col_x(1)
    by = g.margin_y + 92 if badge_corner in ("tr", "tl") else h - g.margin_y - 92
    doc.add_circle(bx, by, 56, fill=pal.accent, stroke=pal.bg, stroke_width=4.0, layer="03_Accents")
    render_text_or_bars(doc, "30% OFF", bx, by, 18, pal.ink, ctx.text_mode, align="center")

    render_text_or_bars(doc, "SEASONAL", tx, h * 0.30, 40, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "COLLECTION", tx, h * 0.39, 32, pal.primary, ctx.text_mode, align="left")
    render_paragraph_bars(doc, tx, h * 0.49, g.span_w(4), 3, 22, 6, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, tx, h * 0.68, 210, 56, "SHOP NOW", pal.primary, pal.bg)


# 5. Social Media Story 9:16
@REGISTRY.register("p2_mk_05", "Social Media Story 9:16", PILLAR, CAT, "social-media-story-vertical", supports_text_mode=True)
def gen_social_story(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    top_photo = rng.choice([True, False])
    ph_shape = rng.choice(["arch", "circle", "rounded", "diagonal"])
    split_h = rng.uniform(0.46, 0.60)
    ctx.record_structure("p2_mk_05", {"tm": ctx.text_mode, "tp": top_photo, "sh": ph_shape, "sp": round(split_h, 2), "s": ctx.seed % 449})

    ph_w = min(g.content_w * 0.78, h * 0.44)
    ph_h = h * 0.44
    if top_photo:
        doc.add_rect(0, 0, w, h * split_h, fill=pal.primary, layer="01_Background")
        add_vector_photo_placeholder(doc, (w - ph_w) * 0.5, g.margin_y + 16, ph_w, ph_h, pal, shape=ph_shape)
        render_text_or_bars(doc, "NEW ARRIVAL", w * 0.5, h * 0.67, 36, pal.ink, ctx.text_mode, align="center")
        render_paragraph_bars(doc, w * 0.22, h * 0.74, w * 0.56, 2, 20, 6, preblend_hex(pal.ink, pal.bg, 0.42), align="center")
        _cta_button(ctx, w * 0.5 - 120, h * 0.84, 240, 54, "SWIPE UP", pal.accent, pal.ink)
    else:
        doc.add_rect(0, h * (1 - split_h), w, h * split_h, fill=pal.primary, layer="01_Background")
        render_text_or_bars(doc, "NEW ARRIVAL", w * 0.5, h * 0.16, 36, pal.ink, ctx.text_mode, align="center")
        render_paragraph_bars(doc, w * 0.22, h * 0.23, w * 0.56, 2, 20, 6, preblend_hex(pal.ink, pal.bg, 0.42), align="center")
        _cta_button(ctx, w * 0.5 - 120, h * 0.32, 240, 52, "SWIPE UP", pal.accent, pal.ink)
        add_vector_photo_placeholder(doc, (w - ph_w) * 0.5, h * 0.48, ph_w, ph_h, pal, shape=ph_shape)


# 6. Poster Event Geometris
@REGISTRY.register("p2_mk_06", "Poster Event Geometris", PILLAR, CAT, "geometric-event-poster", supports_text_mode=True)
def gen_event_poster(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    flip = rng.choice([False, True])
    ph_shape = rng.choice(["circle", "arch", "rounded", "diagonal"])
    geo_style = rng.choice(["blocks", "stripes", "triangles"])
    ctx.record_structure("p2_mk_06", {"tm": ctx.text_mode, "flip": flip, "sh": ph_shape, "gs": geo_style, "s": ctx.seed % 443})

    if geo_style == "blocks":
        if not flip:
            doc.add_polygon([(0, 0), (w * 0.40, 0), (w * 0.26, h * 0.34), (0, h * 0.34)], fill=pal.accent, layer="02_Main_Artwork")
            doc.add_rect(w * 0.72, h * 0.68, w * 0.28, h * 0.32, fill=pal.primary, layer="02_Main_Artwork")
        else:
            doc.add_polygon([(w, 0), (w * 0.60, 0), (w * 0.74, h * 0.34), (w, h * 0.34)], fill=pal.accent, layer="02_Main_Artwork")
            doc.add_rect(0, h * 0.68, w * 0.28, h * 0.32, fill=pal.primary, layer="02_Main_Artwork")
    elif geo_style == "stripes":
        for k in range(3):
            doc.add_rect(0, h * (0.04 + k * 0.06), w * 0.42, h * 0.032, fill=pal.accent if k % 2 == 0 else pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * 0.55, h), (w, h * 0.55), (w, h)], fill=pal.primary, layer="02_Main_Artwork")
    else:
        doc.add_polygon([(0, 0), (w * 0.52, 0), (0, h * 0.52)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w, h), (w * 0.48, h), (w, h * 0.48)], fill=pal.accent, layer="02_Main_Artwork")

    px = g.col_x(5) if not flip else g.col_x(0)
    tx = g.col_x(0) if not flip else g.col_x(7)
    add_vector_photo_placeholder(doc, px, g.margin_y + 24, g.span_w(6), g.content_h * 0.68, pal, shape=ph_shape)

    render_text_or_bars(doc, "ANNUAL", tx, h * 0.44, 46, pal.ink, ctx.text_mode, align="left")
    render_text_or_bars(doc, "CONFERENCE", tx, h * 0.54, 34, pal.primary, ctx.text_mode, align="left")
    render_paragraph_bars(doc, tx, h * 0.62, g.span_w(4), 3, 20, 6, preblend_hex(pal.ink, pal.bg, 0.42))
    _cta_button(ctx, tx, h * 0.78, 220, 54, "BOOK TICKET", pal.primary, pal.bg)


# 7. Brosur Cover Modern
@REGISTRY.register("p2_mk_07", "Brosur Cover Modern", PILLAR, CAT, "modern-brochure-cover", supports_text_mode=True)
def gen_brochure_cover(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)

    layout = rng.choice(["top_hero", "bottom_hero", "left_hero", "right_hero"])
    ph_shape = rng.choice(["rounded", "diagonal", "arch"])
    ctx.record_structure("p2_mk_07", {"tm": ctx.text_mode, "lay": layout, "sh": ph_shape, "s": ctx.seed % 439})

    if layout == "top_hero":
        add_vector_photo_placeholder(doc, g.col_x(0), g.margin_y, g.content_w, g.content_h * 0.56, pal, shape=ph_shape)
        doc.add_rect(g.col_x(0), g.margin_y + g.content_h * 0.52, g.span_w(4), 48, fill=pal.accent, rx=6.0, layer="03_Accents")
        render_text_or_bars(doc, "ANNUAL REPORT", g.col_x(0) + 20, g.margin_y + g.content_h * 0.52 + 24, 18, pal.ink, ctx.text_mode, align="left")
        by = g.margin_y + g.content_h * 0.66
        render_text_or_bars(doc, "COMPANY PROFILE", g.col_x(0), by + 20, 36, pal.ink, ctx.text_mode, align="left")
        render_paragraph_bars(doc, g.col_x(0), by + 62, g.span_w(7), 3, 20, 6, preblend_hex(pal.ink, pal.bg, 0.42))
        _cta_button(ctx, g.col_x(9), by + 56, g.span_w(3), 56, "EXPLORE", pal.primary, pal.bg)
    elif layout == "bottom_hero":
        doc.add_rect(0, 0, w, h * 0.38, fill=pal.primary, layer="02_Main_Artwork")
        render_text_or_bars(doc, "ANNUAL REPORT", g.col_x(0), h * 0.14, 20, pal.accent, ctx.text_mode, align="left")
        render_text_or_bars(doc, "COMPANY PROFILE", g.col_x(0), h * 0.24, 42, pal.bg, ctx.text_mode, align="left")
        _cta_button(ctx, g.col_x(9), h * 0.16, g.span_w(3), 54, "EXPLORE", pal.accent, pal.ink)
        add_vector_photo_placeholder(doc, g.col_x(0), h * 0.42, g.content_w, h * 0.50, pal, shape=ph_shape)
    elif layout == "left_hero":
        add_vector_photo_placeholder(doc, g.col_x(0), g.margin_y, g.span_w(6), g.content_h, pal, shape=ph_shape)
        doc.add_rect(g.col_x(6), g.margin_y, g.span_w(6), 14, fill=pal.accent, layer="03_Accents")
        render_text_or_bars(doc, "ANNUAL REPORT", g.col_x(6), h * 0.28, 20, pal.primary, ctx.text_mode, align="left")
        render_text_or_bars(doc, "PROFILE 2026", g.col_x(6), h * 0.40, 40, pal.ink, ctx.text_mode, align="left")
        render_paragraph_bars(doc, g.col_x(6), h * 0.50, g.span_w(5), 4, 22, 6, preblend_hex(pal.ink, pal.bg, 0.42))
        _cta_button(ctx, g.col_x(6), h * 0.76, 220, 56, "EXPLORE", pal.primary, pal.bg)
    else:
        add_vector_photo_placeholder(doc, g.col_x(6), g.margin_y, g.span_w(6), g.content_h, pal, shape=ph_shape)
        doc.add_rect(g.col_x(0), g.margin_y, g.span_w(5), 14, fill=pal.accent, layer="03_Accents")
        render_text_or_bars(doc, "ANNUAL REPORT", g.col_x(0), h * 0.28, 20, pal.primary, ctx.text_mode, align="left")
        render_text_or_bars(doc, "PROFILE 2026", g.col_x(0), h * 0.40, 40, pal.ink, ctx.text_mode, align="left")
        render_paragraph_bars(doc, g.col_x(0), h * 0.50, g.span_w(5), 4, 22, 6, preblend_hex(pal.ink, pal.bg, 0.42))
        _cta_button(ctx, g.col_x(0), h * 0.76, 220, 56, "EXPLORE", pal.primary, pal.bg)


# 8. Banner Diskon / CTA
@REGISTRY.register("p2_mk_08", "Banner Diskon & CTA", PILLAR, CAT, "discount-cta-promo-banner", supports_text_mode=True)
def gen_discount_cta_banner(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.primary)
    g = Grid12.for_canvas(w, h)

    flip = rng.choice([False, True])
    ph_shape = rng.choice(["rounded", "circle", "arch", "diagonal"])
    cut_top = rng.uniform(0.46, 0.60)
    cut_bot = rng.uniform(0.40, 0.56)
    ctx.record_structure("p2_mk_08", {"tm": ctx.text_mode, "flip": flip, "sh": ph_shape, "ct": round(cut_top, 2), "s": ctx.seed % 433})

    if not flip:
        doc.add_polygon([(w * cut_top, 0), (w, 0), (w, h), (w * cut_bot, h)], fill=pal.bg, layer="02_Main_Artwork")
        doc.add_polygon([(w * (cut_top - 0.02), 0), (w * (cut_top + 0.015), 0), (w * (cut_bot + 0.015), h), (w * (cut_bot - 0.02), h)], fill=pal.accent, layer="03_Accents")
        tx, px = g.col_x(0), g.col_x(7)
    else:
        doc.add_polygon([(0, 0), (w * (1 - cut_top), 0), (w * (1 - cut_bot), h), (0, h)], fill=pal.bg, layer="02_Main_Artwork")
        doc.add_polygon([(w * (1 - cut_top - 0.015), 0), (w * (1 - cut_top + 0.02), 0), (w * (1 - cut_bot + 0.02), h), (w * (1 - cut_bot - 0.015), h)], fill=pal.accent, layer="03_Accents")
        tx, px = g.col_x(6), g.col_x(0)

    render_text_or_bars(doc, "FLASH SALE", tx, h * 0.28, 22, pal.accent, ctx.text_mode, align="left")
    render_text_or_bars(doc, "UP TO 50%", tx, h * 0.44, 52, pal.bg, ctx.text_mode, align="left")
    render_paragraph_bars(doc, tx, h * 0.54, g.span_w(4), 2, 20, 6, preblend_hex(pal.bg, pal.primary, 0.72))
    _cta_button(ctx, tx, h * 0.68, 230, 58, "CLAIM OFFER", pal.accent, pal.ink)

    add_vector_photo_placeholder(doc, px, g.margin_y + 24, g.span_w(5), g.content_h - 48, pal, shape=ph_shape)
