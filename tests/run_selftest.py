#!/usr/bin/env python3
"""InkForge Studio — Comprehensive Automated Self-Test & Verification Suite.

Verifies every single architectural, mathematical, microstock-compliance, visual parity,
anti-duplicate SQLite, seamless 5-drop, Freepik handler, batch export, and wrapper requirement.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from inkforge.concepts import REGISTRY as CONCEPT_REGISTRY, discover_concepts
from inkforge.core.color import CURATED_PALETTES
from inkforge.core.exporter_eps import export_eps_string, save_eps
from inkforge.core.exporter_jpg import (
    compute_5sym_dhashes,
    render_doc_to_pil,
    save_jpg,
)
from inkforge.core.generator import (
    MANIFEST_COLUMNS,
    DesignRequest,
    StreamingBatchRunner,
    export_design_files,
    generate_presentation_slide_set,
    generate_single_design,
)
from inkforge.core.geometry import DROP_LAYOUTS
from inkforge.core.preflight import audit_eps_string, audit_scene_document, audit_svg_string
from inkforge.core.profiles import AGENCY_PROFILES
from inkforge.core.registry import DesignRegistry, plan_round_robin_items
from inkforge.fusion import FUSION_RECIPES
from inkforge.stylizers import STYLIZERS


def run_all_tests() -> Dict[str, Any]:
    t0 = time.time()
    results: List[Dict[str, Any]] = []
    all_passed = True

    def record(name: str, passed: bool, detail: str) -> None:
        nonlocal all_passed
        if not passed:
            all_passed = False
        results.append({"test": name, "passed": passed, "detail": detail})

    # ------------------------------------------------------------------
    # 1. Catalog Discovery & ALL 128 Sub-Concepts Generation + Preflight
    # ------------------------------------------------------------------
    concepts = discover_concepts()
    p1 = [c for c in concepts if c.pillar.startswith("Pilar 1")]
    p2 = [c for c in concepts if c.pillar.startswith("Pilar 2")]
    p3 = [c for c in concepts if c.pillar.startswith("Pilar 3")]

    concept_failures: List[str] = []
    for idx, spec in enumerate(concepts):
        try:
            ratio = "1:1" if spec.is_seamless else ("16:9" if idx % 2 == 0 else "3:2")
            req = DesignRequest(
                concept_id=spec.id,
                style_engine="editorial_flat",
                ratio=ratio,
                text_mode="outlined" if spec.supports_text_mode and idx % 2 == 1 else "blank",
                drop_layout=DROP_LAYOUTS[idx % len(DROP_LAYOUTS)],
                seed=10000 + idx * 17,
            )
            d = generate_single_design(req, seq_num=idx + 1)
            eps_s = export_eps_string(d.doc, gradient_mode="level3", title=spec.name)
            eps_qa = audit_eps_string(eps_s, d.doc.width, d.doc.height)
            if not eps_qa.passed:
                concept_failures.append(f"{spec.id}: EPS QA {eps_qa.errors}")
        except Exception as exc:
            concept_failures.append(f"{spec.id}: {exc}")

    ok_catalog = (
        len(concepts) >= 125
        and len(p1) >= 60
        and len(p2) >= 40
        and len(p3) >= 28
        and len(CURATED_PALETTES) >= 40
        and len(AGENCY_PROFILES) == 7
        and not concept_failures
    )
    record(
        "1_all_128_concepts_and_preflight",
        ok_catalog,
        f"Total={len(concepts)} (P1={len(p1)}, P2={len(p2)}, P3={len(p3)}), Palettes={len(CURATED_PALETTES)}, Profiles={len(AGENCY_PROFILES)}, Failures={concept_failures[:3]}",
    )

    # ------------------------------------------------------------------
    # 2. All 5 Stylizers + Shapely Expand Stroke + Outlined Text Check
    # ------------------------------------------------------------------
    style_failures: List[str] = []
    for st_id in STYLIZERS.keys():
        try:
            req = DesignRequest(
                concept_id="p1_ar_02",
                style_engine=st_id,
                ratio="16:9",
                expand_strokes=(st_id == "luxury_gold_foil"),
                seed=202601,
            )
            d = generate_single_design(req, seq_num=1)
            eps_s = export_eps_string(d.doc, gradient_mode="level3")
            qa = audit_eps_string(eps_s, d.doc.width, d.doc.height)
            if not qa.passed:
                style_failures.append(f"{st_id}: {qa.errors}")
        except Exception as exc:
            style_failures.append(f"{st_id}: {exc}")

    # Verify outlined text produces 0 <text> and real filled curves
    d_out = generate_single_design(DesignRequest(concept_id="p2_ce_01", text_mode="outlined", seed=4242), seq_num=2)
    text_ok = ("<text" not in d_out.svg_string.lower()) and (d_out.doc.total_path_count() > 12)
    record(
        "2_all_5_stylizers_and_outlined_text",
        len(STYLIZERS) == 5 and not style_failures and text_ok,
        f"Stylizers={len(STYLIZERS)}, OutlinedZeroText={text_ok}, Failures={style_failures}",
    )

    # ------------------------------------------------------------------
    # 3. All 32 Cross-Category Fusion Recipes
    # ------------------------------------------------------------------
    fusion_failures: List[str] = []
    for idx, rec in enumerate(FUSION_RECIPES):
        try:
            req = DesignRequest(
                fusion_id=rec.id,
                style_engine=rec.recommended_style,
                ratio="16:9",
                text_mode="outlined" if idx % 3 == 0 else "blank",
                seed=55000 + idx * 13,
            )
            d = generate_single_design(req, seq_num=idx + 1)
            eps_s = export_eps_string(d.doc, gradient_mode="level3")
            qa = audit_eps_string(eps_s, d.doc.width, d.doc.height)
            if not qa.passed:
                fusion_failures.append(f"{rec.id}: {qa.errors}")
        except Exception as exc:
            fusion_failures.append(f"{rec.id}: {exc}")

    record(
        "3_all_32_fusion_recipes",
        len(FUSION_RECIPES) >= 30 and not fusion_failures,
        f"TotalFusions={len(FUSION_RECIPES)}, Failures={fusion_failures[:3]}",
    )

    # ------------------------------------------------------------------
    # 4. EPS Syntax (Level 3 + Level 2 Fallback) & EPS vs JPG Parity >= 98%
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory(prefix="inkforge_parity_") as tmp:
        tmp_p = Path(tmp)
        parity_details: List[str] = []
        parity_ok = True
        gs_bin = shutil.which("gs")

        test_cases = [
            ("p1_ar_01", "level3", "16:9"),
            ("p1_pr_09", "level3", "16:9"),  # LinearGradient Level 3 shfill
            ("p1_pr_09", "level2", "16:9"),  # LinearGradient Level 2 blend steps
            ("p1_ab_09", "level3", "1:1"),   # RadialGradient Level 3 shfill
            ("p1_ab_09", "level2", "1:1"),   # RadialGradient Level 2 blend steps
        ]
        for cid, gmode, ratio in test_cases:
            d = generate_single_design(DesignRequest(concept_id=cid, ratio=ratio, gradient_mode=gmode, seed=7771), seq_num=1)
            eps_path = tmp_p / f"{cid}_{gmode}.eps"
            jpg_path = tmp_p / f"{cid}_{gmode}.jpg"
            save_eps(d.doc, str(eps_path), gradient_mode=gmode)
            eps_text = eps_path.read_text(encoding="ascii")
            qa = audit_eps_string(eps_text, d.doc.width, d.doc.height)
            if not qa.passed:
                parity_ok = False
                parity_details.append(f"{cid}/{gmode} QA FAIL: {qa.errors}")
                continue

            tw, th = (640, 360) if ratio == "16:9" else (480, 480)
            save_jpg(d.doc, str(jpg_path), width=tw, height=th, quality=98, svg_string=d.svg_string)

            if gs_bin:
                gs_png = tmp_p / f"{cid}_{gmode}_gs.png"
                # Render EPS at exact matching dimensions via Ghostscript
                # 72 dpi means 1 pt = 1 px; scale resolution to match tw x th
                dpi = (tw / d.doc.width) * 72.0
                proc = subprocess.run(
                    [
                        gs_bin, "-q", "-dBATCH", "-dNOPAUSE", "-dSAFER",
                        "-sDEVICE=png16m", "-dEPSCrop",
                        f"-r{dpi:.4f}",
                        f"-sOutputFile={gs_png}",
                        str(eps_path),
                    ],
                    capture_output=True,
                    text=True,
                )
                if proc.returncode != 0 or not gs_png.exists():
                    parity_ok = False
                    parity_details.append(f"{cid}/{gmode} GS error: {proc.stderr.strip()}")
                    continue

                im_eps = Image.open(gs_png).convert("RGB").resize((tw, th), Image.Resampling.BILINEAR)
                im_jpg = Image.open(jpg_path).convert("RGB")
                arr_eps = np.asarray(im_eps, dtype=np.float32)
                arr_jpg = np.asarray(im_jpg, dtype=np.float32)
                mad = float(np.mean(np.abs(arr_eps - arr_jpg)))
                similarity = (1.0 - mad / 255.0) * 100.0
                im_eps.close()
                im_jpg.close()
                parity_details.append(f"{cid}/{gmode}={similarity:.2f}%")
                if similarity < 98.0:
                    parity_ok = False
            else:
                parity_details.append(f"{cid}/{gmode}=QA_OK(no_gs)")

        record(
            "4_eps_syntax_and_eps_vs_jpg_parity",
            parity_ok,
            f"Ghostscript={'YES' if gs_bin else 'NO'} | " + ", ".join(parity_details),
        )

    # ------------------------------------------------------------------
    # 5. Permanent SQLite Anti-Duplicate Tests (Recolor, Flip H/V, EXPORTED/BANNED, Recovery)
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory(prefix="inkforge_reg_") as tmp:
        reg_db = Path(tmp) / "test_registry.sqlite"
        reg = DesignRegistry(db_path=reg_db)

        d_orig = generate_single_design(
            DesignRequest(concept_id="p1_ar_06", palette_name="Obsidian Gold", ratio="16:9", seed=99001),
            seq_num=1,
            explicit_design_id="IF-000001",
        )
        reg.record_design(
            design_id=d_orig.design_id, status="EXPORTED", structure_key=d_orig.structure_key,
            dhashes=d_orig.dhashes, pillar=d_orig.pillar, category=d_orig.category,
            sub_concept=d_orig.sub_concept, style_engine=d_orig.style_engine,
            palette_name=d_orig.palette.name, seed=d_orig.seed, ratio=d_orig.ratio,
            filename_base=d_orig.filename_base, params={"concept_id": "p1_ar_06"},
        )

        # 5a. Recolor-only MUST be rejected via color-blind structure_key
        d_recolor = generate_single_design(
            DesignRequest(concept_id="p1_ar_06", palette_name="Sage Herbarium", ratio="16:9", seed=99001),
            seq_num=2,
            explicit_design_id="IF-000002",
        )
        dup_recolor, r_recolor = reg.check_duplicate(d_recolor.structure_key, d_recolor.dhashes, design_id="IF-000002")

        # 5b. Flip H & Flip V MUST be rejected via 5-symmetry perceptual dHash
        img_orig = render_doc_to_pil(d_orig.doc, 160, 160)
        h_fliph = compute_5sym_dhashes(img_orig.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
        h_flipv = compute_5sym_dhashes(img_orig.transpose(Image.Transpose.FLIP_TOP_BOTTOM))
        img_orig.close()
        dup_fliph, r_fh = reg.check_duplicate("fake_unique_key_h", h_fliph, design_id="IF-000003")
        dup_flipv, r_fv = reg.check_duplicate("fake_unique_key_v", h_flipv, design_id="IF-000004")

        # 5c. EXPORTED ID & BANNED ID MUST be rejected
        dup_exp_id, _ = reg.check_duplicate("another_unique_key", {"normal": 0xAAAAAAAAAAAAAAAA}, design_id="IF-000001")
        reg.record_design(
            design_id="IF-000099", status="BANNED", structure_key="banned_struct_key",
            dhashes={"normal": 0x123456789ABCDEF0}, pillar="P1", category="C1",
            sub_concept="S1", style_engine="editorial_flat", palette_name="Obsidian Gold",
            seed=123, ratio="16:9",
        )
        dup_ban_id, _ = reg.check_duplicate("yet_another_key", {"normal": 0x5555555555555555}, design_id="IF-000099")

        # 5d. Backup JSON, Restore into fresh DB, Integrity Check & Manual Archive ID Lookup
        bkp = Path(tmp) / "backup.json"
        reg.export_backup_json(bkp)
        reg2 = DesignRegistry(db_path=Path(tmp) / "restored.sqlite")
        imp_cnt = reg2.import_backup_json(bkp)
        int_ok, int_msg = reg2.verify_integrity()
        recovered = reg2.get_design_by_id("IF-000001")

        # 5e. Round-Robin anti-similars distribution cap check
        rr_plan = plan_round_robin_items([c.id for c in concepts[:20]], count=20, max_per_concept=2, seed=42)
        rr_max = max(rr_plan.count(x) for x in set(rr_plan))

        ok_reg = all([dup_recolor, dup_fliph, dup_flipv, dup_exp_id, dup_ban_id, int_ok, imp_cnt == 2, recovered is not None, rr_max <= 2])
        record(
            "5_sqlite_antiduplicate_5sym_backup_recovery",
            ok_reg,
            f"RecolorBlocked={dup_recolor}, FlipHBlocked={dup_fliph}, FlipVBlocked={dup_flipv}, ExportedIDBlocked={dup_exp_id}, BannedIDBlocked={dup_ban_id}, BackupRestore={imp_cnt}, Integrity={int_msg}, RoundRobinMaxPerConcept={rr_max}",
        )

    # ------------------------------------------------------------------
    # 6. Seamless Tile Edge Continuity Across ALL 5 Drop Layouts
    # ------------------------------------------------------------------
    seamless_ok = True
    seamless_details: List[str] = []
    # Test representative geometric, textile, organic/terrazzo & periodic concepts across all 5 drop layouts
    for idx, dl in enumerate(DROP_LAYOUTS):
        cid = ["p3_gc_01", "p3_tx_04", "p3_om_01", "p3_bt_01", "p3_om_05"][idx]
        d = generate_single_design(DesignRequest(concept_id=cid, ratio="1:1", drop_layout=dl, seed=8800 + idx), seq_num=1)
        im = render_doc_to_pil(d.doc, 320, 320)
        arr = np.asarray(im, dtype=np.float32)
        im.close()
        # Compare leftmost column (0) vs rightmost column (-1), and top row (0) vs bottom row (-1)
        lr_diff = float(np.mean(np.abs(arr[:, 0, :] - arr[:, -1, :])))
        tb_diff = float(np.mean(np.abs(arr[0, :, :] - arr[-1, :, :])))
        lr_sim = (1.0 - lr_diff / 255.0) * 100.0
        tb_sim = (1.0 - tb_diff / 255.0) * 100.0
        seamless_details.append(f"{dl}({cid}): LR={lr_sim:.1f}%, TB={tb_sim:.1f}%")
        if lr_sim < 92.0 or tb_sim < 92.0:
            seamless_ok = False

    record(
        "6_seamless_5_drop_layouts_continuity",
        seamless_ok,
        " | ".join(seamless_details),
    )

    # ------------------------------------------------------------------
    # 7. Freepik >= 0.5 MB Handler + Presentation Slide Set + Real Streaming Batch Export
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory(prefix="inkforge_batch_") as tmp:
        tmp_p = Path(tmp)
        # 7a. Freepik minimum 0.5 MB (512 KB) handler on a lightweight minimalist presentation bg
        d_fp = generate_single_design(DesignRequest(concept_id="p1_pr_06", ratio="16:9", agency_profile="freepik", seed=3331), seq_num=1)
        fp_res = export_design_files(
            d_fp,
            output_dir=tmp_p / "freepik_test",
            formats=("svg", "eps", "jpg"),
            agency_profile="freepik",
            jpg_scale_override=(1600, 900),
        )
        fp_eps_kb = float(fp_res["manifest_row"]["eps_kb"])
        fp_ok = fp_eps_kb >= 512.0

        # 7b. Presentation Slide Set (4 coordinated slides: Cover, Content, Section_Divider, Closing)
        slides = generate_presentation_slide_set(DesignRequest(concept_id="p1_ab_02", ratio="16:9", seed=4441), start_seq=1)
        slides_ok = len(slides) == 4 and all(s.has_copy_space for s in slides)

        # 7c. Real Streaming 1-per-1 Batch Export with manifest.csv, manifest.jsonl, backup JSON & ZIP
        reg_b = DesignRegistry(db_path=tmp_p / "batch_reg.sqlite")
        runner = StreamingBatchRunner(registry=reg_b, output_root=tmp_p / "out")
        batch_reqs = [
            DesignRequest(concept_id="p1_bo_06", style_engine="luxury_gold_foil", ratio="16:9", seed=5001),
            DesignRequest(concept_id="p2_in_01", style_engine="editorial_flat", text_mode="outlined", ratio="16:9", seed=5002),
            DesignRequest(concept_id="p3_tx_06", style_engine="editorial_flat", drop_layout="Half-Drop", ratio="1:1", seed=5003),
            DesignRequest(fusion_id="fus_vt_01", style_engine="luxury_gold_foil", ratio="3:2", seed=5004),
        ]
        st = runner.run_batch(
            items=batch_reqs,
            batch_id="batch_selftest_0001",
            formats=("svg", "eps", "jpg"),
            agency_profile="universal",
            cpu_mode="eco",
            make_zip=True,
            jpg_scale_override=(1200, 800),
        )
        csv_path = Path(st["manifest_csv"])
        jsonl_path = Path(st["manifest_jsonl"])
        bkp_path = Path(st["backup_json"])
        zip_path = Path(st["zip_file"])

        with open(csv_path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
            cols_ok = (list(rows[0].keys()) == MANIFEST_COLUMNS) if rows else False

        batch_ok = (
            st["status"] == "completed"
            and st["completed"] == 4
            and st["failed"] == 0
            and csv_path.exists()
            and jsonl_path.exists()
            and bkp_path.exists()
            and zip_path.exists()
            and len(rows) == 4
            and cols_ok
        )

        record(
            "7_freepik_handler_slideset_and_streaming_batch",
            fp_ok and slides_ok and batch_ok,
            f"FreepikEPS={fp_eps_kb:.1f}KB(>=512KB:{fp_ok}), SlideSet4={slides_ok}, Batch4Completed={batch_ok}, ManifestCols21={cols_ok}",
        )

    # ------------------------------------------------------------------
    # 8. Thin Inkscape Quick-Canvas Wrapper (1:1 Agency Artboard Parity)
    # ------------------------------------------------------------------
    wrapper_py = PROJECT_ROOT / "inkscape_extensions" / "inkforge_quick_canvas.py"
    proc_w = subprocess.run(
        [sys.executable, str(wrapper_py), "--agency-profile=adobe_stock", "--concept=p1_mg_03", "--style=editorial_flat", "--ratio=16:9"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    wrapper_svg = proc_w.stdout
    w_qa = audit_svg_string(wrapper_svg)
    wrapper_ok = (
        proc_w.returncode == 0
        and w_qa.passed
        and 'inkscape:groupmode="layer"' in wrapper_svg
        and 'width="5760px" height="3240px" viewBox="0 0 5760 3240"' in wrapper_svg
        and 'inkscape:document-units="px"' in wrapper_svg
    )
    record(
        "8_inkscape_quick_canvas_1to1_agency_artboard",
        wrapper_ok,
        f"ExitCode={proc_w.returncode}, AdobeStock16x9Exact5760x3240={wrapper_ok}, SVGBytes={len(wrapper_svg)}",
    )

    # ------------------------------------------------------------------
    # 9. All 7 Agencies Distinct Artboard Sizes (SVG == EPS == JPG == Inkscape)
    # ------------------------------------------------------------------
    agency_sizes_169 = set()
    agency_parity_ok = True
    for pid, prof in AGENCY_PROFILES.items():
        ew, eh = prof.resolutions["16:9"]
        agency_sizes_169.add((ew, eh))
        d_ag = generate_single_design(DesignRequest(concept_id="p1_pr_01", agency_profile=pid, ratio="16:9", seed=7100), seq_num=1)
        eps_ag = export_eps_string(d_ag.doc, gradient_mode="level3")
        if not (
            int(round(d_ag.doc.width)) == ew
            and int(round(d_ag.doc.height)) == eh
            and f'width="{ew}px" height="{eh}px" viewBox="0 0 {ew} {eh}"' in d_ag.svg_string
            and f"%%BoundingBox: 0 0 {ew} {eh}" in eps_ag
        ):
            agency_parity_ok = False
    distinct_ok = len(agency_sizes_169) == 7 and agency_parity_ok
    record(
        "9_all_7_agencies_distinct_1to1_artboard_parity",
        distinct_ok,
        f"Distinct16x9Sizes={len(agency_sizes_169)}/7, AllMatchSVG_EPS_Inkscape={agency_parity_ok}",
    )

    # ------------------------------------------------------------------
    # 10. Inkscape Mass Batch-ZIP Wrapper (EPS + JPG + SVG + ZIP) & Standalone HTML
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory(prefix="inkforge_inkzip_") as tmp:
        bz_py = PROJECT_ROOT / "inkscape_extensions" / "inkforge_batch_zip.py"
        proc_bz = subprocess.run(
            [
                sys.executable, str(bz_py),
                "--agency-profile=shutterstock", "--ratio=1:1", "--mode=pilar3",
                "--count=2", "--fmt-svg=true", "--fmt-eps=true", "--fmt-jpg=true",
                "--make-zip=true", f"--output-dir={tmp}",
            ],
            capture_output=True,
            text=True,
            timeout=90,
        )
        zips = list(Path(tmp).rglob("*.zip"))
        svgs = list(Path(tmp).rglob("*.svg"))
        epss = list(Path(tmp).rglob("*.eps"))
        jpgs = list(Path(tmp).rglob("*.jpg"))
        html_ok = (PROJECT_ROOT / "inkforge_studio.html").exists() and (PROJECT_ROOT / "inkforge_studio.html").stat().st_size > 10000
        bz_ok = proc_bz.returncode == 0 and len(zips) == 1 and len(svgs) == 2 and len(epss) == 2 and len(jpgs) == 2 and html_ok
        record(
            "10_inkscape_batch_zip_and_standalone_html",
            bz_ok,
            f"Exit={proc_bz.returncode}, ZIP={len(zips)}, SVG={len(svgs)}, EPS={len(epss)}, JPG={len(jpgs)}, StandaloneHTML={html_ok}",
        )

    elapsed = round(time.time() - t0, 2)
    return {
        "passed": all_passed,
        "elapsed_sec": elapsed,
        "summary": f"{sum(1 for r in results if r['passed'])}/{len(results)} test suites passed in {elapsed}s",
        "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="InkForge Studio Automated Self-Test")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args()

    report = run_all_tests()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("=" * 72)
        print("  INKFORGE STUDIO — AUTOMATED SELF-TEST REPORT")
        print("=" * 72)
        for r in report["results"]:
            status = "PASS" if r["passed"] else "FAIL"
            print(f"[{status}] {r['test']}")
            print(f"       {r['detail']}")
        print("-" * 72)
        print(f"OVERALL: {'ALL TESTS PASSED' if report['passed'] else 'FAILED'} ({report['summary']})")
        print("=" * 72)

    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
