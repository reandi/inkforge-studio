#!/usr/bin/env python3
"""Regression & Full Verification Suite for InkForge Studio (Part A & Part B Audit Fixes).

Covers:
1. FastAPI TestClient regression:
   - Generate 10 previews -> ban_replace on item #3 (IF-000003) -> batch export 5 designs with make_zip=True
   - Verify 5/5 completed (failed == 0), zero design_id collisions
   - Verify GET /api/batch/download_zip returns valid ZIP (testzip() is None)
   - Verify GET /api/preview/{key}/seamless preserves non-square aspect ratio (16:9 != square)
   - Verify harmonic_variant persisted in SQLite params_json & restored via /api/registry/recover
   - Verify slide_set_mode checks registry for duplicates/IDs cleanly
   - Verify explicit SQLite connection closing (zero FD leak)
2. Standalone inkforge_studio.html full matrix via Node.js + Ghostscript + zipfile.testzip():
   - All 20 concepts x 5 stylizers = 100 combinations
   - Zero undefined/NaN in SVG/EPS, exact Sutherland-Hodgman polygon bounds [0, W] x [0, H]
   - All 100 EPS validated via Ghostscript (gs -dBATCH -dNOPAUSE -dSAFER -sDEVICE=nullpage)
   - Pure-JS createZipBlob() archive validated via Python zipfile.ZipFile.testzip()
"""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from inkforge.core.generator import DesignRequest, generate_presentation_slide_set
from inkforge.core.registry import DesignRegistry
from inkforge.studio.server import create_app


def test_registry_sequence_and_fd_cleanup() -> None:
    with tempfile.TemporaryDirectory(prefix="inkforge_reg_audit_") as tmp:
        db_path = Path(tmp) / "audit.sqlite"
        reg = DesignRegistry(db_path=db_path)

        # Insert sparse BANNED ID IF-000003 (only 1 row in table, COUNT(*)+1 would have returned 2!)
        reg.record_design(
            design_id="IF-000003",
            status="BANNED",
            structure_key="sk_sparse_03",
            dhashes={"normal": 0x1111222233334444},
            pillar="P1", category="C1", sub_concept="S1",
            style_engine="editorial_flat", palette_name="Obsidian Gold",
            seed=101, ratio="16:9",
            params={"concept_id": "p1_ab_01", "harmonic_variant": True},
        )
        nxt = reg.next_sequence_number()
        assert nxt == 4, f"Expected next_sequence_number() == 4 after sparse IF-000003, got {nxt}"

        # Verify slide_set_mode checks registry and avoids IF-000003 collision
        slides = generate_presentation_slide_set(
            DesignRequest(concept_id="p1_ab_02", ratio="16:9", seed=777, harmonic_variant=True),
            start_seq=1,
            registry=reg,
        )
        assert len(slides) == 4
        ids = [s.design_id for s in slides]
        assert "IF-000003" not in ids, f"Slide set collided with BANNED IF-000003: {ids}"
        assert ids == ["IF-000004", "IF-000005", "IF-000006", "IF-000007"], f"Unexpected slide IDs: {ids}"

        # Check no SQLite file descriptor leak across 60 repeated operations
        fd_dir = Path("/proc/self/fd")
        if fd_dir.exists():
            before = len(list(fd_dir.iterdir()))
            for _ in range(60):
                _ = reg.next_sequence_number()
                _ = reg.get_stats()
            after = len(list(fd_dir.iterdir()))
            assert after - before <= 3, f"Possible SQLite FD leak: before={before}, after={after}"

    print("[PASS] test_registry_sequence_and_fd_cleanup")


