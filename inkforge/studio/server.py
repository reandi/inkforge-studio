"""FastAPI Local Studio Server (127.0.0.1) for InkForge Studio.

Upgraded v1.1:
- Ultra-lightweight Lazy Preview Architecture supporting 10, 25, 50, 100, 250, 500 exact gallery previews
  without RAM bloat (plans lightweight slot descriptors in milliseconds, renders thumbnails lazily on-demand
  via /api/preview/{key}/thumb and immediately releases SceneDocument memory).
- Exact per-agency artboard & image dimensions exposed in catalog, preview cards, SVG, EPS, JPG, and Inkscape.
- Permanent Ban & Auto-Replace, Seamless 2x2/3x3 tester, Streaming 1-per-1 Batch Export with Pause/Resume,
  SQLite Registry stats/recovery/backup, and built-in Self-Test runner.
"""

from __future__ import annotations

import gc
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import uuid
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fastapi import FastAPI, File, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ..concepts import REGISTRY as CONCEPT_REGISTRY, discover_concepts
from ..core.color import CURATED_PALETTES, PALETTE_FAMILIES, get_palette
from ..core.exporter_jpg import render_seamless_grid_png, render_thumbnail_png_bytes
from ..core.exporter_svg import save_svg
from ..core.generator import (
    DesignRequest,
    GeneratedDesign,
    StreamingBatchRunner,
    export_design_files,
    generate_single_design,
)
from ..core.geometry import DROP_LAYOUTS
from ..core.profiles import AGENCY_PROFILES, ASPECT_RATIOS, get_pixel_dimensions, get_profile
from ..core.registry import DesignRegistry, plan_round_robin_items
from ..fusion import list_fusions
from ..fusion.recipes import FUSION_BY_ID
from ..stylizers import list_stylizers


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = Path(__file__).resolve().parent / "static"
OUTPUT_ROOT = PROJECT_ROOT / "output"
PREVIEW_TMP_DIR = PROJECT_ROOT / "data" / "preview_svg"
PREVIEW_CACHE_DIR = PROJECT_ROOT / "data" / "preview_thumbs"
PREVIEW_TMP_DIR.mkdir(parents=True, exist_ok=True)
PREVIEW_CACHE_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class PreviewSlot:
    """Ultra-lightweight (~1 KB) slot descriptor so 500 previews occupy < 0.5 MB RAM."""
    key: str
    seq_num: int
    design_id: str
    filename_base: str
    pillar: str
    category: str
    sub_concept: str
    fusion_pair: str
    style_engine: str
    palette_name: str
    palette_colors: List[str]
    ratio: str
    agency_profile: str
    agency_name: str
    width_px: int
    height_px: int
    megapixels: float
    drop_layout: str
    is_seamless: bool
    has_copy_space: bool
    request: DesignRequest


class PreviewBatchPayload(BaseModel):
    mode: str = "round_robin"           # round_robin | pillar | category | concept | fusion
    pillar: str = ""
    category: str = ""
    concept_id: str = ""
    fusion_id: str = ""
    style_engine: str = "editorial_flat"  # or "random"
    palette_family: str = "All"
    palette_name: str = ""
    harmonic_variant: bool = False
    ratio: str = "16:9"
    agency_profile: str = "universal"
    drop_layout: str = "Full-Drop"
    presentation_mode: bool = False
    text_mode: str = "blank"
    count: int = Field(default=10, ge=1, le=500)


class ExportBatchPayload(BaseModel):
    use_gallery_items: bool = True
    gallery_keys: List[str] = Field(default_factory=list)
    mode: str = "round_robin"
    pillar: str = ""
    category: str = ""
    concept_id: str = ""
    fusion_id: str = ""
    style_engine: str = "editorial_flat"
    palette_family: str = "All"
    palette_name: str = ""
    harmonic_variant: bool = False
    ratio: str = "16:9"
    agency_profile: str = "universal"
    drop_layout: str = "Full-Drop"
    presentation_mode: bool = False
    slide_set_mode: bool = False
    text_mode: str = "blank"
    batch_size: int = Field(default=10, ge=1, le=500)
    formats: List[str] = Field(default_factory=lambda: ["svg", "eps", "jpg"])
    gradient_mode: str = "level3"
    cpu_mode: str = "eco"
    make_zip: bool = False
    expand_strokes: bool = False


class RecoverIdPayload(BaseModel):
    design_id: str
    formats: List[str] = Field(default_factory=lambda: ["svg", "eps", "jpg"])


