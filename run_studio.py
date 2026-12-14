#!/usr/bin/env python3
"""InkForge Studio — Standalone Launcher & Inkscape Quick-Canvas Bridge CLI."""

from __future__ import annotations

import argparse
import socket
import sys
import threading
import time
import webbrowser

import uvicorn

from inkforge.concepts import REGISTRY as CONCEPT_REGISTRY, discover_concepts
from inkforge.core.generator import DesignRequest, generate_single_design
from inkforge.studio.server import create_app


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

    p_qc = sub.add_parser("quick-svg", help="Hasilkan 1 SVG bersih ber-layer ke stdout (untuk Inkscape Quick Canvas)")
    p_qc.add_argument("--concept", default="random")
    p_qc.add_argument("--fusion", default="")
    p_qc.add_argument("--style", default="editorial_flat")
    p_qc.add_argument("--palette-family", default="All")
    p_qc.add_argument("--ratio", default="16:9")
    p_qc.add_argument("--drop-layout", default="Full-Drop")
    p_qc.add_argument("--presentation", action="store_true")
    p_qc.add_argument("--text-mode", default="blank")
    p_qc.add_argument("--seed", type=int, default=None)

    args = parser.parse_args()

    if args.command == "quick-svg":
        discover_concepts()
        import random
        cid = args.concept
        fid = args.fusion or None
        if not fid and (not cid or cid == "random"):
            cid = random.SystemRandom().choice(CONCEPT_REGISTRY.all()).id
        req = DesignRequest(
            concept_id=None if fid else cid,
            fusion_id=fid,
            style_engine=args.style,
            palette_family=args.palette_family,
            ratio=args.ratio,
            drop_layout=args.drop_layout,
            presentation_mode=args.presentation,
            text_mode=args.text_mode,
            seed=args.seed,
        )
        design = generate_single_design(req, seq_num=1)
        sys.stdout.write(design.svg_string)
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
