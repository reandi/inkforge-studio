"""Pillar 1, Category 6: Background Presentasi & Corporate Clean (12 Sub-Concepts)."""

from __future__ import annotations

import math
from typing import List

from ..core.color import adjust_lightness, preblend_hex
from ..core.scene import GradientStop, LinearGradient, Point, RadialGradient
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 1: Visual & Presentasi"
CAT = "Background Presentasi & Corporate Clean"


# 1. Pita Diagonal Korporat
@REGISTRY.register("p1_pr_01", "Pita Diagonal Korporat", PILLAR, CAT, "corporate-diagonal-ribbons")
def gen_corp_diagonal_ribbons(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    side = rng.choice(["right", "left"])
    ctx.record_structure("p1_pr_01", {"side": side, "s": ctx.seed % 727})

    if side == "right":
        doc.add_polygon([(w * 0.68, 0), (w, 0), (w, h), (w * 0.54, h)], fill=pal.surface, layer="02_Main_Artwork")
        doc.add_polygon([(w * 0.78, 0), (w, 0), (w, h), (w * 0.66, h)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * 0.75, 0), (w * 0.785, 0), (w * 0.665, h), (w * 0.63, h)], fill=pal.accent, layer="03_Accents")
    else:
        doc.add_polygon([(0, 0), (w * 0.32, 0), (w * 0.46, h), (0, h)], fill=pal.surface, layer="02_Main_Artwork")
        doc.add_polygon([(0, 0), (w * 0.22, 0), (w * 0.34, h), (0, h)], fill=pal.primary, layer="02_Main_Artwork")
        doc.add_polygon([(w * 0.215, 0), (w * 0.25, 0), (w * 0.37, h), (w * 0.335, h)], fill=pal.accent, layer="03_Accents")