def test_fastapi_ban_replace_and_batch_zip() -> None:
    with tempfile.TemporaryDirectory(prefix="inkforge_api_reg_") as tmp:
        tmp_p = Path(tmp)
        app = create_app(db_path=tmp_p / "reg.sqlite", output_root=tmp_p / "out")
        client = TestClient(app)

        # 1. Generate 10 previews (16:9, harmonic_variant=True)
        r_prev = client.post(
            "/api/preview/generate",
            json={
                "mode": "round_robin",
                "count": 10,
                "ratio": "16:9",
                "agency_profile": "shutterstock",
                "harmonic_variant": True,
            },
        )
        assert r_prev.status_code == 200, r_prev.text
        items = r_prev.json()["items"]
        assert len(items) == 10
        assert items[2]["design_id"] == "IF-000003", f"Expected item #3 to be IF-000003, got {items[2]['design_id']}"

        # 2. Verify seamless preview preserves 16:9 aspect ratio (NOT squashed into a square)
        key0 = items[0]["key"]
        r_seam = client.get(f"/api/preview/{key0}/seamless?repeat=2")
        assert r_seam.status_code == 200
        with Image.open(io.BytesIO(r_seam.content)) as im:
            sw, sh = im.size
            ratio_actual = sw / max(1, sh)
            assert abs(ratio_actual - (16.0 / 9.0)) < 0.05, f"Expected ~16:9 seamless preview, got {sw}x{sh} ({ratio_actual:.2f})"

        # 3. Call ban_replace on item #3 (IF-000003)
        key3 = items[2]["key"]
        r_ban = client.post(f"/api/preview/{key3}/ban_replace")
        assert r_ban.status_code == 200, r_ban.text
        ban_data = r_ban.json()
        assert ban_data["banned_id"] == "IF-000003"
        repl_key = ban_data["replacement"]["key"]
        assert repl_key != key3

        # 4. Run batch export of 5 designs (including replacement slot) with make_zip=True
        batch_keys = [items[0]["key"], items[1]["key"], repl_key, items[3]["key"], items[4]["key"]]
        r_start = client.post(
            "/api/batch/start",
            json={
                "use_gallery_items": True,
                "gallery_keys": batch_keys,
                "agency_profile": "shutterstock",
                "ratio": "16:9",
                "formats": ["svg", "eps"],
                "gradient_mode": "level2",
                "make_zip": True,
                "cpu_mode": "fast",
            },
        )
        assert r_start.status_code == 200, r_start.text

        # Poll until batch finishes
        st = {}
        for _ in range(180):
            st = client.get("/api/batch/status").json()
            if st.get("status") in ("completed", "canceled"):
                break
            time.sleep(0.15)
        assert st.get("status") == "completed", f"Batch did not complete: {st}"
        assert st.get("completed") == 5, f"Expected 5 completed, got {st}"
        assert st.get("failed") == 0, f"Expected 0 failed, got {st}"

        # 5. Verify GET /api/batch/download_zip returns valid ZIP
        r_zip = client.get("/api/batch/download_zip")
        assert r_zip.status_code == 200, r_zip.text
        with zipfile.ZipFile(io.BytesIO(r_zip.content), "r") as zf:
            bad = zf.testzip()
            assert bad is None, f"Corrupt file in batch ZIP: {bad}"
            names = zf.namelist()
            assert sum(1 for n in names if n.endswith(".svg")) == 5
            assert sum(1 for n in names if n.endswith(".eps")) == 5
            assert "manifest.csv" in names

        # 6. Verify harmonic_variant persisted in SQLite & recoverable via /api/registry/recover
        reg_check = DesignRegistry(db_path=tmp_p / "reg.sqlite")
        stats = reg_check.get_stats()
        assert stats["exported_count"] == 5 and stats["banned_count"] == 1
        exported_id = next(r["design_id"] for r in stats["recent"] if r["status"] == "EXPORTED")
        rec = reg_check.get_design_by_id(exported_id)
        assert rec is not None and rec["params"].get("harmonic_variant") is True
        r_rec = client.post("/api/registry/recover", json={"design_id": exported_id, "formats": ["svg", "eps"]})
        assert r_rec.status_code == 200 and r_rec.json()["recovered"] is True

    print("[PASS] test_fastapi_ban_replace_and_batch_zip (5/5 batch after ban IF-000003, failed=0, ZIP valid, 16:9 seamless ratio preserved)")


