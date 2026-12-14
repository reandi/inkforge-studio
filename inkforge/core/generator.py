"""Unified Design Generation & Streaming 1-per-1 Batch Export Orchestrator.

Handles:
- Single design synthesis (any of 128 concepts or 32 fusions + 5 stylizers + 42 OKLCH palettes)
- Presentation Slide Set (4 coordinated slides: Cover, Content, Section_Divider, Closing)
- Streaming 1-per-1 export to SVG / EPS / JPG (+ optional ZIP) with instant memory reclamation
- Freepik >= 550 KB legitimate vector grain handler
- CPU Mode: Eco (1 worker + gentle cooldown) vs Fast (multi-core up to 75% CPU)
- Pause & Resume Checkpoint persistence + manifest.csv & manifest.jsonl + automatic registry JSON backup
"""

from __future__ import annotations

import csv
import gc
import hashlib
import json
import os
import random
import threading
import time
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from ..concepts import ConceptSpec, GenerationContext, REGISTRY as CONCEPT_REGISTRY, discover_concepts
from ..fusion import FUSION_RECIPES, execute_fusion
from ..fusion.recipes import FUSION_BY_ID
from ..stylizers import STYLIZERS, apply_stylizer
from .art_director import LightVector, apply_presentation_copy_space
from .color import Palette, generate_harmonic_variant, get_palette
from .exporter_eps import export_eps_string, save_eps
from .exporter_jpg import compute_doc_dhashes, render_thumbnail_png_bytes, save_jpg
from .exporter_svg import export_svg_string, save_svg
from .geometry import DROP_LAYOUTS, normalize_and_clip_document
from .preflight import audit_eps_string, audit_scene_document, audit_svg_string
from .profiles import (
    enhance_document_for_freepik,
    get_artboard_pt,
    get_design_space_pt,
    get_pixel_dimensions,
    get_profile,
    scale_document_to_artboard,
)
from .registry import DesignRegistry, plan_round_robin_items
from .scene import SceneDocument


MANIFEST_COLUMNS = [
    "design_id",
    "filename_base",
    "pillar",
    "category",
    "sub_concept",
    "fusion_pair",
    "style_engine",
    "palette_name",
    "dominant_colors_hex",
    "orientation",
    "width_px",
    "height_px",
    "megapixels",
    "is_seamless",
    "has_copy_space",
    "agency_profile",
    "svg_kb",
    "eps_kb",
    "jpg_kb",
    "sha256_eps",
    "exported_at",
]


@dataclass
class DesignRequest:
    concept_id: Optional[str] = None       # e.g. "p1_ab_01"
    fusion_id: Optional[str] = None        # e.g. "fus_vv_01"
    style_engine: str = "editorial_flat"
    palette_name: Optional[str] = None
    palette_family: str = "All"
    ratio: str = "16:9"
    agency_profile: str = "universal"
    presentation_mode: bool = False
    slide_role: str = "Content"            # Cover | Content | Section_Divider | Closing
    text_mode: str = "blank"               # blank | outlined
    drop_layout: str = "Full-Drop"
    gradient_mode: str = "level3"          # level3 | level2
    expand_strokes: bool = False
    seed: Optional[int] = None
    harmonic_variant: bool = False


@dataclass
class GeneratedDesign:
    design_id: str
    filename_base: str
    doc: SceneDocument
    svg_string: str
    pillar: str
    category: str
    sub_concept: str
    slug: str
    fusion_pair: str
    style_engine: str
    palette: Palette
    ratio: str
    drop_layout: str
    is_seamless: bool
    has_copy_space: bool
    structure_key: str
    dhashes: Dict[str, int]
    seed: int
    request: DesignRequest


def _orientation_label(w: float, h: float) -> str:
    if abs(w - h) < 1e-3:
        return "square"
    return "landscape" if w > h else "portrait"


