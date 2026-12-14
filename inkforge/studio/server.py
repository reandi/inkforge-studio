"""FastAPI Local Studio Server (127.0.0.1) for InkForge Studio.

Provides:
- Catalog API (auto-discovered 128+ concepts, 5 stylizers, 32+ fusions, 42 palettes, 7 agency profiles)
- Instant pre-curation gallery preview generation (lightweight thumbnails via resvg-py)
- Zoom inspector SVG/PNG, Seamless 2x2 & 3x3 visual tester, Open in Inkscape trigger
- Permanent Ban & Auto-Replace (locks BANNED in SQLite immediately)
- Streaming 1-per-1 Batch Export with Pause / Resume + live status polling
- Registry stats, Manual Archive ID Recovery, JSON Backup/Restore, Integrity Check
- Built-in live Self-Test runner endpoint
"""

from __future__ import annotations

import base64
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fastapi import FastAPI, File, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ..concepts import REGISTRY as CONCEPT_REGISTRY, discover_concepts
from ..core.color import CURATED_PALETTES, PALETTE_FAMILIES
from ..core.exporter_jpg import render_seamless_grid_png, render_thumbnail_png_bytes
from ..core.exporter_svg import save_svg
from ..core.generator import (
    DesignRequest,
    GeneratedDesign,
    StreamingBatchRunner,
    export_design_files,
    generate_single_design,
    generate_unique_design,
)
from ..core.geometry import DROP_LAYOUTS
from ..core.profiles import AGENCY_PROFILES, ASPECT_RATIOS
from ..core.registry import DesignRegistry, plan_round_robin_items
from ..fusion import list_fusions
from ..stylizers import list_stylizers


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = Path(__file__).resolve().parent / "static"
OUTPUT_ROOT = PROJECT_ROOT / "output"
PREVIEW_TMP_DIR = PROJECT_ROOT / "data" / "preview_svg"
PREVIEW_TMP_DIR.mkdir(parents=True, exist_ok=True)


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
    count: int = Field(default=8, ge=1, le=24)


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

    # In-memory pre-curation gallery cache (key -> GeneratedDesign)
    gallery_cache: Dict[str, GeneratedDesign] = {}
    gallery_lock = threading.Lock()
    batch_thread: Dict[str, Optional[threading.Thread]] = {"t": None}

    app = FastAPI(title="InkForge Studio", version="1.0.0")
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    def _resolve_pool(mode: str, pillar: str, category: str, concept_id: str, fusion_id: str) -> Tuple[List[Tuple[Optional[str], Optional[str]]], bool]:
        """Return list of (concept_id, fusion_id) pairs."""
        discover_concepts()
        if mode == "concept" and concept_id:
            return [(concept_id, None)], False
        if mode == "fusion" and fusion_id:
            return [(None, fusion_id)], True
        if mode == "fusion":
            return [(None, f["id"]) for f in list_fusions()], True
        if mode == "category" and category:
            items = [(c.id, None) for c in CONCEPT_REGISTRY.by_category(category)]
            if items:
                return items, False
        if mode == "pillar" and pillar:
            items = [(c.id, None) for c in CONCEPT_REGISTRY.by_pillar(pillar)]
            if items:
                return items, False
        # Default Round-Robin across all 128+ concepts
        return [(c.id, None) for c in CONCEPT_REGISTRY.all()], False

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
        pool, _ = _resolve_pool(mode, pillar, category, concept_id, fusion_id)
        tokens = [f"F:{fid}" if fid else f"C:{cid}" for cid, fid in pool]
        seed_base = random.SystemRandom().randint(1000, 999999)
        planned = plan_round_robin_items(tokens, count=count, max_per_concept=2, seed=seed_base)
        all_styles = [s["id"] for s in list_stylizers()]
        rng = random.Random(seed_base)

        reqs: List[DesignRequest] = []
        for tok in planned:
            cid = tok[2:] if tok.startswith("C:") else None
            fid = tok[2:] if tok.startswith("F:") else None
            st = rng.choice(all_styles) if style_engine == "random" else style_engine
            dl = rng.choice(DROP_LAYOUTS) if drop_layout == "random" else drop_layout
            reqs.append(DesignRequest(
                concept_id=cid,
                fusion_id=fid,
                style_engine=st,
                palette_name=palette_name or None,
                palette_family=palette_family,
                ratio=ratio,
                agency_profile=agency_profile,
                presentation_mode=presentation_mode,
                text_mode=text_mode,
                drop_layout=dl,
                gradient_mode=gradient_mode,
                expand_strokes=expand_strokes,
                harmonic_variant=harmonic_variant,
            ))
        return reqs

    def _serialize_card(key: str, d: GeneratedDesign) -> Dict[str, object]:
        thumb_png = render_thumbnail_png_bytes(d.doc, max_side=380)
        b64 = base64.b64encode(thumb_png).decode("ascii")
        return {
            "key": key,
            "design_id": d.design_id,
            "filename_base": d.filename_base,
            "pillar": d.pillar,
            "category": d.category,
            "sub_concept": d.sub_concept,
            "fusion_pair": d.fusion_pair,
            "style_engine": d.style_engine,
            "palette_name": d.palette.name,
            "palette_colors": [d.palette.bg, d.palette.primary, d.palette.secondary, d.palette.accent],
            "ratio": d.ratio,
            "drop_layout": d.drop_layout,
            "is_seamless": d.is_seamless,
            "has_copy_space": d.has_copy_space,
            "copy_space_zone": d.doc.metadata.get("copy_space_zone"),
            "width_pt": d.doc.width,
            "height_pt": d.doc.height,
            "path_count": d.doc.total_path_count(),
            "thumb_data_url": f"data:image/png;base64,{b64}",
        }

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
                {"id": p.id, "name": p.name, "description": p.description, "min_eps_kb": p.min_eps_kb}
                for p in AGENCY_PROFILES.values()
            ],
            "ratios": list(ASPECT_RATIOS),
            "drop_layouts": list(DROP_LAYOUTS),
            "batch_sizes": [10, 25, 50, 100, 250, 500],
        }

    @app.post("/api/preview/generate")
    def api_preview_generate(payload: PreviewBatchPayload) -> Dict[str, object]:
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
        cards: List[Dict[str, object]] = []
        seq = registry.next_sequence_number()
        with gallery_lock:
            gallery_cache.clear()
            for idx, r in enumerate(reqs):
                d = generate_unique_design(r, registry=registry, seq_num=seq + idx)
                key = uuid.uuid4().hex[:12]
                gallery_cache[key] = d
                cards.append(_serialize_card(key, d))
        return {"items": cards}

    @app.get("/api/preview/{key}/svg")
    def api_preview_svg(key: str) -> Response:
        with gallery_lock:
            d = gallery_cache.get(key)
        if not d:
            raise HTTPException(status_code=404, detail="Desain tidak ditemukan di galeri")
        return Response(content=d.svg_string, media_type="image/svg+xml")

    @app.get("/api/preview/{key}/seamless")
    def api_preview_seamless(key: str, repeat: int = 2) -> Response:
        repeat = 3 if repeat >= 3 else 2
        with gallery_lock:
            d = gallery_cache.get(key)
        if not d:
            raise HTTPException(status_code=404, detail="Desain tidak ditemukan di galeri")
        png = render_seamless_grid_png(d.doc, repeat=repeat, tile_px=260 if repeat == 2 else 200)
        return Response(content=png, media_type="image/png")

    @app.post("/api/preview/{key}/ban_replace")
    def api_ban_and_replace(key: str) -> Dict[str, object]:
        """Permanently lock design as BANNED in SQLite and auto-generate a fresh unique replacement."""
        with gallery_lock:
            old = gallery_cache.pop(key, None)
        if not old:
            raise HTTPException(status_code=404, detail="Desain tidak ditemukan")

        registry.record_design(
            design_id=old.design_id,
            status="BANNED",
            structure_key=old.structure_key,
            dhashes=old.dhashes,
            pillar=old.pillar,
            category=old.category,
            sub_concept=old.sub_concept,
            style_engine=old.style_engine,
            palette_name=old.palette.name,
            seed=old.seed,
            ratio=old.ratio,
            fusion_pair=old.fusion_pair,
            drop_layout=old.drop_layout,
            presentation_mode=old.request.presentation_mode,
            text_mode=old.request.text_mode,
            agency_profile=old.request.agency_profile,
            filename_base=old.filename_base,
        )

        # Auto-replace with same category/concept parameters but guaranteed fresh seed
        new_req = DesignRequest(
            concept_id=old.request.concept_id,
            fusion_id=old.request.fusion_id,
            style_engine=old.request.style_engine,
            palette_name=None,
            palette_family=old.request.palette_family,
            ratio=old.request.ratio,
            agency_profile=old.request.agency_profile,
            presentation_mode=old.request.presentation_mode,
            text_mode=old.request.text_mode,
            drop_layout=old.request.drop_layout,
            gradient_mode=old.request.gradient_mode,
            harmonic_variant=True,
        )
        seq = registry.next_sequence_number() + len(gallery_cache) + 1
        replacement = generate_unique_design(new_req, registry=registry, seq_num=seq)
        new_key = uuid.uuid4().hex[:12]
        with gallery_lock:
            gallery_cache[new_key] = replacement
        return {"banned_id": old.design_id, "replacement": _serialize_card(new_key, replacement)}

    @app.post("/api/preview/{key}/open_inkscape")
    def api_open_in_inkscape(key: str) -> Dict[str, object]:
        """Save SVG cleanly and launch Inkscape directly without freezing Studio."""
        with gallery_lock:
            d = gallery_cache.get(key)
        if not d:
            raise HTTPException(status_code=404, detail="Desain tidak ditemukan")
        svg_path = PREVIEW_TMP_DIR / f"{d.filename_base}.svg"
        save_svg(d.doc, str(svg_path), include_inkscape_ns=True)
        inkscape_bin = shutil.which("inkscape") or (
            r"C:\Program Files\Inkscape\bin\inkscape.exe"
            if os.name == "nt" and Path(r"C:\Program Files\Inkscape\bin\inkscape.exe").exists()
            else None
        )
        if not inkscape_bin:
            return {
                "launched": False,
                "svg_path": str(svg_path),
                "message": f"SVG disimpan di {svg_path}. Binary Inkscape tidak terdeteksi di PATH — silakan buka file SVG tersebut di Inkscape.",
            }
        subprocess.Popen([inkscape_bin, str(svg_path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return {
            "launched": True,
            "svg_path": str(svg_path),
            "message": f"Berhasil membuka {svg_path.name} di Inkscape!",
        }

    @app.post("/api/batch/start")
    def api_batch_start(payload: ExportBatchPayload) -> Dict[str, object]:
        if batch_runner.state.get("status") in ("running", "paused"):
            raise HTTPException(status_code=409, detail="Ekspor batch sedang berjalan")

        items: List[DesignRequest] = []
        if payload.use_gallery_items and payload.gallery_keys:
            with gallery_lock:
                for k in payload.gallery_keys:
                    if k in gallery_cache:
                        items.append(gallery_cache[k].request)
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
        """Separate manual 'Pulihkan dari Arsip ID' recovery endpoint (does not allow duplicate normal generation)."""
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
        """Run automated self-test suite directly from the Studio UI."""
        script = PROJECT_ROOT / "tests" / "run_selftest.py"
        if not script.exists():
            raise HTTPException(status_code=404, detail="tests/run_selftest.py tidak ditemukan")
        proc = subprocess.run(
            [sys.executable, str(script), "--json"],
            capture_output=True,
            text=True,
            timeout=180,
            cwd=str(PROJECT_ROOT),
        )
        try:
            parsed = json.loads(proc.stdout)
        except Exception:
            parsed = {"passed": proc.returncode == 0, "raw_stdout": proc.stdout, "raw_stderr": proc.stderr}
        parsed["returncode"] = proc.returncode
        return parsed

    return app
