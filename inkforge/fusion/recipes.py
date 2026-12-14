"""Cross-Category Fusion Engine (/fusion/recipes.py) — 32 Harmonious Recipes.

- 16 Visual x Visual Fusions (harmonious multi-layer composition with anti-collision scaling/framing)
- 16 Visual/Pattern -> Template Fusions (mounts artwork cleanly into Certificate, Invitation,
  Business Card, Infographic, and Poster/Flyer templates with guaranteed text/placeholder contrast)
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Dict, List, Optional

from ..concepts import REGISTRY, GenerationContext, discover_concepts
from ..core.color import adjust_lightness, preblend_hex
from ..core.scene import Layer, PathCommand, SceneDocument, VectorPath


@dataclass(frozen=True)
class FusionRecipe:
    id: str
    name: str
    fusion_type: str        # "Visual x Visual" | "Visual/Pattern -> Template"
    base_concept_id: str
    overlay_concept_id: str
    slug: str
    recommended_style: str = "editorial_flat"
    blend_mode: str = "frame_overlay"  # frame_overlay | backdrop_tint | split_compose | badge_mount
    description: str = ""


FUSION_RECIPES: List[FusionRecipe] = [
    # --- 16 Visual x Visual Fusions ---
    FusionRecipe("fus_vv_01", "Archway Arsitektur + Botani Line-Art", "Visual x Visual", "p1_ar_02", "p1_bo_09", "fusion-archway-botanical-lineart", "luxury_gold_foil", "frame_overlay"),
    FusionRecipe("fus_vv_02", "Topografi Kontur + Bingkai Art Deco", "Visual x Visual", "p1_tc_01", "p1_mg_06", "fusion-topography-artdeco-frame", "luxury_gold_foil", "frame_overlay"),
    FusionRecipe("fus_vv_03", "Bauhaus Split-Grammar + Woodcut Engraving", "Visual x Visual", "p1_ar_01", "p1_bo_04", "fusion-bauhaus-ginkgo-woodcut", "woodcut_engraving", "frame_overlay"),
    FusionRecipe("fus_vv_04", "Wave Mesh Sutra + Radar Sci-Fi HUD", "Visual x Visual", "p1_ab_02", "p1_tc_02", "fusion-silk-mesh-scifi-hud", "editorial_flat", "frame_overlay"),
    FusionRecipe("fus_vv_05", "Gunung Minimalis + Matahari Guilloche", "Visual x Visual", "p1_ar_06", "p1_mg_02", "fusion-mountain-guilloche-sun", "luxury_gold_foil", "badge_mount"),
    FusionRecipe("fus_vv_06", "Lipatan Origami 3D + Konstelasi Partikel", "Visual x Visual", "p1_ar_05", "p1_tc_04", "fusion-origami-constellation", "papercut_3d", "frame_overlay"),
    FusionRecipe("fus_vv_07", "Reaction-Diffusion Marmer + Bingkai Mewah", "Visual x Visual", "p1_ab_01", "p1_pr_12", "fusion-marble-luxury-frame", "luxury_gold_foil", "frame_overlay"),
    FusionRecipe("fus_vv_08", "Liquid Aurora + Orbital Quantum Rings", "Visual x Visual", "p1_ab_06", "p1_tc_10", "fusion-aurora-quantum-rings", "editorial_flat", "frame_overlay"),
    FusionRecipe("fus_vv_09", "3D Papercut + Daun Tropis Monstera", "Visual x Visual", "p1_ab_03", "p1_bo_02", "fusion-papercut-tropical-palm", "papercut_3d", "frame_overlay"),
    FusionRecipe("fus_vv_10", "Faceted Crystal + Harmonograph Pendulum", "Visual x Visual", "p1_ab_08", "p1_mg_01", "fusion-crystal-harmonograph", "luxury_gold_foil", "frame_overlay"),
    FusionRecipe("fus_vv_11", "Ziggurat Arsitektur + Medali Art Deco", "Visual x Visual", "p1_ar_07", "p1_mg_04", "fusion-ziggurat-artdeco-medallion", "luxury_gold_foil", "badge_mount"),
    FusionRecipe("fus_vv_12", "Flow Field Organik + Ranting Zaitun", "Visual x Visual", "p1_ab_04", "p1_bo_05", "fusion-flowfield-olive-branch", "risograph_halftone", "frame_overlay"),
    FusionRecipe("fus_vv_13", "Mesh Delaunay + Gelombang Sinyal Data", "Visual x Visual", "p1_tc_08", "p1_tc_09", "fusion-delaunay-data-signal", "editorial_flat", "frame_overlay"),
    FusionRecipe("fus_vv_14", "Tangga Isometrik Escher + Blueprint Grid", "Visual x Visual", "p1_ar_10", "p1_ar_03", "fusion-escher-blueprint", "editorial_flat", "frame_overlay"),
    FusionRecipe("fus_vv_15", "Organic Fluid Blobs + Mandala Simetri", "Visual x Visual", "p1_ab_10", "p1_mg_03", "fusion-fluid-blobs-mandala", "papercut_3d", "badge_mount"),
    FusionRecipe("fus_vv_16", "Prismatik Glass + Heliks DNA Molekul", "Visual x Visual", "p1_ab_05", "p1_tc_05", "fusion-prismatic-dna-helix", "editorial_flat", "frame_overlay"),

    # --- 16 Visual/Pattern -> Template Fusions ---
    FusionRecipe("fus_vt_01", "Botani Sudut -> Sertifikat Minimalis", "Visual/Pattern -> Template", "p1_bo_07", "p2_ce_04", "fusion-botanical-certificate", "luxury_gold_foil", "backdrop_tint"),
    FusionRecipe("fus_vt_02", "Guilloche Roset -> Sertifikat Klasik", "Visual/Pattern -> Template", "p1_mg_02", "p2_ce_01", "fusion-guilloche-certificate", "luxury_gold_foil", "backdrop_tint"),
    FusionRecipe("fus_vt_03", "Art Deco Kipas -> Sertifikat Art Deco", "Visual/Pattern -> Template", "p3_gc_01", "p2_ce_02", "fusion-artdeco-fan-certificate", "luxury_gold_foil", "backdrop_tint"),
    FusionRecipe("fus_vt_04", "Terrazzo Poisson -> Poster Swiss Grid", "Visual/Pattern -> Template", "p3_om_01", "p2_mk_01", "fusion-terrazzo-swiss-poster", "editorial_flat", "backdrop_tint"),
    FusionRecipe("fus_vt_05", "Topografi Kontur -> Kartu Nama Korporat", "Visual/Pattern -> Template", "p1_tc_01", "p2_st_01", "fusion-topography-business-card", "editorial_flat", "backdrop_tint"),
    FusionRecipe("fus_vt_06", "Gelombang Korporat -> Infografis Timeline", "Visual/Pattern -> Template", "p1_pr_03", "p2_in_01", "fusion-corpwave-infographic-timeline", "editorial_flat", "backdrop_tint"),
    FusionRecipe("fus_vt_07", "Botani Wreath -> Undangan Botani", "Visual/Pattern -> Template", "p1_bo_06", "p2_iv_01", "fusion-wreath-botanical-invitation", "luxury_gold_foil", "backdrop_tint"),
    FusionRecipe("fus_vt_08", "Batik Geometris -> Undangan Formal", "Visual/Pattern -> Template", "p3_tx_06", "p2_iv_03", "fusion-batik-formal-invitation", "luxury_gold_foil", "backdrop_tint"),
    FusionRecipe("fus_vt_09", "Seigaiha Ombak -> Kartu Menu Minimalis", "Visual/Pattern -> Template", "p3_tx_04", "p2_iv_06", "fusion-seigaiha-menu-card", "editorial_flat", "backdrop_tint"),
    FusionRecipe("fus_vt_10", "Sirkuit PCB -> Web Hero Banner Tech", "Visual/Pattern -> Template", "p1_tc_03", "p2_mk_03", "fusion-pcb-web-hero-banner", "editorial_flat", "backdrop_tint"),
    FusionRecipe("fus_vt_11", "Liquid Aurora -> Social Media Story", "Visual/Pattern -> Template", "p1_ab_06", "p2_mk_05", "fusion-aurora-social-story", "editorial_flat", "backdrop_tint"),
    FusionRecipe("fus_vt_12", "Marmer Periodik -> Kop Surat Eksekutif", "Visual/Pattern -> Template", "p3_om_02", "p2_st_05", "fusion-marble-executive-letterhead", "luxury_gold_foil", "backdrop_tint"),
    FusionRecipe("fus_vt_13", "Bauhaus Tile -> Flyer Korporat Diagonal", "Visual/Pattern -> Template", "p3_gc_06", "p2_mk_02", "fusion-bauhaus-corporate-flyer", "risograph_halftone", "backdrop_tint"),
    FusionRecipe("fus_vt_14", "Origami 3D -> Brosur Cover Modern", "Visual/Pattern -> Template", "p1_ar_05", "p2_mk_07", "fusion-origami-brochure-cover", "papercut_3d", "backdrop_tint"),
    FusionRecipe("fus_vt_15", "Pita Diagonal -> Infografis KPI Dashboard", "Visual/Pattern -> Template", "p1_pr_01", "p2_in_08", "fusion-diagonal-kpi-dashboard", "editorial_flat", "backdrop_tint"),
    FusionRecipe("fus_vt_16", "Bintang Maroko Girih -> Undangan Archway Emas", "Visual/Pattern -> Template", "p3_gc_02", "p2_iv_02", "fusion-girih-gold-arch-invitation", "luxury_gold_foil", "backdrop_tint"),
]

FUSION_BY_ID: Dict[str, FusionRecipe] = {f.id: f for f in FUSION_RECIPES}


def list_fusions() -> List[Dict[str, str]]:
    return [
        {
            "id": f.id,
            "name": f.name,
            "fusion_type": f.fusion_type,
            "base_concept_id": f.base_concept_id,
            "overlay_concept_id": f.overlay_concept_id,
            "slug": f.slug,
            "recommended_style": f.recommended_style,
        }
        for f in FUSION_RECIPES
    ]


def _scale_path_around_center(vp: VectorPath, cx: float, cy: float, sx: float, sy: float, dx: float = 0.0, dy: float = 0.0) -> VectorPath:
    cp = vp.clone()
    new_cmds: List[PathCommand] = []
    for c in cp.commands:
        if c.cmd in ("M", "L"):
            x = cx + (c.args[0] - cx) * sx + dx
            y = cy + (c.args[1] - cy) * sy + dy
            new_cmds.append(PathCommand(c.cmd, (x, y)))
        elif c.cmd == "C":
            x1 = cx + (c.args[0] - cx) * sx + dx
            y1 = cy + (c.args[1] - cy) * sy + dy
            x2 = cx + (c.args[2] - cx) * sx + dx
            y2 = cy + (c.args[3] - cy) * sy + dy
            x3 = cx + (c.args[4] - cx) * sx + dx
            y3 = cy + (c.args[5] - cy) * sy + dy
            new_cmds.append(PathCommand("C", (x1, y1, x2, y2, x3, y3)))
        else:
            new_cmds.append(c)
    cp.commands = new_cmds
    return cp


def _soften_paths_for_backdrop(paths: List[VectorPath], bg_hex: str, strength: float = 0.24) -> List[VectorPath]:
    """Soften base artwork solidly into background using linear pre-blending (0 opacity)."""
    out: List[VectorPath] = []
    for vp in paths:
        if vp.role == "background":
            continue
        cp = vp.clone()
        if isinstance(cp.fill, str):
            cp.fill = preblend_hex(cp.fill, bg_hex, strength)
        elif cp.fill is not None:
            # Flatten gradients cleanly into solid tinted backdrop
            cp.fill = preblend_hex(cp.fill.stops[0].color, bg_hex, strength) if cp.fill.stops else None
        if isinstance(cp.stroke, str):
            cp.stroke = preblend_hex(cp.stroke, bg_hex, min(0.38, strength + 0.12))
        out.append(cp)
    return out


def execute_fusion(recipe_id: str, ctx: GenerationContext) -> FusionRecipe:
    """Compose two concepts cleanly into ctx.doc with anti-collision framing & calm readability."""
    discover_concepts()
    recipe = FUSION_BY_ID[recipe_id]
    base_spec = REGISTRY.get(recipe.base_concept_id)
    over_spec = REGISTRY.get(recipe.overlay_concept_id)
    if base_spec is None or over_spec is None:
        raise ValueError(f"Fusion recipe {recipe_id} references unknown concept")

    w, h = ctx.doc.width, ctx.doc.height

    # Build base in isolated SceneDocument
    base_doc = SceneDocument(width=w, height=h)
    base_ctx = GenerationContext(
        doc=base_doc,
        palette=ctx.palette,
        rng=copy.copy(ctx.rng),
        seed=ctx.seed,
        ratio=ctx.ratio,
        presentation_mode=False,
        text_mode=ctx.text_mode,
        drop_layout=ctx.drop_layout,
        light=ctx.light,
    )
    base_spec.generator(base_ctx)

    # Build overlay in isolated SceneDocument
    over_doc = SceneDocument(width=w, height=h)
    over_ctx = GenerationContext(
        doc=over_doc,
        palette=ctx.palette,
        rng=copy.copy(ctx.rng),
        seed=ctx.seed + 137,
        ratio=ctx.ratio,
        presentation_mode=False,
        text_mode=ctx.text_mode,
        drop_layout=ctx.drop_layout,
        light=ctx.light,
    )
    over_spec.generator(over_ctx)

    # 1. Start ctx.doc with clean background
    ctx.doc.add_background(ctx.palette.bg)

    if recipe.blend_mode == "backdrop_tint":
        # Visual/Pattern -> Template: mount softened backdrop artwork behind clean template card/structure
        bg_layer = ctx.doc.get_layer("01_Background")
        for lyr in base_doc.layers:
            bg_layer.paths.extend(_soften_paths_for_backdrop(lyr.paths, ctx.palette.bg, strength=0.22))

        # Copy template artwork on top (skipping its opaque full-canvas background rect so softened texture breathes cleanly!)
        for lyr in over_doc.layers:
            target = ctx.doc.get_layer(lyr.name)
            for vp in lyr.paths:
                if vp.role == "background":
                    continue
                target.add(vp.clone())

    elif recipe.blend_mode == "badge_mount":
        # Full base visual + crisp framed focal overlay emblem in upper-center / golden focus
        for lyr in base_doc.layers:
            if lyr.name == "01_Background":
                for vp in lyr.paths:
                    if vp.role != "background":
                        ctx.doc.get_layer("01_Background").add(vp.clone())
            else:
                target = ctx.doc.get_layer(lyr.name)
                for vp in lyr.paths:
                    target.add(vp.clone())
        # Mount scaled focal overlay at 0.56 scale centered nicely with anti-collision halo
        halo_r = min(w, h) * 0.27
        ctx.doc.add_circle(w * 0.5, h * 0.42, halo_r, fill=preblend_hex(ctx.palette.bg, ctx.palette.surface, 0.85), stroke=ctx.palette.accent, stroke_width=2.0, layer="03_Accents")
        acc_lyr = ctx.doc.get_layer("03_Accents")
        for lyr in over_doc.layers:
            for vp in lyr.paths:
                if vp.role == "background":
                    continue
                scaled = _scale_path_around_center(vp, w * 0.5, h * 0.5, 0.54, 0.54, 0.0, -h * 0.08)
                acc_lyr.add(scaled)

    else:  # frame_overlay (Visual x Visual harmonious dual layering)
        art_lyr = ctx.doc.get_layer("02_Main_Artwork")
        for lyr in base_doc.layers:
            art_lyr.paths.extend(_soften_paths_for_backdrop(lyr.paths, ctx.palette.bg, strength=0.68))
        acc_lyr = ctx.doc.get_layer("03_Accents")
        for lyr in over_doc.layers:
            for vp in lyr.paths:
                if vp.role == "background":
                    continue
                acc_lyr.add(vp.clone())

    # Record canonical color-blind structure key for the fusion
    ctx.record_structure(
        recipe.id,
        {
            "base": base_doc.metadata.get("structure_key", recipe.base_concept_id),
            "over": over_doc.metadata.get("structure_key", recipe.overlay_concept_id),
            "mode": recipe.blend_mode,
        },
    )
    ctx.doc.metadata["fusion_pair"] = f"{recipe.base_concept_id}+{recipe.overlay_concept_id}"
    ctx.doc.metadata["fusion_name"] = recipe.name
    return recipe