def generate_single_design(
    req: DesignRequest,
    seq_num: int = 1,
    explicit_design_id: Optional[str] = None,
) -> GeneratedDesign:
    """Synthesize a complete, preflight-verified Single Scene Graph design."""
    discover_concepts()
    seed = req.seed if req.seed is not None else random.SystemRandom().randint(100000, 99999999)
    rng = random.Random(seed)

    # Resolve palette
    pal = get_palette(name=req.palette_name, family=req.palette_family, rng=rng)
    if req.harmonic_variant:
        pal = generate_harmonic_variant(pal, rng)

    # 1. Build in canonical design working space so all 128 concepts retain balanced proportions
    w_design, h_design = get_design_space_pt(req.ratio)
    doc = SceneDocument(width=w_design, height=h_design)
    light = LightVector(angle_deg=rng.choice([125.0, 135.0, 145.0]), elevation=0.65)

    ctx = GenerationContext(
        doc=doc,
        palette=pal,
        rng=rng,
        seed=seed,
        ratio=req.ratio,
        presentation_mode=req.presentation_mode,
        slide_role=req.slide_role,
        text_mode=req.text_mode,
        drop_layout=req.drop_layout,
        light=light,
    )

    is_seamless = False
    fusion_pair = ""
    if req.fusion_id and req.fusion_id in FUSION_BY_ID:
        recipe = execute_fusion(req.fusion_id, ctx)
        pillar = f"Fusion: {recipe.fusion_type}"
        category = recipe.fusion_type
        sub_concept = recipe.name
        slug = recipe.slug
        fusion_pair = f"{recipe.base_concept_id}+{recipe.overlay_concept_id}"
        is_seamless = False
    else:
        cid = req.concept_id or CONCEPT_REGISTRY.all()[0].id
        spec = CONCEPT_REGISTRY.get(cid)
        if spec is None:
            raise ValueError(f"Unknown concept_id: {cid}")
        spec.generator(ctx)
        pillar = spec.pillar
        category = spec.category
        sub_concept = spec.name
        slug = spec.slug
        is_seamless = spec.is_seamless

    # Apply global Presentation Mode Copy-Space (65-75% calm reading area) if enabled on non-seamless artwork
    has_copy_space = False
    if req.presentation_mode and not is_seamless:
        anchor = "left" if req.slide_role in ("Cover", "Content") else "center"
        apply_presentation_copy_space(doc, pal, anchor_side=anchor, slide_role=req.slide_role)
        has_copy_space = True
    elif category == "Background Presentasi & Corporate Clean":
        has_copy_space = True

    # Apply separated Stylizer engine
    style_id = req.style_engine if req.style_engine in STYLIZERS else "editorial_flat"
    apply_stylizer(doc, style_id, pal, seed=seed, light=light, is_seamless=is_seamless)

    # Exact Artboard Clipping (0 <clipPath>), closed fill paths, optional Shapely stroke expansion, dedup
    normalize_and_clip_document(doc, expand_strokes=req.expand_strokes)

    # 2. Scale uniformly to exact per-agency artboard dimensions (1:1 identical across Tool, Inkscape, SVG, EPS, JPG!)
    target_w, target_h = get_artboard_pt(req.ratio, req.agency_profile)
    scale_document_to_artboard(doc, target_w, target_h)
    doc.metadata["agency_profile"] = req.agency_profile
    doc.metadata["artboard_px"] = [int(round(target_w)), int(round(target_h))]

    # Build clean SVG string & verify preflight
    svg_str = export_svg_string(doc, include_inkscape_ns=True)
    scene_qa = audit_scene_document(doc)
    if not scene_qa.passed:
        raise RuntimeError(f"Scene preflight failed: {scene_qa.errors}")
    svg_qa = audit_svg_string(svg_str)
    if not svg_qa.passed:
        raise RuntimeError(f"SVG preflight failed: {svg_qa.errors}")

    # Perceptual 5-symmetry dHash
    dhashes = compute_doc_dhashes(doc, svg_string=svg_str)

    # Canonical color-blind structure key (incorporates style & presentation/slide_role)
    base_skey = str(doc.metadata.get("structure_key", f"{slug}_{seed}"))
    structure_key = hashlib.sha256(
        f"{base_skey}|st={style_id}|pm={int(req.presentation_mode)}|sr={req.slide_role}|dl={req.drop_layout}".encode("utf-8")
    ).hexdigest()[:24]

    design_id = explicit_design_id or f"IF-{seq_num:06d}"
    role_suffix = f"-{req.slide_role.lower()}" if req.presentation_mode and req.slide_role != "Content" else ""
    filename_base = f"{slug}{role_suffix}-{seq_num:06d}"

    return GeneratedDesign(
        design_id=design_id,
        filename_base=filename_base,
        doc=doc,
        svg_string=svg_str,
        pillar=pillar,
        category=category,
        sub_concept=sub_concept,
        slug=slug,
        fusion_pair=fusion_pair,
        style_engine=style_id,
        palette=pal,
        ratio=req.ratio,
        drop_layout=req.drop_layout,
        is_seamless=is_seamless,
        has_copy_space=has_copy_space,
        structure_key=structure_key,
        dhashes=dhashes,
        seed=seed,
        request=req,
    )


