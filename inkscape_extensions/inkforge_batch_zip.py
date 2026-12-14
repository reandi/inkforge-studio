#!/usr/bin/env python3
"""Thin Inkscape Wrapper — Ekspor Batch Massal (EPS, JPG, SVG + ZIP) langsung dari Inkscape.

Uses ONLY Python standard library (os, sys, json, subprocess) to invoke isolated venv
`run_studio.py batch-zip`, writing mass SVG/EPS/JPG files + manifest.csv + ZIP archive
with exact per-agency dimensions while preserving the active Inkscape canvas untouched.
"""

import json
import os
import subprocess
import sys


def _load_config():
    here = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(here, "inkforge_config.json")
    if os.path.exists(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as f:
            return json.load(f)
    proj = os.path.dirname(here)
    venv_py = os.path.join(proj, "venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(proj, "venv", "bin", "python")
    return {"project_dir": proj, "venv_python": venv_py}


def main():
    opts = {
        "agency_profile": "universal",
        "ratio": "16:9",
        "mode": "round_robin",
        "style": "random",
        "palette_family": "All",
        "drop_layout": "Full-Drop",
        "count": "10",
        "fmt_svg": "true",
        "fmt_eps": "true",
        "fmt_jpg": "true",
        "make_zip": "true",
        "gradient_mode": "level3",
        "cpu_mode": "eco",
        "presentation": "false",
        "text_mode": "blank",
        "output_dir": "",
    }
    input_svg = None
    for arg in sys.argv[1:]:
        if arg.startswith("--") and "=" in arg:
            k, v = arg[2:].split("=", 1)
            k_norm = k.replace("-", "_")
            if k_norm in opts:
                opts[k_norm] = v
        elif not arg.startswith("-") and os.path.exists(arg):
            input_svg = arg

    cfg = _load_config()
    project_dir = cfg.get("project_dir", "")
    venv_python = cfg.get("venv_python", "")
    run_script = os.path.join(project_dir, "run_studio.py")

    if not os.path.exists(venv_python) or not os.path.exists(run_script):
        sys.stderr.write(
            "[InkForge Studio] Interpreter venv tidak ditemukan.\n"
            "Jalankan install_inkscape.sh / install_inkscape.bat terlebih dahulu.\n"
        )
        sys.exit(1)

    fmts = []
    if opts["fmt_svg"].lower() == "true":
        fmts.append("svg")
    if opts["fmt_eps"].lower() == "true":
        fmts.append("eps")
    if opts["fmt_jpg"].lower() == "true":
        fmts.append("jpg")
    if not fmts:
        fmts = ["svg", "eps", "jpg"]

    cmd = [
        venv_python,
        run_script,
        "batch-zip",
        "--agency-profile", opts["agency_profile"],
        "--ratio", opts["ratio"],
        "--mode", opts["mode"],
        "--style", opts["style"],
        "--palette-family", opts["palette_family"],
        "--drop-layout", opts["drop_layout"],
        "--count", str(opts["count"]),
        "--formats", ",".join(fmts),
        "--gradient-mode", opts["gradient_mode"],
        "--cpu-mode", opts["cpu_mode"],
        "--text-mode", opts["text_mode"],
    ]
    if opts["make_zip"].lower() == "true":
        cmd.append("--make-zip")
    if opts["presentation"].lower() == "true":
        cmd.append("--presentation")
    if opts["output_dir"].strip():
        cmd.extend(["--output-dir", opts["output_dir"].strip()])

    proc = subprocess.run(cmd, cwd=project_dir, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or "Gagal menjalankan batch-zip InkForge Studio.\n")
        sys.exit(proc.returncode)

    try:
        res = json.loads(proc.stdout.strip().splitlines()[-1])
        errs = res.get("errors") or []
        err_line = f"Gagal      : {res.get('failed', 0)}\n" + (f"Detail Err : {errs[0]}\n" if errs else "")
        sys.stderr.write(
            "=========================================================\n"
            "  InkForge Studio — Ekspor Batch Massal SELESAI!\n"
            "=========================================================\n"
            f"Batch ID   : {res.get('batch_id')}\n"
            f"Selesai    : {res.get('completed')} / {res.get('total')} desain\n"
            f"{err_line}"
            f"Folder Out : {res.get('output_dir')}\n"
            f"File ZIP   : {res.get('zip_file') or '(tidak dicentang)'}\n"
            f"Manifest   : {res.get('manifest_csv')}\n"
            "=========================================================\n"
        )
    except Exception:
        sys.stderr.write(proc.stdout + "\n")

    # Return original Inkscape document unchanged
    if input_svg and os.path.exists(input_svg):
        with open(input_svg, "rb") as f:
            sys.stdout.buffer.write(f.read())


if __name__ == "__main__":
    main()
