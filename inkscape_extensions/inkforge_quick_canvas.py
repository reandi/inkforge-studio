#!/usr/bin/env python3
"""Thin Inkscape Wrapper — Generate Cepat ke Kanvas.

Uses ONLY Python standard library (os, sys, json, subprocess) to call the isolated
venv interpreter (`run_studio.py quick-svg`) and emit a clean, layered Inkscape SVG
directly onto the active Inkscape canvas via stdout.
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
        "concept": "random",
        "style": "editorial_flat",
        "palette_family": "All",
        "ratio": "16:9",
        "drop_layout": "Full-Drop",
        "presentation": "false",
        "text_mode": "blank",
    }
    for arg in sys.argv[1:]:
        if arg.startswith("--") and "=" in arg:
            k, v = arg[2:].split("=", 1)
            k_norm = k.replace("-", "_")
            if k_norm in opts:
                opts[k_norm] = v

    cfg = _load_config()
    project_dir = cfg.get("project_dir", "")
    venv_python = cfg.get("venv_python", "")
    run_script = os.path.join(project_dir, "run_studio.py")

    if not os.path.exists(venv_python) or not os.path.exists(run_script):
        sys.stderr.write(
            "[InkForge Studio] Interpreter venv tidak ditemukan.\n"
            "Jalankan install_inkscape.bat / install_inkscape.sh terlebih dahulu.\n"
        )
        sys.exit(1)

    cmd = [
        venv_python,
        run_script,
        "quick-svg",
        "--concept", opts["concept"],
        "--style", opts["style"],
        "--palette-family", opts["palette_family"],
        "--ratio", opts["ratio"],
        "--drop-layout", opts["drop_layout"],
        "--text-mode", opts["text_mode"],
    ]
    if opts["presentation"].lower() == "true":
        cmd.append("--presentation")

    proc = subprocess.run(cmd, cwd=project_dir, capture_output=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr.decode("utf-8", errors="replace"))
        sys.exit(proc.returncode)

    sys.stdout.buffer.write(proc.stdout)


if __name__ == "__main__":
    main()
