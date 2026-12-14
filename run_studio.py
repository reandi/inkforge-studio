#!/usr/bin/env python3
"""InkForge Studio — Standalone Launcher, Inkscape Quick-Canvas & Inkscape Batch-ZIP CLI Bridge."""

from __future__ import annotations

import argparse
import json
import random
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

import uvicorn

from inkforge.concepts import REGISTRY as CONCEPT_REGISTRY, discover_concepts
from inkforge.core.color import get_palette
from inkforge.core.generator import DesignRequest, StreamingBatchRunner, generate_single_design
from inkforge.core.geometry import DROP_LAYOUTS
from inkforge.core.registry import DesignRegistry, plan_round_robin_items
from inkforge.fusion import list_fusions
from inkforge.studio.server import create_app
from inkforge.stylizers import list_stylizers


PROJECT_ROOT = Path(__file__).resolve().parent


def _find_free_port(preferred: int = 8765) -> int:
    for port in range(preferred, preferred + 25):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return preferred


def main() -> None:
    parser = argparse.ArgumentParser(description="InkForge Studio Local Vector Factory")
    sub = parser.add_subparsers(dest="command")

    p_srv = sub.add_parser("serve", help="Jalankan server Studio UI lokal di 127.0.0.1")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8765)
    p_srv.add_argument("--no-browser", action="store_true")

    p_qc = sub.add_parser("quick-svg", help="Hasilkan 1 SVG bersih ber-layer sesuai profil agensi ke stdout")
    p_qc.add_argument("--concept", default="random")
    p_qc.add_argument("--fusion", default="")
    p_qc.add_argument("--style", default="editorial_flat")
    p_qc.add_argument("--palette-family", default="All")
    p_qc.add_argument("--agency-profile", default="universal")
    p_qc.add_argument("--ratio", default="16:9")
    p_qc.add_argument("--drop-layout", default="Full-Drop")
    p_qc.add_argument("--presentation", action="store_true")
    p_qc.add_argument("--text-mode", default="blank")
    p_qc.add_argument("--seed", type=int, default=None)

    p_bz = sub.add_parser("batch-zip", help="Ekspor massal EPS, JPG, SVG ke ZIP langsung dari Inkscape / CLI")
    p_bz.add_argument("--mode", default="round_robin")  # round_robin | pilar1 | pilar2 | pilar3 | fusion
    p_bz.add_argument("--style", default="random")
    p_bz.add_argument("--palette-family", default="All")
    p_bz.add_argument("--agency-profile", default="universal")
    p_bz.add_argument("--ratio", default="16:9")
    p_bz.add_argument("--drop-layout", default="Full-Drop")
    p_bz.add_argument("--presentation", action="store_true")
    p_bz.add_argument("--text-mode", default="blank")
    p_bz.add_argument("--count", type=int, default=10)
    p_bz.add_argument("--formats", default="svg,eps,jpg")
    p_bz.add_argument("--gradient-mode", default="level3")
    p_bz.add_argument("--cpu-mode", default="eco")
    p_bz.add_argument("--make-zip", action="store_true")
    p_bz.add_argument("--output-dir", default="")

    args = parser.parse_args()

    if args.command == "quick-svg":
        discover_concepts()
        cid = args.concept
        fid = args.fusion or None
        if not fid and (not cid or cid == "random"):
            cid = random.SystemRandom().choice(CONCEPT_REGISTRY.all()).id
        req = DesignRequest(
            concept_id=None if fid else cid,
            fusion_id=fid,
            style_engine=args.style,
            palette_family=args.palette_family,
            agency_profile=args.agency_profile,
            ratio=args.ratio,
            drop_layout=args.drop_layout,
            presentation_mode=args.presentation,
            text_mode=args.text_mode,
            seed=args.seed,
        )
        design = generate_single_design(req, seq_num=1)
        sys.stdout.write(design.svg_string)
        return

    if args.command == "batch-zip":
        discover_concepts()
        mode = args.mode
        if mode == "fusion":
            tokens = [f"F:{f['id']}" for f in list_fusions()]
        elif mode == "pilar1":
            tokens = [f"C:{c.id}" for c in CONCEPT_REGISTRY.all() if c.pillar.startswith("Pilar 1")]
        elif mode == "pilar2":
            tokens = [f"C:{c.id}" for c in CONCEPT_REGISTRY.all() if c.pillar.startswith("Pilar 2")]
        elif mode == "pilar3":
            tokens = [f"C:{c.id}" for c in CONCEPT_REGISTRY.all() if c.pillar.startswith("Pilar 3")]
        else:
            tokens = [f"C:{c.id}" for c in CONCEPT_REGISTRY.all()]

        count = max(1, min(500, int(args.count)))
        seed_base = random.SystemRandom().randint(10000, 9999999)
        planned = plan_round_robin_items(tokens, count=count, max_per_concept=2, seed=seed_base)
        all_styles = [s["id"] for s in list_stylizers()]
        rng = random.Random(seed_base)

        reqs = []
        for idx, tok in enumerate(planned):
            cid = tok[2:] if tok.startswith("C:") else None
            fid = tok[2:] if tok.startswith("F:") else None
            st = rng.choice(all_styles) if args.style == "random" else args.style
            dl = rng.choice(DROP_LAYOUTS) if args.drop_layout == "random" else args.drop_layout
            item_seed = seed_base + idx * 7919 + rng.randint(1, 997)
            pal = get_palette(name=None, family=args.palette_family, rng=random.Random(item_seed))
            reqs.append(DesignRequest(
                concept_id=cid,
                fusion_id=fid,
                style_engine=st,
                palette_name=pal.name,
                palette_family=args.palette_family,
                agency_profile=args.agency_profile,
                ratio=args.ratio,
                drop_layout=dl,
                presentation_mode=args.presentation,
                text_mode=args.text_mode,
                gradient_mode=args.gradient_mode,
                seed=item_seed,
            ))

        out_root = Path(args.output_dir).expanduser() if args.output_dir else (PROJECT_ROOT / "output")
        reg = DesignRegistry()
        runner = StreamingBatchRunner(registry=reg, output_root=out_root)
        fmts = tuple(f.strip().lower() for f in args.formats.split(",") if f.strip()) or ("svg", "eps", "jpg")
        st_res = runner.run_batch(
            items=reqs,
            formats=fmts,
            agency_profile=args.agency_profile,
            gradient_mode=args.gradient_mode,
            cpu_mode=args.cpu_mode,
            make_zip=bool(args.make_zip),
        )
        print(json.dumps(st_res, ensure_ascii=False))
        return

    # Default: launch Studio server
    host = getattr(args, "host", "127.0.0.1")
    port = _find_free_port(getattr(args, "port", 8765))
    no_browser = getattr(args, "no_browser", False)
    url = f"http://{host}:{port}"

    if not no_browser:
        def _open() -> None:
            time.sleep(0.9)
            try:
                webbrowser.open(url)
            except Exception:
                pass
        threading.Thread(target=_open, daemon=True).start()

    print(f"[InkForge Studio] Server aktif di {url} (100% Lokal, 100% Offline, Tanpa AI)")
    app = create_app()
    uvicorn.run(app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    main()