def test_standalone_html_100_combos_gs_zip() -> None:
    html_path = PROJECT_ROOT / "inkforge_studio.html"
    assert html_path.exists(), "inkforge_studio.html missing"
    gs_bin = shutil.which("gs")
    node_bin = shutil.which("node")
    assert gs_bin, "Ghostscript (gs) required for EPS validation"
    assert node_bin, "Node.js required for standalone HTML verification"

    with tempfile.TemporaryDirectory(prefix="inkforge_html_test_") as tmp:
        tmp_p = Path(tmp)
        eps_dir = tmp_p / "eps"
        eps_dir.mkdir()
        zip_out = tmp_p / "standalone_test.zip"

        # Node harness that executes inkforge_studio.html's actual <script> code in a lightweight DOM shim,
        # runs all 20 concepts x 5 stylizers = 100 combinations, checks SVG/EPS bounds, writes all 100 EPS,
        # and builds a real ZIP using createZipBlob().
        node_script = r"""
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const htmlPath = process.argv[2];
const epsDir = process.argv[3];
const zipOut = process.argv[4];

const html = fs.readFileSync(htmlPath, "utf8");
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) throw new Error("No <script> found in inkforge_studio.html");
let code = m[1];

// Expose internal functions at end of IIFE for verification without modifying source
const inject = `
globalThis.__EXPORTS__ = { AGENCIES, PALETTES, CONCEPTS, Scene, buildScene, createZipBlob, clipPolygonSH };
`;
code = code.replace(/saveLocks\(\);\s*updateDimBadge\(\);\s*syncPreviewBtn\(\);/, inject + "\nsaveLocks(); updateDimBadge(); syncPreviewBtn();");

// Minimal DOM & Browser shim
const makeEl = (id = "") => ({
  id, value: id === "sel-agency" ? "universal" : (id === "sel-ratio" ? "16:9" : (id === "sel-batch" ? "10" : (id === "sel-chunksize" ? "25" : ""))),
  checked: true, textContent: "", innerHTML: "", disabled: false, dataset: {}, style: {},
  classList: { add(){}, remove(){}, toggle(){} },
  appendChild(){}, addEventListener(){}, querySelector(){ return makeEl(); },
  setAttribute(){}, getAttribute(){ return "dark"; }, click(){}, remove(){},
});
const els = new Map();
const getEl = (id) => { if (!els.has(id)) els.set(id, makeEl(id)); return els.get(id); };

const sandbox = {
  console, Math, Date, JSON, Set, Map, Array, Object, Number, String, Boolean, Error, Promise,
  Uint8Array, Uint32Array, ArrayBuffer, DataView, TextEncoder, Blob, setTimeout, clearTimeout,
  requestAnimationFrame: (fn) => fn(),
  localStorage: { _m: {}, getItem(k){ return this._m[k] || null; }, setItem(k,v){ this._m[k] = String(v); } },
  document: {
    getElementById: getEl,
    createElement: (tag) => makeEl(tag),
    createDocumentFragment: () => ({ appendChild(){} }),
    documentElement: makeEl("html"),
    body: makeEl("body"),
  },
  IntersectionObserver: class { observe(){} unobserve(){} disconnect(){} },
  URL: { createObjectURL: () => "blob:mock", revokeObjectURL(){} },
};
sandbox.globalThis = sandbox;
vm.runInNewContext(code, sandbox);

const { AGENCIES, PALETTES, CONCEPTS, buildScene, createZipBlob } = sandbox.__EXPORTS__;
const STYLES = ["editorial_flat", "papercut_3d", "woodcut_engraving", "risograph_halftone", "luxury_gold_foil"];
const DROPS = ["Full-Drop", "Half-Drop", "Half-Brick", "Hexagonal/Diamond", "Mirror/Kaleidoscope"];

if (CONCEPTS.length !== 20) throw new Error(`Expected 20 concepts in HTML, got ${CONCEPTS.length}`);

const enc = new TextEncoder();
const zipEntries = [];
let comboCount = 0;

for (let ci = 0; ci < CONCEPTS.length; ci++) {
  const concept = CONCEPTS[ci];
  for (let si = 0; si < STYLES.length; si++) {
    const style = STYLES[si];
    const ratio = concept.seamless ? "1:1" : "16:9";
    const agency = Object.keys(AGENCIES)[(ci + si) % 7];
    const [wPx, hPx] = AGENCIES[agency].res[ratio];
    const pal = PALETTES[(ci * 3 + si) % PALETTES.length];
    const drop = DROPS[(ci + si) % DROPS.length];

    const slot = {
      uid: `IF-${String(comboCount + 1).padStart(6, "0")}`,
      concept, style, pal, seed: 10000 + ci * 97 + si * 31,
      agency, ratio, drop, pres: !concept.seamless && si === 0,
      wPx, hPx, mp: ((wPx * hPx) / 1e6).toFixed(2),
      filename: `${concept.slug}-${style}`
    };

    const sc = buildScene(slot);
    // Verify Sutherland-Hodgman bounds for every polygon strictly within [0, wPx] x [0, hPx]
    for (const [lname, elsList] of Object.entries(sc.layers)) {
      for (const el of elsList) {
        if (el.type === "poly" && el.pts.length < 3) throw new Error(`Degenerate polygon in ${slot.filename}`);
        for (const [px, py] of el.pts) {
          if (!Number.isFinite(px) || !Number.isFinite(py)) throw new Error(`NaN coord in ${slot.filename}`);
          if (px < -0.05 || py < -0.05 || px > wPx + 0.05 || py > hPx + 0.05) {
            throw new Error(`Out-of-bounds coord (${px},${py}) outside ${wPx}x${hPx} in ${slot.filename}`);
          }
        }
      }
    }

    const svgStr = sc.toSVG(true);
    const epsStr = sc.toEPS(concept.name);
    if (svgStr.includes("undefined") || svgStr.includes("NaN")) throw new Error(`Invalid SVG token in ${slot.filename}`);
    if (epsStr.includes("undefined") || epsStr.includes("NaN")) throw new Error(`Invalid EPS token in ${slot.filename}`);
    if (!epsStr.startsWith("%!PS-Adobe-3.0 EPSF-3.0")) throw new Error(`Bad EPS header in ${slot.filename}`);
    if (!epsStr.includes(`%%BoundingBox: 0 0 ${wPx} ${hPx}`)) throw new Error(`Bad EPS BoundingBox in ${slot.filename}`);

    fs.writeFileSync(path.join(epsDir, `${String(comboCount).padStart(3, "0")}_${slot.filename}.eps`), epsStr, "ascii");
    if (comboCount < 25) {
      zipEntries.push({ name: `${slot.filename}.svg`, data: enc.encode(svgStr) });
      zipEntries.push({ name: `${slot.filename}.eps`, data: enc.encode(epsStr) });
    }
    comboCount++;
  }
}

(async () => {
  const zipBlob = createZipBlob(zipEntries);
  const ab = await zipBlob.arrayBuffer();
  fs.writeFileSync(zipOut, Buffer.from(ab));
  console.log(`NODE_HTML_OK: ${comboCount} combos generated, ${zipEntries.length} ZIP entries written`);
})();
"""
        runner_js = tmp_p / "verify_html.js"
        runner_js.write_text(node_script, encoding="utf-8")

        proc_node = subprocess.run(
            [node_bin, str(runner_js), str(html_path), str(eps_dir), str(zip_out)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc_node.returncode == 0, f"Node HTML test failed:\nSTDOUT: {proc_node.stdout}\nSTDERR: {proc_node.stderr}"
        assert "NODE_HTML_OK: 100 combos" in proc_node.stdout, proc_node.stdout

        # Validate ALL 100 EPS files with Ghostscript
        eps_files = sorted(eps_dir.glob("*.eps"))
        assert len(eps_files) == 100, f"Expected 100 EPS files, found {len(eps_files)}"
        gs_failures = []
        for ef in eps_files:
            proc_gs = subprocess.run(
                [gs_bin, "-q", "-dBATCH", "-dNOPAUSE", "-dSAFER", "-sDEVICE=nullpage", str(ef)],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if proc_gs.returncode != 0:
                gs_failures.append(f"{ef.name}: {proc_gs.stderr.strip()}")
        assert not gs_failures, f"Ghostscript EPS validation failures: {gs_failures[:5]}"

        # Validate pure-JS ZIP archive with Python zipfile.testzip()
        with zipfile.ZipFile(zip_out, "r") as zf:
            bad = zf.testzip()
            assert bad is None, f"Pure-JS ZIP corrupt entry: {bad}"
            assert len(zf.namelist()) == 50, f"Expected 50 ZIP entries, got {len(zf.namelist())}"

    print("[PASS] test_standalone_html_100_combos_gs_zip (100/100 combos OK, 100/100 EPS Ghostscript OK, pure-JS ZIP testzip() OK)")


def test_mass_batch_zero_failures_and_voronoi() -> None:
    from inkforge.concepts import REGISTRY as CONCEPT_REGISTRY, discover_concepts
    from inkforge.core.generator import StreamingBatchRunner, generate_single_design
    from inkforge.core.registry import plan_round_robin_items

    all_c = discover_concepts()
    # 1. Verify all 128 concepts generate non-empty artwork paths and p3_om_03 Voronoi has >= 15 cells
    voronoi_paths = 0
    for spec in all_c:
        d = generate_single_design(DesignRequest(concept_id=spec.id, seed=101, ratio="16:9"), seq_num=1)
        non_bg = sum(len(layer.paths) for layer in d.doc.layers if layer.name != "01_Background")
        if spec.id == "p3_om_03":
            voronoi_paths = non_bg
        assert non_bg >= 2, f"Concept {spec.id} ({spec.name}) produced empty artwork ({non_bg} paths)"
    assert voronoi_paths >= 15, f"Voronoi p3_om_03 expected >= 15 paths, got {voronoi_paths}"

    # 2. Verify zero failures on previously collision-prone category batches + 100-item Round-Robin + Slide Set
    scenarios = [
        ("Presentasi 30", [c.id for c in CONCEPT_REGISTRY.by_category("Background Presentasi & Corporate Clean")], 30, "16:9", False),
        ("Sertifikat 30", [c.id for c in CONCEPT_REGISTRY.by_category("Sertifikat, Piagam & Award Frame")], 30, "3:2", False),
        ("Undangan 30", [c.id for c in CONCEPT_REGISTRY.by_category("Kartu Undangan & Ucapan")], 30, "2:3", False),
        ("Banner 30", [c.id for c in CONCEPT_REGISTRY.by_category("Banner Web, Flyer, Poster & Feed/Story Sosmed")], 30, "16:9", False),
        ("Pattern Botani 30", [c.id for c in CONCEPT_REGISTRY.by_category("Botani & Flora Sambung")], 30, "1:1", False),
        ("Round-Robin 100", [c.id for c in all_c], 100, "16:9", False),
        ("Slide Set 3x4", [c.id for c in CONCEPT_REGISTRY.by_category("Background Presentasi & Corporate Clean")], 3, "16:9", True),
    ]
    for label, cids, cnt, ratio, is_ss in scenarios:
        with tempfile.TemporaryDirectory(prefix="inkforge_mass_") as tmp:
            reg = DesignRegistry(Path(tmp) / "reg.sqlite")
            runner = StreamingBatchRunner(reg, Path(tmp) / "out")
            chosen = plan_round_robin_items(cids, cnt, seed=5555)
            reqs = [DesignRequest(concept_id=cid, seed=5555 + i * 7919, ratio=ratio) for i, cid in enumerate(chosen)]
            st = runner.run_batch(reqs, formats=("svg",), cpu_mode="fast", slide_set_mode=is_ss)
            expected = cnt * 4 if is_ss else cnt
            assert st["failed"] == 0, f"{label} had failures: {st['errors'][:3]}"
            assert st["completed"] == expected, f"{label} expected {expected}, got {st['completed']}"

    # 3. Verify gallery-sourced batch export syncs changed agency_profile (universal preview -> adobe_stock 5760x3240 export)
    with tempfile.TemporaryDirectory(prefix="inkforge_agency_sync_") as tmp:
        tmp_p = Path(tmp)
        app = create_app(db_path=tmp_p / "reg.sqlite", output_root=tmp_p / "out")
        client = TestClient(app)
        rp = client.post("/api/preview/generate", json={"mode": "round_robin", "count": 3, "ratio": "16:9", "agency_profile": "universal"})
        assert rp.status_code == 200
        keys = [it["key"] for it in rp.json()["items"]]
        rs = client.post("/api/batch/start", json={
            "use_gallery_items": True, "gallery_keys": keys,
            "agency_profile": "adobe_stock", "ratio": "16:9",
            "formats": ["svg", "eps"], "cpu_mode": "fast",
        })
        assert rs.status_code == 200
        st = {}
        for _ in range(120):
            st = client.get("/api/batch/status").json()
            if st.get("status") in ("completed", "canceled"):
                break
            time.sleep(0.1)
        assert st.get("completed") == 3 and st.get("failed") == 0, st
        out_dir = Path(st["output_dir"])
        eps_sample = next(out_dir.glob("*.eps")).read_text(encoding="ascii")
        svg_sample = next(out_dir.glob("*.svg")).read_text(encoding="utf-8")
        assert "%%BoundingBox: 0 0 5760 3240" in eps_sample, "EPS did not sync to Adobe Stock 5760x3240"
        assert 'viewBox="0 0 5760 3240"' in svg_sample, "SVG did not sync to Adobe Stock 5760x3240"

    print(f"[PASS] test_mass_batch_zero_failures_and_voronoi (128/128 non-empty, Voronoi={voronoi_paths} paths, 262/262 mass batch 0 failed, AdobeStock sync exact)")


def main() -> None:
    test_registry_sequence_and_fd_cleanup()
    test_fastapi_ban_replace_and_batch_zip()
    test_standalone_html_100_combos_gs_zip()
    test_mass_batch_zero_failures_and_voronoi()
    print("=" * 72)
    print("ALL REGRESSION & AUDIT TESTS PASSED 100%!")
    print("=" * 72)


if __name__ == "__main__":
    main()