# 2. Blok Trapesium Sudut
@REGISTRY.register("p1_pr_02", "Blok Trapesium Sudut", PILLAR, CAT, "corner-trapezoid-blocks")
def gen_corner_trapezoid(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    flip = rng.choice([False, True])
    ctx.record_structure("p1_pr_02", {"flip": flip, "s": ctx.seed % 719})

    # Top-right & bottom-left calm corporate wedges preserving 70%+ clean center
    doc.add_polygon([(w * 0.66, 0), (w, 0), (w, h * 0.36), (w * 0.80, h * 0.28)], fill=pal.primary, layer="02_Main_Artwork")
    doc.add_polygon([(w * 0.76, 0), (w, 0), (w, h * 0.22)], fill=pal.accent, layer="03_Accents")
    doc.add_polygon([(0, h * 0.72), (w * 0.28, h * 0.86), (w * 0.20, h), (0, h)], fill=pal.secondary, layer="02_Main_Artwork")
    doc.add_polygon([(0, h * 0.84), (w * 0.14, h), (0, h)], fill=pal.primary, layer="03_Accents")


# 3. Gelombang Tepi Bawah Tenang
@REGISTRY.register("p1_pr_03", "Gelombang Tepi Bawah Tenang", PILLAR, CAT, "calm-bottom-edge-waves")
def gen_bottom_waves(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ph = rng.uniform(0, math.pi)
    ctx.record_structure("p1_pr_03", {"ph": ph, "s": ctx.seed % 709})

    for idx, (y_frac, amp_f, col) in enumerate((
        (0.79, 0.055, preblend_hex(pal.secondary, pal.bg, 0.45)),
        (0.84, 0.045, pal.primary),
        (0.90, 0.035, pal.accent),
    )):
        pts: List[Point] = [(0.0, h)]
        for s in range(41):
            u = s / 40.0
            y = h * y_frac + h * amp_f * math.sin(u * math.tau * 1.15 + ph + idx * 0.9)
            pts.append((u * w, y))
        pts.append((w, h))
        doc.add_polygon(pts, fill=col, layer="02_Main_Artwork")


# 4. Lengkungan Sisi Kanan / Kiri
@REGISTRY.register("p1_pr_04", "Lengkungan Sisi Kanan & Kiri", PILLAR, CAT, "side-arch-presentation-curves")
def gen_side_arch_curves(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    side = rng.choice(["right", "left"])
    ctx.record_structure("p1_pr_04", {"side": side, "s": ctx.seed % 701})

    cx = w * (1.06 if side == "right" else -0.06)
    cy = h * 0.5
    doc.add_circle(cx, cy, min(w, h) * 0.72, fill=pal.surface, layer="02_Main_Artwork")
    doc.add_circle(cx, cy, min(w, h) * 0.58, fill=pal.primary, layer="02_Main_Artwork")
    doc.add_circle(cx, cy, min(w, h) * 0.46, fill=None, stroke=pal.accent, stroke_width=4.0, layer="03_Accents")


# 5. Kartu Glass Korporat (Pre-blended solid clean cards)
@REGISTRY.register("p1_pr_05", "Kartu Glass Korporat", PILLAR, CAT, "corporate-solid-glass-cards")
def gen_corp_glass_cards(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    bg_g = LinearGradient(doc.next_gradient_id("cbg"), 0, 0, w, h, (
        GradientStop(0.0, pal.bg), GradientStop(1.0, pal.surface),
    ))
    doc.add_background(bg_g)
    ctx.record_structure("p1_pr_05", {"s": ctx.seed % 691})

    # Subtle ambient geometric anchor orbs in corners
    doc.add_circle(w * 0.88, h * 0.16, min(w, h) * 0.24, fill=preblend_hex(pal.primary, pal.bg, 0.32), layer="02_Main_Artwork")
    doc.add_circle(w * 0.12, h * 0.86, min(w, h) * 0.20, fill=preblend_hex(pal.accent, pal.bg, 0.28), layer="02_Main_Artwork")
    # Main crisp pre-blended elevated card covering 74% reading area
    px, py = w * 0.08, h * 0.10
    cw, ch = w * 0.84, h * 0.80
    doc.add_rect(px + 8, py + 10, cw, ch, fill=preblend_hex(pal.ink, pal.bg, 0.12), rx=18.0, layer="02_Main_Artwork", role="shadow")
    doc.add_rect(px, py, cw, ch, fill=preblend_hex(pal.surface, pal.bg, 0.78), stroke=preblend_hex(pal.primary, pal.bg, 0.35), stroke_width=1.8, rx=18.0, layer="02_Main_Artwork")
    doc.add_rect(px + 32, py + 28, 72.0, 6.0, fill=pal.accent, rx=3.0, layer="03_Accents")


# 6. Bingkai Tipis Profesional
@REGISTRY.register("p1_pr_06", "Bingkai Tipis Profesional", PILLAR, CAT, "professional-thin-frame")
def gen_prof_thin_frame(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    pad = min(w, h) * rng.uniform(0.05, 0.075)
    ctx.record_structure("p1_pr_06", {"pad": pad / min(w, h), "s": ctx.seed % 683})

    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=preblend_hex(pal.ink, pal.bg, 0.45), stroke_width=1.4, layer="02_Main_Artwork")
    # Crisp corner L-accents
    l_len = min(w, h) * 0.06
    for cx, cy, sx, sy in ((pad, pad, 1, 1), (w - pad, pad, -1, 1), (w - pad, h - pad, -1, -1), (pad, h - pad, 1, -1)):
        doc.add_polyline([(cx, cy + sy * l_len), (cx, cy), (cx + sx * l_len, cy)], stroke=pal.accent, stroke_width=4.0, layer="03_Accents")
    doc.add_rect(pad, h - pad - 8, (w - 2 * pad) * 0.25, 8.0, fill=pal.primary, layer="03_Accents")


# 7. Garis Aksen Minimalis
@REGISTRY.register("p1_pr_07", "Garis Aksen Minimalis", PILLAR, CAT, "minimalist-accent-lines")
def gen_minimal_accent_lines(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    n_lines = rng.randint(5, 9)
    ctx.record_structure("p1_pr_07", {"n": n_lines, "s": ctx.seed % 677})

    # Fine parallel architectural accent rays along right edge
    for i in range(n_lines):
        x = w * (0.76 + 0.025 * i)
        doc.add_polyline([(x, 0), (x - w * 0.08, h)], stroke=pal.accent if i == 0 else preblend_hex(pal.primary, pal.bg, 0.25 + 0.09 * i), stroke_width=3.0 if i == 0 else 1.4, layer="02_Main_Artwork")
    doc.add_rect(w * 0.06, h * 0.09, w * 0.14, 5.0, fill=pal.primary, layer="03_Accents")
    doc.add_rect(w * 0.06, h * 0.90, w * 0.88, 1.5, fill=preblend_hex(pal.ink, pal.bg, 0.22), layer="03_Accents")


# 8. Split Panel 30/70
@REGISTRY.register("p1_pr_08", "Split Panel 30/70", PILLAR, CAT, "split-panel-30-70")
def gen_split_panel(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    side = rng.choice(["left", "right"])
    ctx.record_structure("p1_pr_08", {"side": side, "s": ctx.seed % 673})

    pw = w * 0.30
    px = 0.0 if side == "left" else w - pw
    doc.add_rect(px, 0, pw, h, fill=pal.primary, layer="02_Main_Artwork")
    # Clean geometric step inside the 30% sidebar
    doc.add_polygon([(px, h * 0.65), (px + pw, h * 0.50), (px + pw, h), (px, h)], fill=adjust_lightness(pal.primary, -0.10), layer="02_Main_Artwork")
    bar_x = px + pw if side == "left" else px - 10.0
    doc.add_rect(bar_x, 0, 10.0, h, fill=pal.accent, layer="03_Accents")


# 9. Gradasi Geometris Halus
@REGISTRY.register("p1_pr_09", "Gradasi Geometris Halus", PILLAR, CAT, "smooth-geometric-gradient")
def gen_smooth_geo_gradient(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    bg_g = LinearGradient(doc.next_gradient_id("sgg"), 0, 0, w, h, (
        GradientStop(0.0, pal.bg),
        GradientStop(0.65, pal.surface),
        GradientStop(1.0, preblend_hex(pal.secondary, pal.bg, 0.28)),
    ))
    doc.add_background(bg_g)
    ctx.record_structure("p1_pr_09", {"s": ctx.seed % 661})

    # Soft faceted gradient ribbons in upper-right & lower-left corners
    g1 = LinearGradient(doc.next_gradient_id("rib1"), w * 0.6, 0, w, h * 0.45, (
        GradientStop(0.0, preblend_hex(pal.primary, pal.bg, 0.35)),
        GradientStop(1.0, pal.primary),
    ))
    doc.add_polygon([(w * 0.62, 0), (w, 0), (w, h * 0.48)], fill=g1, layer="02_Main_Artwork")
    g2 = LinearGradient(doc.next_gradient_id("rib2"), 0, h * 0.72, w * 0.32, h, (
        GradientStop(0.0, preblend_hex(pal.accent, pal.bg, 0.42)),
        GradientStop(1.0, pal.accent),
    ))
    doc.add_polygon([(0, h * 0.70), (w * 0.34, h), (0, h)], fill=g2, layer="02_Main_Artwork")


# 10. Grid Titik Sudut
@REGISTRY.register("p1_pr_10", "Grid Titik Sudut", PILLAR, CAT, "corner-dot-grid-corporate")
def gen_corner_dot_grid(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    cols = rng.randint(6, 9)
    rows = rng.randint(5, 8)
    ctx.record_structure("p1_pr_10", {"cols": cols, "rows": rows, "s": ctx.seed % 659})

    step = 22.0
    # Top-right dot matrix + bottom-left dot matrix
    dot_c = preblend_hex(pal.primary, pal.bg, 0.52)
    for r in range(rows):
        for c in range(cols):
            doc.add_circle(w - 48 - c * step, 48 + r * step, 3.6, fill=dot_c, layer="02_Main_Artwork")
            doc.add_circle(48 + c * step, h - 48 - r * step, 3.6, fill=preblend_hex(pal.accent, pal.bg, 0.58), layer="02_Main_Artwork")
    doc.add_rect(0, 0, w, 12.0, fill=pal.primary, layer="03_Accents")
    doc.add_rect(0, 0, w * 0.28, 12.0, fill=pal.accent, layer="03_Accents")


# 11. Pita Lipat Sudut
@REGISTRY.register("p1_pr_11", "Pita Lipat Sudut", PILLAR, CAT, "folded-corner-ribbon")
def gen_folded_corner_ribbon(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ctx.record_structure("p1_pr_11", {"s": ctx.seed % 653})

    # Crisp folded origami corner ribbon at top-right & subtle footer bar
    s1 = min(w, h) * 0.34
    s2 = min(w, h) * 0.22
    doc.add_polygon([(w - s1, 0), (w, 0), (w, s1)], fill=pal.surface, layer="02_Main_Artwork")
    doc.add_polygon([(w - s1, 0), (w - s2, 0), (w, s2), (w, s1)], fill=pal.primary, layer="02_Main_Artwork")
    doc.add_polygon([(w - s2, 0), (w, 0), (w, s2)], fill=pal.accent, layer="03_Accents")
    # Fold shadow triangle
    doc.add_polygon([(w - s1, 0), (w - s1 + 26, 26), (w - s2, 0)], fill=adjust_lightness(pal.primary, -0.22), layer="03_Accents")
    doc.add_rect(w * 0.06, h - 28, w * 0.88, 4.0, fill=preblend_hex(pal.primary, pal.bg, 0.35), layer="03_Accents")


# 12. Bingkai Presentasi Mewah
@REGISTRY.register("p1_pr_12", "Bingkai Presentasi Mewah", PILLAR, CAT, "luxury-presentation-frame")
def gen_luxury_pres_frame(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    ctx.record_structure("p1_pr_12", {"s": ctx.seed % 647})

    pad = min(w, h) * 0.055
    # Outer metallic border + inner chamfered inset
    doc.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, fill=None, stroke=pal.accent, stroke_width=2.4, layer="02_Main_Artwork")
    p2 = pad + 12.0
    cut = 28.0
    chamfer = [
        (p2 + cut, p2), (w - p2 - cut, p2), (w - p2, p2 + cut), (w - p2, h - p2 - cut),
        (w - p2 - cut, h - p2), (p2 + cut, h - p2), (p2, h - p2 - cut), (p2, p2 + cut),
    ]
    doc.add_polygon(chamfer, fill=None, stroke=preblend_hex(pal.primary, pal.accent, 0.5), stroke_width=1.4, layer="02_Main_Artwork")
    # Corner diamond jewels
    for cx, cy in ((pad, pad), (w - pad, pad), (w - pad, h - pad), (pad, h - pad)):
        doc.add_polygon([(cx, cy - 10), (cx + 10, cy), (cx, cy + 10), (cx - 10, cy)], fill=pal.accent, stroke=pal.bg, stroke_width=1.4, layer="03_Accents")