def generate_unique_design(
    req: DesignRequest,
    registry: DesignRegistry,
    seq_num: int,
    max_attempts: int = 36,
) -> GeneratedDesign:
    """Generate a guaranteed-unique design checked against SQLite permanent anti-duplicate registry.

    Uses progressive structural mutation if early seeds collide in dHash/structure:
      - Attempts 0..7   : vary seed (preserves exact concept, style, palette, drop layout)
      - Attempts 8..13  : vary seed + drop layout + fresh palette from family + harmonic variant
      - Attempts 14..19 : vary seed + cycle all 5 stylizers + toggle text mode
      - Attempts 20..35 : rotate sibling concepts within same category/pillar (or fusion recipes) if all direct variants collide
    """
    discover_concepts()
    base_seed = req.seed if req.seed is not None else random.SystemRandom().randint(100000, 99999999)
    all_styles = list(STYLIZERS.keys())
    cur_seq = max(seq_num, registry.next_sequence_number())

    # Prepare fallback sibling concepts from same category/pillar ONLY if all direct variations collide
    fallback_concepts: List[str] = []
    if req.concept_id:
        base_spec = CONCEPT_REGISTRY.get(req.concept_id)
        if base_spec:
            fb_rng = random.Random(base_seed ^ 0x5A5A)
            same_cat = [c.id for c in CONCEPT_REGISTRY.by_category(base_spec.category) if c.id != req.concept_id]
            same_pil = [c.id for c in CONCEPT_REGISTRY.by_pillar(base_spec.pillar) if c.id != req.concept_id and c.id not in same_cat]
            fb_rng.shuffle(same_cat)
            fb_rng.shuffle(same_pil)
            fallback_concepts = same_cat + same_pil

    fallback_fusions: List[str] = []
    if req.fusion_id:
        fb_rng = random.Random(base_seed ^ 0x3C3C)
        fallback_fusions = [f.id for f in FUSION_RECIPES if f.id != req.fusion_id]
        fb_rng.shuffle(fallback_fusions)

    last_reason = ""
    for attempt in range(max_attempts):
        trial_seed = base_seed + attempt * 104729 + (attempt * attempt * 31)
        trial_style = req.style_engine
        trial_drop = req.drop_layout
        trial_pal = req.palette_name
        trial_harm = req.harmonic_variant
        trial_text = req.text_mode
        trial_cid = req.concept_id
        trial_fid = req.fusion_id

        if attempt >= 8:
            trial_drop = DROP_LAYOUTS[attempt % len(DROP_LAYOUTS)]
            trial_pal = None
            trial_harm = True
        if attempt >= 14:
            trial_style = all_styles[(all_styles.index(req.style_engine) + attempt) % len(all_styles)] if req.style_engine in all_styles else all_styles[attempt % len(all_styles)]
            trial_text = "outlined" if (attempt % 2 == 1) else "blank"
        if attempt >= 20:
            if trial_fid and fallback_fusions:
                trial_fid = fallback_fusions[(attempt - 20) % len(fallback_fusions)]
            elif fallback_concepts:
                trial_cid = fallback_concepts[(attempt - 20) % len(fallback_concepts)]

        trial_req = DesignRequest(
            concept_id=trial_cid,
            fusion_id=trial_fid,
            style_engine=trial_style,
            palette_name=trial_pal,
            palette_family=req.palette_family,
            ratio=req.ratio,
            agency_profile=req.agency_profile,
            presentation_mode=req.presentation_mode,
            slide_role=req.slide_role,
            text_mode=trial_text,
            drop_layout=trial_drop,
            gradient_mode=req.gradient_mode,
            expand_strokes=req.expand_strokes,
            seed=trial_seed,
            harmonic_variant=trial_harm,
        )
        design = generate_single_design(trial_req, seq_num=cur_seq)
        is_dup, reason = registry.check_duplicate(design.structure_key, design.dhashes, design_id=design.design_id)
        if not is_dup:
            return design
        last_reason = reason
        if "ID " in reason:
            cur_seq = max(cur_seq + 1, registry.next_sequence_number())
    raise RuntimeError(f"Gagal menghasilkan desain unik setelah {max_attempts} percobaan: {last_reason}")