def create_app(db_path: Optional[Path] = None, output_root: Optional[Path] = None) -> FastAPI:
    discover_concepts()
    registry = DesignRegistry(db_path=db_path)
    out_root = output_root or OUTPUT_ROOT
    batch_runner = StreamingBatchRunner(registry=registry, output_root=out_root)

    # Lightweight slot table (holds up to 500 tiny descriptors, ZERO SceneDocuments kept in RAM!)
    slot_table: Dict[str, PreviewSlot] = {}
    slot_lock = threading.Lock()
    render_sem = threading.Semaphore(2)  # Limit concurrent thumbnail renders to keep laptop cool
    batch_thread: Dict[str, Optional[threading.Thread]] = {"t": None}

    app = FastAPI(title="InkForge Studio", version="1.1.0")
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    def _clear_thumb_cache() -> None:
        try:
            for p in PREVIEW_CACHE_DIR.glob("*.png"):
                p.unlink(missing_ok=True)
        except Exception:
            pass

    def _resolve_pool(mode: str, pillar: str, category: str, concept_id: str, fusion_id: str) -> List[Tuple[Optional[str], Optional[str]]]:
        discover_concepts()
        if mode == "concept" and concept_id:
            return [(concept_id, None)]
        if mode == "fusion" and fusion_id:
            return [(None, fusion_id)]
        if mode == "fusion":
            return [(None, f["id"]) for f in list_fusions()]
        if mode == "category" and category:
            items = [(c.id, None) for c in CONCEPT_REGISTRY.by_category(category)]
            if items:
                return items
        if mode == "pillar" and pillar:
            items = [(c.id, None) for c in CONCEPT_REGISTRY.by_pillar(pillar)]
            if items:
                return items
        return [(c.id, None) for c in CONCEPT_REGISTRY.all()]

    def _build_requests(
        count: int,
        mode: str,
        pillar: str,
        category: str,
        concept_id: str,
        fusion_id: str,
        style_engine: str,
        palette_family: str,
        palette_name: str,
        harmonic_variant: bool,
        ratio: str,
        agency_profile: str,
        drop_layout: str,
        presentation_mode: bool,
        text_mode: str,
        gradient_mode: str = "level3",
        expand_strokes: bool = False,
    ) -> List[DesignRequest]:
        pool = _resolve_pool(mode, pillar, category, concept_id, fusion_id)
        tokens = [f"F:{fid}" if fid else f"C:{cid}" for cid, fid in pool]
        seed_base = random.SystemRandom().randint(10000, 9999999)
        planned = plan_round_robin_items(tokens, count=count, max_per_concept=2, seed=seed_base)
        all_styles = [s["id"] for s in list_stylizers()]
        rng = random.Random(seed_base)

        reqs: List[DesignRequest] = []
        for idx, tok in enumerate(planned):
            cid = tok[2:] if tok.startswith("C:") else None
            fid = tok[2:] if tok.startswith("F:") else None
            st = rng.choice(all_styles) if style_engine == "random" else style_engine
            dl = rng.choice(DROP_LAYOUTS) if drop_layout == "random" else drop_layout
            item_seed = seed_base + idx * 7919 + rng.randint(1, 997)
            pal = get_palette(name=palette_name or None, family=palette_family, rng=random.Random(item_seed))
            reqs.append(DesignRequest(
                concept_id=cid,
                fusion_id=fid,
                style_engine=st,
                palette_name=pal.name,
                palette_family=palette_family,
                ratio=ratio,
                agency_profile=agency_profile,
                presentation_mode=presentation_mode,
                text_mode=text_mode,
                drop_layout=dl,
                gradient_mode=gradient_mode,
                expand_strokes=expand_strokes,
                seed=item_seed,
                harmonic_variant=harmonic_variant,
            ))
        return reqs

    def _make_slot(req: DesignRequest, seq_num: int) -> PreviewSlot:
        prof = get_profile(req.agency_profile)
        w_px, h_px = get_pixel_dimensions(req.agency_profile, req.ratio)
        mp = round((w_px * h_px) / 1_000_000.0, 2)
        pal = get_palette(name=req.palette_name, family=req.palette_family, rng=random.Random(req.seed or seq_num))

        if req.fusion_id and req.fusion_id in FUSION_BY_ID:
            rec = FUSION_BY_ID[req.fusion_id]
            pillar = f"Fusion: {rec.fusion_type}"
            category = rec.fusion_type
            sub_concept = rec.name
            slug = rec.slug
            fusion_pair = f"{rec.base_concept_id}+{rec.overlay_concept_id}"
            is_seamless = False
        else:
            spec = CONCEPT_REGISTRY.get(req.concept_id or CONCEPT_REGISTRY.all()[0].id)
            assert spec is not None
            pillar = spec.pillar
            category = spec.category
            sub_concept = spec.name
            slug = spec.slug
            fusion_pair = ""
            is_seamless = spec.is_seamless

        has_copy = bool(
            (req.presentation_mode and not is_seamless)
            or category == "Background Presentasi & Corporate Clean"
        )
        key = uuid.uuid4().hex[:12]
        return PreviewSlot(
            key=key,
            seq_num=seq_num,
            design_id=f"IF-{seq_num:06d}",
            filename_base=f"{slug}-{seq_num:06d}",
            pillar=pillar,
            category=category,
            sub_concept=sub_concept,
            fusion_pair=fusion_pair,
            style_engine=req.style_engine,
            palette_name=pal.name,
            palette_colors=[pal.bg, pal.primary, pal.secondary, pal.accent],
            ratio=req.ratio,
            agency_profile=req.agency_profile,
            agency_name=prof.name,
            width_px=w_px,
            height_px=h_px,
            megapixels=mp,
            drop_layout=req.drop_layout,
            is_seamless=is_seamless,
            has_copy_space=has_copy,
            request=req,
        )

    def _serialize_slot(slot: PreviewSlot) -> Dict[str, object]:
        return {
            "key": slot.key,
            "design_id": slot.design_id,
            "filename_base": slot.filename_base,
            "pillar": slot.pillar,
            "category": slot.category,
            "sub_concept": slot.sub_concept,
            "fusion_pair": slot.fusion_pair,
            "style_engine": slot.style_engine,
            "palette_name": slot.palette_name,
            "palette_colors": slot.palette_colors,
            "ratio": slot.ratio,
            "agency_profile": slot.agency_profile,
            "agency_name": slot.agency_name,
            "width_px": slot.width_px,
            "height_px": slot.height_px,
            "megapixels": slot.megapixels,
            "drop_layout": slot.drop_layout,
            "is_seamless": slot.is_seamless,
            "has_copy_space": slot.has_copy_space,
            "thumb_url": f"/api/preview/{slot.key}/thumb",
        }

    def _materialize_slot(key: str) -> Tuple[PreviewSlot, GeneratedDesign]:
        with slot_lock:
            slot = slot_table.get(key)
        if not slot:
            raise HTTPException(status_code=404, detail="Desain tidak ditemukan di galeri")
        d = generate_single_design(slot.request, seq_num=slot.seq_num, explicit_design_id=slot.design_id)
        return slot, d

    @app.get("/", response_class=HTMLResponse)
    def index_page() -> HTMLResponse:
        html_path = STATIC_DIR / "index.html"
        return HTMLResponse(html_path.read_text(encoding="utf-8"))

    @app.get("/api/catalog")
    def api_catalog() -> Dict[str, object]:
        discover_concepts()
        return {
            "concept_count": CONCEPT_REGISTRY.count(),
            "tree": CONCEPT_REGISTRY.categories_tree(),
            "stylizers": list_stylizers(),
            "fusions": list_fusions(),
            "palette_families": ["All"] + PALETTE_FAMILIES,
            "palettes": [{"name": p.name, "family": p.family, "colors": [p.bg, p.primary, p.secondary, p.accent]} for p in CURATED_PALETTES],
            "profiles": [
                {
                    "id": p.id,
                    "name": p.name,
                    "description": p.description,
                    "min_eps_kb": p.min_eps_kb,
                    "resolutions": {r: [wh[0], wh[1]] for r, wh in p.resolutions.items()},
                }
                for p in AGENCY_PROFILES.values()
            ],
            "ratios": list(ASPECT_RATIOS),
            "drop_layouts": list(DROP_LAYOUTS),
            "batch_sizes": [10, 25, 50, 100, 250, 500],
        }

    @app.post("/api/preview/generate")
    def api_preview_generate(payload: PreviewBatchPayload) -> Dict[str, object]:
        """Instant lightweight planning of ALL N preview slots (10, 25, 50, 100, 250, or 500).

        Thumbnails are rendered lazily per visible card via /api/preview/{key}/thumb so RAM stays tiny.
        """
        reqs = _build_requests(
            count=payload.count,
            mode=payload.mode,
            pillar=payload.pillar,
            category=payload.category,
            concept_id=payload.concept_id,
            fusion_id=payload.fusion_id,
            style_engine=payload.style_engine,
            palette_family=payload.palette_family,
            palette_name=payload.palette_name,
            harmonic_variant=payload.harmonic_variant,
            ratio=payload.ratio,
            agency_profile=payload.agency_profile,
            drop_layout=payload.drop_layout,
            presentation_mode=payload.presentation_mode,
            text_mode=payload.text_mode,
        )
        seq = registry.next_sequence_number()
        cards: List[Dict[str, object]] = []
        with slot_lock:
            slot_table.clear()
            _clear_thumb_cache()
            for idx, r in enumerate(reqs):
                slot = _make_slot(r, seq_num=seq + idx)
                slot_table[slot.key] = slot
                cards.append(_serialize_slot(slot))
        return {"total": len(cards), "items": cards}

    @app.get("/api/preview/{key}/thumb")
    def api_preview_thumb(key: str) -> Response:
        """Lazy on-demand lightweight thumbnail renderer (280px max side) with instant memory release."""
        cache_file = PREVIEW_CACHE_DIR / f"{key}.png"
        if cache_file.exists():
            return Response(
                content=cache_file.read_bytes(),
                media_type="image/png",
                headers={"Cache-Control": "public, max-age=3600"},
            )
        with render_sem:
            if cache_file.exists():
                return Response(content=cache_file.read_bytes(), media_type="image/png")
            _slot, d = _materialize_slot(key)
            png_bytes = render_thumbnail_png_bytes(d.doc, max_side=280)
            del d
            gc.collect()
            try:
                cache_file.write_bytes(png_bytes)
            except Exception:
                pass
            return Response(
                content=png_bytes,
                media_type="image/png",
                headers={"Cache-Control": "public, max-age=3600"},
            )

    @app.get("/api/preview/{key}/svg")
    def api_preview_svg(key: str) -> Response:
        _slot, d = _materialize_slot(key)
        svg_s = d.svg_string
        del d
        gc.collect()
        return Response(content=svg_s, media_type="image/svg+xml")

    @app.get("/api/preview/{key}/seamless")
    def api_preview_seamless(key: str, repeat: int = 2) -> Response:
        repeat = 3 if repeat >= 3 else 2
        _slot, d = _materialize_slot(key)
        png = render_seamless_grid_png(d.doc, repeat=repeat, tile_px=240 if repeat == 2 else 180)
        del d
        gc.collect()
        return Response(content=png, media_type="image/png")

    @app.post("/api/preview/{key}/ban_replace")
    def api_ban_and_replace(key: str) -> Dict[str, object]:
        """Permanently lock design as BANNED in SQLite and auto-generate a fresh unique replacement slot."""
        old_slot, old_design = _materialize_slot(key)
        with slot_lock:
            slot_table.pop(key, None)
        (PREVIEW_CACHE_DIR / f"{key}.png").unlink(missing_ok=True)

        registry.record_design(
            design_id=old_design.design_id,
            status="BANNED",
            structure_key=old_design.structure_key,
            dhashes=old_design.dhashes,
            pillar=old_design.pillar,
            category=old_design.category,
            sub_concept=old_design.sub_concept,
            style_engine=old_design.style_engine,
            palette_name=old_design.palette.name,
            seed=old_design.seed,
            ratio=old_design.ratio,
            fusion_pair=old_design.fusion_pair,
            drop_layout=old_design.drop_layout,
            presentation_mode=old_design.request.presentation_mode,
            text_mode=old_design.request.text_mode,
            agency_profile=old_design.request.agency_profile,
            filename_base=old_design.filename_base,
            params={
                "concept_id": old_design.request.concept_id,
                "fusion_id": old_design.request.fusion_id,
                "slide_role": old_design.request.slide_role,
                "gradient_mode": old_design.request.gradient_mode,
                "harmonic_variant": old_design.request.harmonic_variant,
            },
        )
        del old_design
        gc.collect()

        new_seed = random.SystemRandom().randint(100000, 99999999)
        new_pal = get_palette(name=None, family=old_slot.request.palette_family, rng=random.Random(new_seed))
        new_req = DesignRequest(
            concept_id=old_slot.request.concept_id,
            fusion_id=old_slot.request.fusion_id,
            style_engine=old_slot.request.style_engine,
            palette_name=new_pal.name,
            palette_family=old_slot.request.palette_family,
            ratio=old_slot.request.ratio,
            agency_profile=old_slot.request.agency_profile,
            presentation_mode=old_slot.request.presentation_mode,
            text_mode=old_slot.request.text_mode,
            drop_layout=old_slot.request.drop_layout,
            gradient_mode=old_slot.request.gradient_mode,
            seed=new_seed,
            harmonic_variant=True,
        )
        with slot_lock:
            max_slot_seq = max((s.seq_num for s in slot_table.values()), default=0)
            seq = max(registry.next_sequence_number(), max_slot_seq + 1)
            new_slot = _make_slot(new_req, seq_num=seq)
            slot_table[new_slot.key] = new_slot
        return {"banned_id": old_slot.design_id, "replacement": _serialize_slot(new_slot)}

    @app.post("/api/preview/{key}/open_inkscape")
    def api_open_in_inkscape(key: str) -> Dict[str, object]:
        """Save exact agency-sized SVG cleanly and launch Inkscape directly without freezing Studio."""
        slot, d = _materialize_slot(key)
        svg_path = PREVIEW_TMP_DIR / f"{d.filename_base}.svg"
        save_svg(d.doc, str(svg_path), include_inkscape_ns=True)
        w_px, h_px = int(round(d.doc.width)), int(round(d.doc.height))
        del d
        gc.collect()

        inkscape_bin = shutil.which("inkscape") or (
            r"C:\Program Files\Inkscape\bin\inkscape.exe"
            if os.name == "nt" and Path(r"C:\Program Files\Inkscape\bin\inkscape.exe").exists()
            else None
        )
        if not inkscape_bin:
            return {
                "launched": False,
                "svg_path": str(svg_path),
                "message": f"SVG ({w_px}×{h_px} px — {slot.agency_profile}) disimpan di {svg_path}. Silakan buka di Inkscape.",
            }
        subprocess.Popen([inkscape_bin, str(svg_path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return {
            "launched": True,
            "svg_path": str(svg_path),
            "message": f"Membuka {svg_path.name} ({w_px}×{h_px} px sesuai {slot.agency_profile}) di Inkscape!",
        }

    @app.post("/api/batch/start")
    def api_batch_start(payload: ExportBatchPayload) -> Dict[str, object]:
        if batch_runner.state.get("status") in ("running", "paused"):
            raise HTTPException(status_code=409, detail="Ekspor batch sedang berjalan")

        items: List[DesignRequest] = []
        if payload.use_gallery_items and payload.gallery_keys:
            with slot_lock:
                for k in payload.gallery_keys:
                    if k in slot_table:
                        req_copy = replace(
                            slot_table[k].request,
                            agency_profile=payload.agency_profile,
                            ratio=payload.ratio,
                            presentation_mode=payload.presentation_mode,
                            text_mode=payload.text_mode,
                            gradient_mode=payload.gradient_mode,
                            expand_strokes=payload.expand_strokes,
                        )
                        items.append(req_copy)
        if not items:
            items = _build_requests(
                count=payload.batch_size,
                mode=payload.mode,
                pillar=payload.pillar,
                category=payload.category,
                concept_id=payload.concept_id,
                fusion_id=payload.fusion_id,
                style_engine=payload.style_engine,
                palette_family=payload.palette_family,
                palette_name=payload.palette_name,
                harmonic_variant=payload.harmonic_variant,
                ratio=payload.ratio,
                agency_profile=payload.agency_profile,
                drop_layout=payload.drop_layout,
                presentation_mode=payload.presentation_mode,
                text_mode=payload.text_mode,
                gradient_mode=payload.gradient_mode,
                expand_strokes=payload.expand_strokes,
            )

        def _worker() -> None:
            batch_runner.run_batch(
                items=items,
                formats=tuple(payload.formats),
                agency_profile=payload.agency_profile,
                gradient_mode=payload.gradient_mode,
                cpu_mode=payload.cpu_mode,
                make_zip=payload.make_zip,
                slide_set_mode=payload.slide_set_mode,
            )

        t = threading.Thread(target=_worker, daemon=True)
        batch_thread["t"] = t
        t.start()
        return {"started": True, "count": len(items)}

    @app.get("/api/batch/status")
    def api_batch_status() -> Dict[str, object]:
        return dict(batch_runner.state)

    @app.get("/api/batch/download_zip")
    def api_batch_download_zip() -> FileResponse:
        zip_path_str = str(batch_runner.state.get("zip_file") or "")
        if not zip_path_str:
            raise HTTPException(status_code=404, detail="Belum ada file ZIP batch yang selesai dibuat.")
        zp = Path(zip_path_str)
        if not zp.exists():
            raise HTTPException(status_code=404, detail="File ZIP batch tidak ditemukan di disk.")
        return FileResponse(path=str(zp), filename=zp.name, media_type="application/zip")

    @app.post("/api/batch/pause")
    def api_batch_pause() -> Dict[str, object]:
        batch_runner.pause()
        return dict(batch_runner.state)

    @app.post("/api/batch/resume")
    def api_batch_resume() -> Dict[str, object]:
        batch_runner.resume()
        return dict(batch_runner.state)

    @app.post("/api/batch/cancel")
    def api_batch_cancel() -> Dict[str, object]:
        batch_runner.cancel()
        return dict(batch_runner.state)

    @app.get("/api/registry/stats")
    def api_registry_stats() -> Dict[str, object]:
        return registry.get_stats()

    @app.get("/api/registry/verify")
    def api_registry_verify() -> Dict[str, object]:
        ok, detail = registry.verify_integrity()
        return {"ok": ok, "detail": detail}

    @app.get("/api/registry/backup")
    def api_registry_backup() -> FileResponse:
        out = out_root / "registry_backup_manual.json"
        registry.export_backup_json(out)
        return FileResponse(path=str(out), filename="inkforge_registry_backup.json", media_type="application/json")

    @app.post("/api/registry/import")
    async def api_registry_import(file: UploadFile = File(...)) -> Dict[str, object]:
        raw = await file.read()
        data = json.loads(raw.decode("utf-8"))
        count = registry.import_backup_json(data)
        return {"imported": count}

    @app.post("/api/registry/recover")
    def api_registry_recover(payload: RecoverIdPayload) -> Dict[str, object]:
        rec = registry.get_design_by_id(payload.design_id.strip())
        if not rec:
            raise HTTPException(status_code=404, detail=f"Arsip ID '{payload.design_id}' tidak ditemukan di database SQLite.")
        params = rec.get("params") or {}
        req = DesignRequest(
            concept_id=params.get("concept_id"),
            fusion_id=params.get("fusion_id"),
            style_engine=str(rec["style_engine"]),
            palette_name=str(rec["palette_name"]).replace(" Variant", ""),
            ratio=str(rec["ratio"]),
            agency_profile=str(rec["agency_profile"]),
            presentation_mode=bool(rec["presentation_mode"]),
            slide_role=str(params.get("slide_role", "Content")),
            text_mode=str(rec["text_mode"]),
            drop_layout=str(rec["drop_layout"]),
            gradient_mode=str(params.get("gradient_mode", "level3")),
            harmonic_variant=bool(params.get("harmonic_variant", False)),
            seed=int(rec["seed"]),
        )
        design = generate_single_design(req, seq_num=1, explicit_design_id=str(rec["design_id"]))
        if rec.get("filename_base"):
            design.filename_base = str(rec["filename_base"])
        recover_dir = out_root / "recovered_archive"
        res = export_design_files(
            design,
            output_dir=recover_dir,
            formats=tuple(payload.formats),
            agency_profile=str(rec["agency_profile"]),
            gradient_mode=req.gradient_mode,
        )
        return {
            "recovered": True,
            "design_id": design.design_id,
            "output_dir": str(recover_dir),
            "files": res["files"],
        }

    @app.post("/api/selftest/run")
    def api_run_selftest() -> Dict[str, object]:
        script = PROJECT_ROOT / "tests" / "run_selftest.py"
        if not script.exists():
            raise HTTPException(status_code=404, detail="tests/run_selftest.py tidak ditemukan")
        proc = subprocess.run(
            [sys.executable, str(script), "--json"],
            capture_output=True,
            text=True,
            timeout=240,
            cwd=str(PROJECT_ROOT),
        )
        try:
            parsed = json.loads(proc.stdout)
        except Exception:
            parsed = {"passed": proc.returncode == 0, "raw_stdout": proc.stdout, "raw_stderr": proc.stderr}
        parsed["returncode"] = proc.returncode
        return parsed

    return app
