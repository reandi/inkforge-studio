"""Pillar 2, Category 1: Infografis (10 Sub-Concepts on strict 12-Column Grid + 8pt/16pt spacing)."""

from __future__ import annotations

import math
from typing import List

from ..core.art_director import Grid12
from ..core.color import adjust_lightness, preblend_hex
from ..core.geometry import regular_polygon_points
from ..core.scene import Point
from ..core.text_outline import render_paragraph_bars, render_text_or_bars
from .base import GenerationContext, REGISTRY

PILLAR = "Pilar 2: Template"
CAT = "Infografis"


def _step_colors(pal, n: int) -> List[str]:
    base = [pal.primary, pal.secondary, pal.accent, adjust_lightness(pal.primary, 0.12), adjust_lightness(pal.secondary, -0.10), adjust_lightness(pal.accent, -0.12)]
    return [base[i % len(base)] for i in range(n)]


# 1. Timeline Horizontal
@REGISTRY.register("p2_in_01", "Infografis Timeline Horizontal", PILLAR, CAT, "infographic-horizontal-timeline", supports_text_mode=True)
def gen_infog_h_timeline(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    n_steps = rng.choice([4, 5, 6])
    ctx.record_structure("p2_in_01", {"steps": n_steps, "tm": ctx.text_mode, "s": ctx.seed % 643})

    # Header block
    render_text_or_bars(doc, "TIMELINE OVERVIEW", g.col_x(0), g.margin_y + 24, 34, pal.ink, ctx.text_mode, align="left")
    doc.add_rect(g.col_x(0), g.margin_y + 48, 96, 6, fill=pal.accent, layer="03_Accents")

    cy = g.snap(h * 0.54)
    x0, x1 = g.col_x(0) + 40, g.col_x(11) + g.col_w - 40
    doc.add_rect(x0, cy - 4, x1 - x0, 8, fill=preblend_hex(pal.ink, pal.bg, 0.25), rx=4.0, layer="02_Main_Artwork")
    cols = _step_colors(pal, n_steps)

    for i in range(n_steps):
        t = i / max(1, n_steps - 1)
        nx = x0 + (x1 - x0) * t
        above = (i % 2 == 0)
        card_w = min(220.0, (x1 - x0) / n_steps * 1.15)
        card_h = g.snap(h * 0.22)
        cy_card = cy - card_h - 48 if above else cy + 48
        # Connector stem
        doc.add_polyline([(nx, cy), (nx, cy - 48 if above else cy + 48)], stroke=cols[i], stroke_width=3.0, layer="02_Main_Artwork")
        # Milestone card
        doc.add_rect(nx - card_w * 0.5, cy_card, card_w, card_h, fill=pal.surface, stroke=cols[i], stroke_width=2.0, rx=10.0, layer="02_Main_Artwork")
        doc.add_rect(nx - card_w * 0.5, cy_card, card_w, 10.0, fill=cols[i], rx=4.0, layer="03_Accents")
        render_text_or_bars(doc, f"STEP 0{i+1}", nx, cy_card + 34, 18, pal.ink, ctx.text_mode, align="center", max_width=card_w - 24)
        render_paragraph_bars(doc, nx - card_w * 0.38, cy_card + 56, card_w * 0.76, 3, 16, 6, preblend_hex(pal.ink, pal.bg, 0.4), align="center")
        # Node circle
        doc.add_circle(nx, cy, 22.0, fill=cols[i], stroke=pal.bg, stroke_width=4.0, layer="03_Accents")
        render_text_or_bars(doc, f"0{i+1}", nx, cy, 16, pal.bg, ctx.text_mode, align="center")


# 2. Timeline Vertikal Zigzag
@REGISTRY.register("p2_in_02", "Infografis Timeline Vertikal Zigzag", PILLAR, CAT, "infographic-vertical-zigzag", supports_text_mode=True)
def gen_infog_v_zigzag(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    n_steps = rng.choice([4, 5])
    ctx.record_structure("p2_in_02", {"steps": n_steps, "tm": ctx.text_mode, "s": ctx.seed % 641})

    cx = w * 0.5
    render_text_or_bars(doc, "MILESTONE ROADMAP", cx, g.margin_y + 20, 32, pal.ink, ctx.text_mode, align="center")
    top_y = g.snap(g.margin_y + 88)
    bot_y = g.snap(h - g.margin_y - 32)
    doc.add_rect(cx - 4, top_y, 8, bot_y - top_y, fill=preblend_hex(pal.ink, pal.bg, 0.25), rx=4.0, layer="02_Main_Artwork")
    cols = _step_colors(pal, n_steps)
    row_h = (bot_y - top_y) / n_steps

    for i in range(n_steps):
        ny = top_y + (i + 0.5) * row_h
        left_side = (i % 2 == 0)
        cw = g.span_w(5)
        ch = max(72.0, row_h * 0.72)
        bx = g.col_x(0) if left_side else g.col_x(7)
        doc.add_polyline([(cx, ny), (bx + cw if left_side else bx, ny)], stroke=cols[i], stroke_width=3.0, layer="02_Main_Artwork")
        doc.add_rect(bx, ny - ch * 0.5, cw, ch, fill=pal.surface, stroke=cols[i], stroke_width=2.0, rx=10.0, layer="02_Main_Artwork")
        doc.add_rect(bx if left_side else bx + cw - 10, ny - ch * 0.5, 10, ch, fill=cols[i], layer="03_Accents")
        render_text_or_bars(doc, f"PHASE 0{i+1}", bx + 28, ny - ch * 0.18, 18, pal.ink, ctx.text_mode, align="left", max_width=cw - 56)
        render_paragraph_bars(doc, bx + 28, ny + 6, cw - 56, 2, 16, 6, preblend_hex(pal.ink, pal.bg, 0.42))
        doc.add_circle(cx, ny, 22.0, fill=cols[i], stroke=pal.bg, stroke_width=4.0, layer="03_Accents")
        render_text_or_bars(doc, f"0{i+1}", cx, ny, 16, pal.bg, ctx.text_mode, align="center")


# 3. Proses 3-6 Langkah Panah (Chevron Process Flow)
@REGISTRY.register("p2_in_03", "Infografis Proses 3-6 Langkah Panah", PILLAR, CAT, "infographic-arrow-process", supports_text_mode=True)
def gen_infog_arrow_process(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    n_steps = rng.choice([3, 4, 5, 6])
    ctx.record_structure("p2_in_03", {"steps": n_steps, "tm": ctx.text_mode, "s": ctx.seed % 631})

    render_text_or_bars(doc, "PROCESS WORKFLOW", g.col_x(0), g.margin_y + 24, 34, pal.ink, ctx.text_mode, align="left")
    cols = _step_colors(pal, n_steps)
    total_w = g.content_w
    gap = 16.0
    sw = (total_w - (n_steps - 1) * gap) / n_steps
    tip = min(32.0, sw * 0.18)
    bar_y = g.snap(h * 0.30)
    bar_h = g.snap(h * 0.16)

    for i in range(n_steps):
        x0 = g.col_x(0) + i * (sw + gap)
        x1 = x0 + sw
        ym = bar_y + bar_h * 0.5
        if i == 0:
            chev = [(x0, bar_y), (x1 - tip, bar_y), (x1, ym), (x1 - tip, bar_y + bar_h), (x0, bar_y + bar_h)]
        else:
            chev = [(x0, bar_y), (x1 - tip, bar_y), (x1, ym), (x1 - tip, bar_y + bar_h), (x0, bar_y + bar_h), (x0 + tip, ym)]
        doc.add_polygon(chev, fill=cols[i], layer="02_Main_Artwork")
        render_text_or_bars(doc, f"0{i+1}", x0 + sw * 0.5, ym, 28, pal.bg, ctx.text_mode, align="center")
        # Detail card below arrow
        cy = bar_y + bar_h + 24.0
        ch = g.snap(h * 0.34)
        doc.add_rect(x0, cy, sw, ch, fill=pal.surface, stroke=preblend_hex(pal.ink, pal.bg, 0.18), stroke_width=1.4, rx=10.0, layer="02_Main_Artwork")
        doc.add_rect(x0 + 16, cy + 16, sw - 32, 4, fill=cols[i], layer="03_Accents")
        render_text_or_bars(doc, f"STAGE {i+1}", x0 + sw * 0.5, cy + 44, 17, pal.ink, ctx.text_mode, align="center", max_width=sw - 28)
        render_paragraph_bars(doc, x0 + 20, cy + 72, sw - 40, 4, 18, 6, preblend_hex(pal.ink, pal.bg, 0.42), align="center")


# 4. Diagram Siklus Melingkar
@REGISTRY.register("p2_in_04", "Infografis Diagram Siklus Melingkar", PILLAR, CAT, "infographic-circular-cycle", supports_text_mode=True)
def gen_infog_cycle(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    n_seg = rng.choice([4, 5, 6])
    ctx.record_structure("p2_in_04", {"seg": n_seg, "tm": ctx.text_mode, "s": ctx.seed % 619})

    render_text_or_bars(doc, "CYCLE DIAGRAM", g.col_x(0), g.margin_y + 24, 32, pal.ink, ctx.text_mode, align="left")
    cx, cy = w * 0.5, h * 0.54
    R_out = min(w, h) * 0.32
    R_in = R_out * 0.54
    cols = _step_colors(pal, n_seg)

    gap_a = 0.08
    for i in range(n_seg):
        a0 = -math.pi / 2 + math.tau * i / n_seg + gap_a * 0.5
        a1 = -math.pi / 2 + math.tau * (i + 1) / n_seg - gap_a * 0.5
        pts: List[Point] = []
        steps = 18
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            pts.append((cx + R_out * math.cos(a), cy + R_out * math.sin(a)))
        for s in range(steps, -1, -1):
            a = a0 + (a1 - a0) * s / steps
            pts.append((cx + R_in * math.cos(a), cy + R_in * math.sin(a)))
        doc.add_polygon(pts, fill=cols[i], layer="02_Main_Artwork")
        am = 0.5 * (a0 + a1)
        rm = 0.5 * (R_out + R_in)
        render_text_or_bars(doc, f"0{i+1}", cx + rm * math.cos(am), cy + rm * math.sin(am), 22, pal.bg, ctx.text_mode, align="center")
        # Outer callout box
        ox = cx + (R_out + 72) * math.cos(am)
        oy = cy + (R_out + 52) * math.sin(am)
        doc.add_polyline([(cx + R_out * math.cos(am), cy + R_out * math.sin(am)), (ox, oy)], stroke=cols[i], stroke_width=2.0, layer="03_Accents")
        doc.add_circle(ox, oy, 6.0, fill=cols[i], layer="03_Accents")
        align_dir = "left" if math.cos(am) >= 0 else "right"
        tx = ox + (16 if align_dir == "left" else -16)
        render_text_or_bars(doc, f"STEP 0{i+1}", tx, oy - 8, 16, pal.ink, ctx.text_mode, align=align_dir)

    doc.add_circle(cx, cy, R_in * 0.80, fill=pal.surface, stroke=pal.ink, stroke_width=2.0, layer="03_Accents")
    render_text_or_bars(doc, "CORE", cx, cy, 22, pal.ink, ctx.text_mode, align="center")


# 5. Piramida Bertingkat
@REGISTRY.register("p2_in_05", "Infografis Piramida Bertingkat", PILLAR, CAT, "infographic-layered-pyramid", supports_text_mode=True)
def gen_infog_pyramid(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    levels = rng.choice([4, 5])
    ctx.record_structure("p2_in_05", {"levels": levels, "tm": ctx.text_mode, "s": ctx.seed % 617})

    render_text_or_bars(doc, "HIERARCHY PYRAMID", g.col_x(0), g.margin_y + 24, 32, pal.ink, ctx.text_mode, align="left")
    cx = g.col_x(3) + g.col_w * 0.5
    top_y = g.snap(g.margin_y + 96)
    bot_y = g.snap(h - g.margin_y - 32)
    base_half = g.span_w(3) * 0.88
    cols = _step_colors(pal, levels)
    gap = 8.0
    lh = (bot_y - top_y - (levels - 1) * gap) / levels

    for i in range(levels):
        y0 = top_y + i * (lh + gap)
        y1 = y0 + lh
        w0 = base_half * (y0 - top_y) / (bot_y - top_y)
        w1 = base_half * (y1 - top_y) / (bot_y - top_y)
        trap = [(cx - w0, y0), (cx + w0, y0), (cx + w1, y1), (cx - w1, y1)]
        doc.add_polygon(trap, fill=cols[i], layer="02_Main_Artwork")
        # 3D right facet
        doc.add_polygon([(cx, y0), (cx + w0, y0), (cx + w1, y1), (cx, y1)], fill=adjust_lightness(cols[i], -0.10), layer="02_Main_Artwork")
        ym = 0.5 * (y0 + y1)
        render_text_or_bars(doc, f"0{i+1}", cx, ym, 20, pal.bg, ctx.text_mode, align="center")
        # Right aligned explanation panel on cols 7..11
        rx = g.col_x(7)
        rw = g.span_w(5)
        doc.add_polyline([(cx + 0.5 * (w0 + w1) + 12, ym), (rx - 12, ym)], stroke=cols[i], stroke_width=2.0, layer="03_Accents")
        doc.add_rect(rx, y0, rw, lh, fill=pal.surface, stroke=cols[i], stroke_width=1.6, rx=8.0, layer="02_Main_Artwork")
        render_text_or_bars(doc, f"LEVEL 0{i+1}", rx + 20, ym - 12, 16, pal.ink, ctx.text_mode, align="left")
        render_paragraph_bars(doc, rx + 20, ym + 6, rw - 40, 2, 14, 5, preblend_hex(pal.ink, pal.bg, 0.42))


# 6. Bagan Perbandingan 2-4 Kolom
@REGISTRY.register("p2_in_06", "Infografis Bagan Perbandingan 2-4 Kolom", PILLAR, CAT, "infographic-comparison-columns", supports_text_mode=True)
def gen_infog_comparison(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    n_cols = rng.choice([2, 3, 4])
    ctx.record_structure("p2_in_06", {"cols": n_cols, "tm": ctx.text_mode, "s": ctx.seed % 613})

    render_text_or_bars(doc, "COMPARISON MATRIX", w * 0.5, g.margin_y + 24, 34, pal.ink, ctx.text_mode, align="center")
    cols_c = _step_colors(pal, n_cols)
    span = 12 // n_cols
    top_y = g.snap(g.margin_y + 88)
    card_h = g.snap(h - top_y - g.margin_y)

    for i in range(n_cols):
        cx0 = g.col_x(i * span)
        cw = g.span_w(span)
        doc.add_rect(cx0, top_y, cw, card_h, fill=pal.surface, stroke=preblend_hex(pal.ink, pal.bg, 0.16), stroke_width=1.6, rx=14.0, layer="02_Main_Artwork")
        # Header banner
        hh = 88.0
        doc.add_rect(cx0, top_y, cw, hh, fill=cols_c[i], rx=14.0, layer="02_Main_Artwork")
        render_text_or_bars(doc, f"OPTION 0{i+1}", cx0 + cw * 0.5, top_y + hh * 0.5, 22, pal.bg, ctx.text_mode, align="center", max_width=cw - 24)
        # Checklist rows
        n_rows = 5
        row_h = (card_h - hh - 40) / n_rows
        for r in range(n_rows):
            ry = top_y + hh + 24 + r * row_h
            doc.add_circle(cx0 + 32, ry + row_h * 0.4, 10.0, fill=cols_c[i] if (r + i) % 3 != 2 else preblend_hex(pal.ink, pal.bg, 0.2), layer="03_Accents")
            render_paragraph_bars(doc, cx0 + 56, ry + row_h * 0.28, cw - 76, 2, 14, 6, preblend_hex(pal.ink, pal.bg, 0.45))


# 7. Roadmap Berkelok
@REGISTRY.register("p2_in_07", "Infografis Roadmap Berkelok", PILLAR, CAT, "infographic-winding-roadmap", supports_text_mode=True)
def gen_infog_roadmap(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    n_pins = rng.choice([5, 6])
    ctx.record_structure("p2_in_07", {"pins": n_pins, "tm": ctx.text_mode, "s": ctx.seed % 607})

    render_text_or_bars(doc, "STRATEGIC ROADMAP", g.col_x(0), g.margin_y + 24, 32, pal.ink, ctx.text_mode, align="left")
    # Winding S-curve road
    road_pts: List[Point] = []
    for s in range(61):
        u = s / 60.0
        x = g.margin_x + 48 + u * (g.content_w - 96)
        y = h * 0.56 + h * 0.19 * math.sin(u * math.tau * 1.0)
        road_pts.append((x, y))
    doc.add_polyline(road_pts, stroke=pal.ink, stroke_width=32.0, layer="02_Main_Artwork")
    doc.add_polyline(road_pts, stroke=pal.surface, stroke_width=3.0, layer="02_Main_Artwork")

    cols = _step_colors(pal, n_pins)
    for i in range(n_pins):
        idx = int(round((i / max(1, n_pins - 1)) * (len(road_pts) - 1)))
        px, py = road_pts[idx]
        above = (i % 2 == 0)
        pin_y = py - 56 if above else py + 56
        doc.add_polyline([(px, py), (px, pin_y)], stroke=cols[i], stroke_width=3.5, layer="03_Accents")
        doc.add_circle(px, pin_y, 22.0, fill=cols[i], stroke=pal.bg, stroke_width=3.5, layer="03_Accents")
        render_text_or_bars(doc, f"0{i+1}", px, pin_y, 16, pal.bg, ctx.text_mode, align="center")
        ty = pin_y - 44 if above else pin_y + 40
        render_text_or_bars(doc, f"Q{i+1} GOAL", px, ty, 15, pal.ink, ctx.text_mode, align="center")


# 8. Kartu KPI / Statistik
@REGISTRY.register("p2_in_08", "Infografis Kartu KPI & Statistik", PILLAR, CAT, "infographic-kpi-stats-cards", supports_text_mode=True)
def gen_infog_kpi_cards(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    ctx.record_structure("p2_in_08", {"tm": ctx.text_mode, "s": ctx.seed % 601})

    render_text_or_bars(doc, "EXECUTIVE KPI DASHBOARD", g.col_x(0), g.margin_y + 24, 32, pal.ink, ctx.text_mode, align="left")
    cols_c = _step_colors(pal, 4)

    # Top row: 4 KPI Metric Cards (3 grid cols each)
    top_y = g.snap(g.margin_y + 72)
    kpi_h = g.snap(h * 0.25)
    vals = ["84%", "2.4X", "96%", "12K"]
    for i in range(4):
        cx0 = g.col_x(i * 3)
        cw = g.span_w(3)
        doc.add_rect(cx0, top_y, cw, kpi_h, fill=pal.surface, stroke=preblend_hex(pal.ink, pal.bg, 0.14), stroke_width=1.4, rx=12.0, layer="02_Main_Artwork")
        doc.add_rect(cx0, top_y, 8, kpi_h, fill=cols_c[i], rx=4.0, layer="03_Accents")
        render_text_or_bars(doc, vals[i], cx0 + 28, top_y + kpi_h * 0.36, 36, cols_c[i], ctx.text_mode, align="left")
        render_paragraph_bars(doc, cx0 + 28, top_y + kpi_h * 0.62, cw - 48, 2, 16, 6, preblend_hex(pal.ink, pal.bg, 0.4))

    # Bottom left: Vector Bar Chart (7 cols)
    bot_y = top_y + kpi_h + 24.0
    bot_h = g.snap(h - bot_y - g.margin_y)
    bx, bw = g.col_x(0), g.span_w(7)
    doc.add_rect(bx, bot_y, bw, bot_h, fill=pal.surface, stroke=preblend_hex(pal.ink, pal.bg, 0.14), stroke_width=1.4, rx=12.0, layer="02_Main_Artwork")
    n_bars = 7
    bar_area_w = bw - 64
    step = bar_area_w / n_bars
    for b in range(n_bars):
        bh = (bot_h - 80) * rng.uniform(0.32, 0.92)
        doc.add_rect(bx + 32 + b * step + step * 0.18, bot_y + bot_h - 32 - bh, step * 0.64, bh, fill=cols_c[b % 4], rx=6.0, layer="03_Accents")

    # Bottom right: Donut Gauge (5 cols)
    dx, dw = g.col_x(7), g.span_w(5)
    doc.add_rect(dx, bot_y, dw, bot_h, fill=pal.surface, stroke=preblend_hex(pal.ink, pal.bg, 0.14), stroke_width=1.4, rx=12.0, layer="02_Main_Artwork")
    dcx, dcy = dx + dw * 0.5, bot_y + bot_h * 0.5
    dr = min(dw, bot_h) * 0.34
    doc.add_circle(dcx, dcy, dr, fill=None, stroke=preblend_hex(pal.ink, pal.bg, 0.14), stroke_width=24.0, layer="02_Main_Artwork")
    arc_pts = [(dcx + dr * math.cos(-math.pi / 2 + math.tau * 0.72 * s / 36), dcy + dr * math.sin(-math.pi / 2 + math.tau * 0.72 * s / 36)) for s in range(37)]
    doc.add_polyline(arc_pts, stroke=pal.accent, stroke_width=24.0, layer="03_Accents")
    render_text_or_bars(doc, "72%", dcx, dcy, 28, pal.ink, ctx.text_mode, align="center")


# 9. Corong (Funnel) Bertahap
@REGISTRY.register("p2_in_09", "Infografis Corong (Funnel) Bertahap", PILLAR, CAT, "infographic-conversion-funnel", supports_text_mode=True)
def gen_infog_funnel(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    stages = rng.choice([4, 5])
    ctx.record_structure("p2_in_09", {"stages": stages, "tm": ctx.text_mode, "s": ctx.seed % 599})

    render_text_or_bars(doc, "CONVERSION FUNNEL", g.col_x(0), g.margin_y + 24, 32, pal.ink, ctx.text_mode, align="left")
    cx = g.col_x(3) + g.col_w * 0.5
    top_y = g.snap(g.margin_y + 88)
    bot_y = g.snap(h - g.margin_y - 24)
    max_half = g.span_w(3) * 0.92
    min_half = max_half * 0.24
    cols = _step_colors(pal, stages)
    gap = 10.0
    sh = (bot_y - top_y - (stages - 1) * gap) / stages

    for i in range(stages):
        y0 = top_y + i * (sh + gap)
        y1 = y0 + sh
        t0 = i / stages
        t1 = (i + 1) / stages
        w0 = max_half - (max_half - min_half) * t0
        w1 = max_half - (max_half - min_half) * t1
        doc.add_polygon([(cx - w0, y0), (cx + w0, y0), (cx + w1, y1), (cx - w1, y1)], fill=cols[i], layer="02_Main_Artwork")
        ym = 0.5 * (y0 + y1)
        render_text_or_bars(doc, f"0{i+1}", cx, ym, 22, pal.bg, ctx.text_mode, align="center")
        rx = g.col_x(7)
        rw = g.span_w(5)
        doc.add_polyline([(cx + 0.5 * (w0 + w1) + 12, ym), (rx - 10, ym)], stroke=cols[i], stroke_width=2.2, layer="03_Accents")
        doc.add_rect(rx, y0, rw, sh, fill=pal.surface, stroke=cols[i], stroke_width=1.6, rx=8.0, layer="02_Main_Artwork")
        render_text_or_bars(doc, f"STAGE 0{i+1}", rx + 20, ym - 12, 16, pal.ink, ctx.text_mode, align="left")
        render_paragraph_bars(doc, rx + 20, ym + 6, rw - 40, 2, 14, 5, preblend_hex(pal.ink, pal.bg, 0.42))


# 10. Diagram Hub & Spoke
@REGISTRY.register("p2_in_10", "Infografis Diagram Hub & Spoke", PILLAR, CAT, "infographic-hub-and-spoke", supports_text_mode=True)
def gen_infog_hub_spoke(ctx: GenerationContext) -> None:
    doc, pal, rng = ctx.doc, ctx.palette, ctx.rng
    w, h = doc.width, doc.height
    doc.add_background(pal.bg)
    g = Grid12.for_canvas(w, h)
    n_spokes = rng.choice([6, 8])
    ctx.record_structure("p2_in_10", {"spokes": n_spokes, "tm": ctx.text_mode, "s": ctx.seed % 593})

    render_text_or_bars(doc, "ECOSYSTEM HUB", g.col_x(0), g.margin_y + 24, 32, pal.ink, ctx.text_mode, align="left")
    cx, cy = w * 0.5, h * 0.54
    hub_r = min(w, h) * 0.13
    orbit_rx = min(w * 0.34, h * 0.34)
    orbit_ry = min(w, h) * 0.31
    cols = _step_colors(pal, n_spokes)

    for i in range(n_spokes):
        a = -math.pi / 2 + math.tau * i / n_spokes
        sx = cx + orbit_rx * math.cos(a)
        sy = cy + orbit_ry * math.sin(a)
        doc.add_polyline([(cx, cy), (sx, sy)], stroke=cols[i], stroke_width=3.0, layer="02_Main_Artwork")
        doc.add_circle(sx, sy, 34.0, fill=pal.surface, stroke=cols[i], stroke_width=3.0, layer="03_Accents")
        render_text_or_bars(doc, f"0{i+1}", sx, sy, 18, pal.ink, ctx.text_mode, align="center")
        # Satellite label bar
        lx = sx + (50 if math.cos(a) >= 0 else -150)
        render_paragraph_bars(doc, lx, sy - 10, 100, 2, 14, 6, preblend_hex(pal.ink, pal.bg, 0.45))

    doc.add_circle(cx, cy, hub_r * 1.15, fill=pal.surface, stroke=pal.accent, stroke_width=3.0, layer="03_Accents")
    doc.add_circle(cx, cy, hub_r, fill=pal.primary, layer="03_Accents")
    render_text_or_bars(doc, "HUB", cx, cy, 26, pal.bg, ctx.text_mode, align="center")