def generate_presentation_slide_set(
    req: DesignRequest,
    start_seq: int,
    registry: Optional[DesignRegistry] = None,
    max_attempts: int = 24,
) -> List[GeneratedDesign]:
    """Generate a coordinated 4-slide presentation set: Cover, Content, Section_Divider, Closing.

    When registry is provided, verifies every slide against duplicate/ID conflicts before returning.
    """
    discover_concepts()
    base_seed = req.seed if req.seed is not None else random.SystemRandom().randint(100000, 99999999)
    rng = random.Random(base_seed)
    shared_palette = get_palette(name=req.palette_name, family=req.palette_family, rng=rng)
    roles = ("Cover", "Content", "Section_Divider", "Closing")
    all_styles = list(STYLIZERS.keys())
    slides: List[GeneratedDesign] = []
    seen_local_keys: set[str] = set()
    seq = start_seq
    if registry is not None:
        seq = max(seq, registry.next_sequence_number())

    for idx, role in enumerate(roles):
        chosen: Optional[GeneratedDesign] = None
        last_reason = ""
        for attempt in range(max_attempts):
            trial_style = req.style_engine if attempt < 8 else all_styles[(attempt + idx) % len(all_styles)]
            trial_pal = shared_palette.name if attempt < 12 else None
            sreq = DesignRequest(
                concept_id=req.concept_id,
                fusion_id=req.fusion_id,
                style_engine=trial_style,
                palette_name=trial_pal,
                palette_family=shared_palette.family,
                ratio=req.ratio,
                agency_profile=req.agency_profile,
                presentation_mode=True,
                slide_role=role,
                text_mode=req.text_mode,
                drop_layout=req.drop_layout,
                gradient_mode=req.gradient_mode,
                expand_strokes=req.expand_strokes,
                seed=base_seed + idx * 977 + attempt * 104729,
                harmonic_variant=req.harmonic_variant or (attempt >= 8),
            )
            cand = generate_single_design(sreq, seq_num=seq)
            if cand.structure_key in seen_local_keys:
                last_reason = "Struktur slide identik dalam satu Slide Set"
                continue
            if registry is None:
                chosen = cand
                break
            is_dup, reason = registry.check_duplicate(cand.structure_key, cand.dhashes, design_id=cand.design_id)
            if not is_dup:
                chosen = cand
                break
            last_reason = reason
            if "ID " in reason:
                seq = max(seq + 1, registry.next_sequence_number())
        if chosen is None:
            raise RuntimeError(f"Gagal menghasilkan slide unik ({role}) setelah {max_attempts} percobaan: {last_reason}")
        seen_local_keys.add(chosen.structure_key)
        slides.append(chosen)
        seq += 1
    return slides


