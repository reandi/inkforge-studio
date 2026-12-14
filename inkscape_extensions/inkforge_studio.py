#!/usr/bin/env python3
"""Thin Inkscape Wrapper — Buka InkForge Studio.

Uses ONLY Python standard library (os, sys, json, subprocess, socket, webbrowser)
to launch the isolated venv InkForge Studio server without blocking Inkscape or
conflicting with Inkscape's internal Python libraries.
"""

import json
import os
import socket
import subprocess
import sys
import time
import webbrowser


def _load_config():
    here = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(here, "inkforge_config.json")
    if os.path.exists(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as f:
            return json.load(f)
    # Fallback relative to project
    proj = os.path.dirname(here)
    venv_py = os.path.join(proj, "venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(proj, "venv", "bin", "python")
    return {"project_dir": proj, "venv_python": venv_py}


def _port_open(port):
    try:
        with socket.create_connection(("127.0.0.1", int(port)), timeout=0.4):
            return True
    except OSError:
        return False


def main():
    port = 8765
    input_svg = None
    for arg in sys.argv[1:]:
        if arg.startswith("--port="):
            try:
                port = int(arg.split("=", 1)[1])
            except ValueError:
                pass
        elif not arg.startswith("-") and os.path.exists(arg):
            input_svg = arg

    cfg = _load_config()
    project_dir = cfg.get("project_dir", "")
    venv_python = cfg.get("venv_python", "")
    run_script = os.path.join(project_dir, "run_studio.py")

    if not os.path.exists(venv_python) or not os.path.exists(run_script):
        sys.stderr.write(
            "[InkForge Studio] Konfigurasi proyek tidak ditemukan.\n"
            f"Periksa inkforge_config.json (project_dir={project_dir}, venv_python={venv_python}).\n"
            "Jalankan ulang install_inkscape.bat / install_inkscape.sh.\n"
        )
        sys.exit(1)

    url = f"http://127.0.0.1:{port}"
    if not _port_open(port):
        cmd = [venv_python, run_script, "serve", "--host", "127.0.0.1", "--port", str(port), "--no-browser"]
        popen_kwargs = {
            "cwd": project_dir,
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
        }
        if os.name == "nt":
            popen_kwargs["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        else:
            popen_kwargs["start_new_session"] = True
        subprocess.Popen(cmd, **popen_kwargs)
        for _ in range(25):
            if _port_open(port):
                break
            time.sleep(0.15)

    try:
        webbrowser.open(url)
    except Exception:
        pass

    # Pass original document SVG cleanly back to Inkscape stdout without altering the canvas
    if input_svg and os.path.exists(input_svg):
        with open(input_svg, "rb") as f:
            sys.stdout.buffer.write(f.read())


if __name__ == "__main__":
    main()