def export_design_files(
    design: GeneratedDesign,
    output_dir: str | Path,
    formats: Tuple[str, ...] = ("svg", "eps", "jpg"),
    agency_profile: str = "universal",
    gradient_mode: str = "level3",
    jpg_scale_override: Optional[Tuple[int, int]] = None,
) -> Dict[str, object]:
    """Write SVG, EPS, JPG for 1 design with Auto-Preflight QA & Freepik >= 550 KB handling."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    prof = get_profile(agency_profile)
    w_px, h_px = jpg_scale_override or get_pixel_dimensions(agency_profile, design.ratio)
    base = design.filename_base

    svg_kb = 0.0
    eps_kb = 0.0
    jpg_kb = 0.0
    sha256_eps = ""
    created_files: List[str] = []

    # 1. EPS export (checked for Freepik >= 550 KB legitimate detail enhancement)
    eps_str = ""
    if "eps" in formats:
        eff_grad_mode = gradient_mode
        eps_str = export_eps_string(design.doc, gradient_mode=eff_grad_mode, title=design.sub_concept)
        cur_kb = len(eps_str.encode("ascii")) / 1024.0

        if prof.min_eps_kb > 0.0 and cur_kb < prof.min_eps_kb:
            # First try Level 2 Blend Steps if gradients exist; if still below 550 KB, add legitimate Texture_Vector_Grain
            if design.doc.all_gradients() and eff_grad_mode == "level3":
                eps_str = export_eps_string(design.doc, gradient_mode="level2", level2_steps=112, title=design.sub_concept)
                cur_kb = len(eps_str.encode("ascii")) / 1024.0
            if cur_kb < prof.min_eps_kb:
                enhance_document_for_freepik(design.doc, design.palette, seed=design.seed, target_min_kb=prof.min_eps_kb, current_eps_kb=cur_kb)
                # Refresh SVG so SVG, EPS, JPG stay 100% identical from Single Scene Graph!
                design.svg_string = export_svg_string(design.doc, include_inkscape_ns=True)
                eps_str = export_eps_string(design.doc, gradient_mode=eff_grad_mode, title=design.sub_concept)

        eps_qa = audit_eps_string(eps_str, design.doc.width, design.doc.height)
        if not eps_qa.passed:
            raise RuntimeError(f"EPS preflight failed for {base}: {eps_qa.errors}")

        eps_bytes = eps_str.encode("ascii", errors="strict")
        eps_path = out_dir / f"{base}.eps"
        eps_path.write_bytes(eps_bytes)
        eps_kb = round(len(eps_bytes) / 1024.0, 2)
        sha256_eps = hashlib.sha256(eps_bytes).hexdigest()
        created_files.append(str(eps_path))

    # 2. SVG export
    if "svg" in formats:
        svg_qa = audit_svg_string(design.svg_string)
        if not svg_qa.passed:
            raise RuntimeError(f"SVG preflight failed for {base}: {svg_qa.errors}")
        svg_path = out_dir / f"{base}.svg"
        svg_bytes = design.svg_string.encode("utf-8")
        svg_path.write_bytes(svg_bytes)
        svg_kb = round(len(svg_bytes) / 1024.0, 2)
        created_files.append(str(svg_path))

    # 3. JPG export via resvg-py + Pillow
    if "jpg" in formats:
        jpg_path = out_dir / f"{base}.jpg"
        jpg_bytes_len = save_jpg(
            design.doc,
            str(jpg_path),
            width=w_px,
            height=h_px,
            quality=95,
            svg_string=design.svg_string,
        )
        jpg_kb = round(jpg_bytes_len / 1024.0, 2)
        created_files.append(str(jpg_path))

    now_iso = datetime.now(timezone.utc).isoformat()
    row = {
        "design_id": design.design_id,
        "filename_base": base,
        "pillar": design.pillar,
        "category": design.category,
        "sub_concept": design.sub_concept,
        "fusion_pair": design.fusion_pair,
        "style_engine": design.style_engine,
        "palette_name": design.palette.name,
        "dominant_colors_hex": ";".join([design.palette.bg, design.palette.primary, design.palette.secondary, design.palette.accent]),
        "orientation": _orientation_label(design.doc.width, design.doc.height),
        "width_px": w_px,
        "height_px": h_px,
        "megapixels": round((w_px * h_px) / 1_000_000.0, 2),
        "is_seamless": design.is_seamless,
        "has_copy_space": design.has_copy_space,
        "agency_profile": agency_profile,
        "svg_kb": svg_kb,
        "eps_kb": eps_kb,
        "jpg_kb": jpg_kb,
        "sha256_eps": sha256_eps,
        "exported_at": now_iso,
    }
    return {"manifest_row": row, "files": created_files}


class StreamingBatchRunner:
    """Streaming 1-per-1 batch exporter with Pause / Resume Checkpoint, CPU Eco/Fast mode,
    manifest.csv + manifest.jsonl, optional ZIP packaging, and automatic SQLite JSON backup.
    """

    def __init__(self, registry: DesignRegistry, output_root: str | Path) -> None:
        self.registry = registry
        self.output_root = Path(output_root)
        self.output_root.mkdir(parents=True, exist_ok=True)
        self._pause_event = threading.Event()
        self._pause_event.set()  # running by default
        self._cancel_flag = False
        self.state: Dict[str, object] = {
            "batch_id": "",
            "status": "idle",
            "total": 0,
            "completed": 0,
            "failed": 0,
            "current_item": "",
            "output_dir": "",
            "manifest_csv": "",
            "backup_json": "",
            "zip_file": "",
            "errors": [],
        }

    def pause(self) -> None:
        self._pause_event.clear()
        self.state["status"] = "paused"

    def resume(self) -> None:
        self._pause_event.set()
        if self.state["status"] == "paused":
            self.state["status"] = "running"

    def cancel(self) -> None:
        self._cancel_flag = True
        self._pause_event.set()

    def run_batch(
        self,
        items: List[DesignRequest],
        batch_id: Optional[str] = None,
        formats: Tuple[str, ...] = ("svg", "eps", "jpg"),
        agency_profile: str = "universal",
        gradient_mode: str = "level3",
        cpu_mode: str = "eco",  # "eco" | "fast"
        make_zip: bool = False,
        slide_set_mode: bool = False,
        jpg_scale_override: Optional[Tuple[int, int]] = None,
        on_progress: Optional[Callable[[Dict[str, object]], None]] = None,
    ) -> Dict[str, object]:
        self._cancel_flag = False
        self._pause_event.set()

        bid = batch_id or f"batch_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
        batch_dir = self.output_root / bid
        batch_dir.mkdir(parents=True, exist_ok=True)
        csv_path = batch_dir / "manifest.csv"
        jsonl_path = batch_dir / "manifest.jsonl"

        # Expand slide sets if requested
        expanded_jobs: List[Tuple[DesignRequest, bool]] = []
        if slide_set_mode:
            for req in items:
                expanded_jobs.append((req, True))
        else:
            for req in items:
                expanded_jobs.append((req, False))

        total_designs = sum(4 if is_ss else 1 for _, is_ss in expanded_jobs)
        self.state = {
            "batch_id": bid,
            "status": "running",
            "total": total_designs,
            "completed": 0,
            "failed": 0,
            "current_item": "",
            "output_dir": str(batch_dir),
            "manifest_csv": str(csv_path),
            "manifest_jsonl": str(jsonl_path),
            "backup_json": "",
            "zip_file": "",
            "errors": [],
        }

        # Write CSV header if creating fresh manifest
        if not csv_path.exists():
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=MANIFEST_COLUMNS).writeheader()

        seq_cursor = self.registry.next_sequence_number()
        all_exported_files: List[str] = []

        for job_idx, (req, is_slide_set) in enumerate(expanded_jobs):
            while not self._pause_event.is_set():
                self.state["status"] = "paused"
                self.registry.save_batch_checkpoint(
                    bid, "paused", total_designs, int(self.state["completed"]), str(batch_dir),
                    {"agency_profile": agency_profile, "formats": list(formats), "cpu_mode": cpu_mode},
                    {"next_job_index": job_idx, "seq_cursor": seq_cursor},
                )
                time.sleep(0.15)
            if self._cancel_flag:
                self.state["status"] = "canceled"
                break
            self.state["status"] = "running"

            item_seq = max(seq_cursor, self.registry.next_sequence_number())
            seq_cursor = item_seq + (4 if is_slide_set else 1)

            try:
                if is_slide_set:
                    designs = generate_presentation_slide_set(req, start_seq=item_seq, registry=self.registry)
                else:
                    designs = [generate_unique_design(req, self.registry, seq_num=item_seq)]

                for design in designs:
                    self.state["current_item"] = design.filename_base
                    res = export_design_files(
                        design,
                        output_dir=batch_dir,
                        formats=formats,
                        agency_profile=agency_profile,
                        gradient_mode=gradient_mode,
                        jpg_scale_override=jpg_scale_override,
                    )
                    row = res["manifest_row"]
                    all_exported_files.extend(res["files"])

                    # Lock permanently in SQLite as EXPORTED
                    self.registry.record_design(
                        design_id=design.design_id,
                        status="EXPORTED",
                        structure_key=design.structure_key,
                        dhashes=design.dhashes,
                        pillar=design.pillar,
                        category=design.category,
                        sub_concept=design.sub_concept,
                        style_engine=design.style_engine,
                        palette_name=design.palette.name,
                        seed=design.seed,
                        ratio=design.ratio,
                        fusion_pair=design.fusion_pair,
                        drop_layout=design.drop_layout,
                        presentation_mode=design.request.presentation_mode,
                        text_mode=design.request.text_mode,
                        agency_profile=agency_profile,
                        filename_base=design.filename_base,
                        sha256_eps=str(row["sha256_eps"]),
                        batch_id=bid,
                        params={
                            "concept_id": design.request.concept_id,
                            "fusion_id": design.request.fusion_id,
                            "slide_role": design.request.slide_role,
                            "gradient_mode": gradient_mode,
                            "harmonic_variant": design.request.harmonic_variant,
                        },
                    )

                    # Append immediately to manifest.csv and manifest.jsonl (Streaming 1-per-1)
                    with open(csv_path, "a", newline="", encoding="utf-8") as cf:
                        csv.DictWriter(cf, fieldnames=MANIFEST_COLUMNS).writerow(row)
                    with open(jsonl_path, "a", encoding="utf-8") as jf:
                        jf.write(json.dumps(row, ensure_ascii=False) + "\n")

                    self.state["completed"] = int(self.state["completed"]) + 1
                    # Streaming 1-per-1 memory release!
                    del design
                    gc.collect()

                    if on_progress:
                        on_progress(dict(self.state))

                # Gentle thermal cooldown in Eco CPU mode
                if cpu_mode == "eco":
                    time.sleep(0.03)

            except Exception as exc:
                self.state["failed"] = int(self.state["failed"]) + 1
                cast_errs = self.state["errors"]
                if isinstance(cast_errs, list):
                    cast_errs.append(str(exc))
                # Guarantee next iteration uses a collision-free sequence number
                seq_cursor = max(seq_cursor, self.registry.next_sequence_number())

        # Auto-create SQLite registry backup JSON in output directory after batch completion
        backup_path = batch_dir / f"registry_backup_{bid}.json"
        self.registry.export_backup_json(backup_path)
        self.state["backup_json"] = str(backup_path)

        # Optional ZIP archive
        if make_zip and all_exported_files:
            zip_path = batch_dir / f"{bid}.zip"
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for fp in all_exported_files:
                    zf.write(fp, arcname=Path(fp).name)
                zf.write(csv_path, arcname=csv_path.name)
                zf.write(jsonl_path, arcname=jsonl_path.name)
                zf.write(backup_path, arcname=backup_path.name)
            self.state["zip_file"] = str(zip_path)

        if self.state["status"] != "canceled":
            self.state["status"] = "completed"
        self.registry.save_batch_checkpoint(
            bid, str(self.state["status"]), total_designs, int(self.state["completed"]), str(batch_dir),
            {"agency_profile": agency_profile, "formats": list(formats), "cpu_mode": cpu_mode},
            {"next_job_index": len(expanded_jobs), "seq_cursor": seq_cursor},
        )
        return dict(self.state)
