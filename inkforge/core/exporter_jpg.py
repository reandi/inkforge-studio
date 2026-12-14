"""Ultra-Fast Rasterization (resvg-py + Pillow), JPG Export & 5-Symmetry Perceptual dHash.

Uses resvg-py directly in memory to avoid opening Inkscape GUI, producing high-res sRGB JPGs
and instant studio thumbnails, plus 64-bit dHash across all 5 symmetries + light/dark inversion.
"""

from __future__ import annotations

import io
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image
import resvg_py

from .exporter_svg import export_svg_string
from .scene import SceneDocument


def render_svg_to_pil(svg_string: str, width: int, height: int) -> Image.Image:
    """Render SVG string to RGB PIL Image via resvg-py (dpi=72 aligns 1pt == 1px cleanly)."""
    png_bytes = resvg_py.svg_to_bytes(
        svg_string=svg_string,
        width=int(width),
        height=int(height),
        dpi=72.0,
    )
    with Image.open(io.BytesIO(png_bytes)) as img:
        if img.mode == "RGBA":
            bg = Image.new("RGB", img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[3])
            return bg
        return img.convert("RGB")


def render_doc_to_pil(doc: SceneDocument, width: int, height: int) -> Image.Image:
    svg_str = export_svg_string(doc, include_inkscape_ns=False)
    return render_svg_to_pil(svg_str, width=width, height=height)


def save_jpg(
    doc: SceneDocument,
    filepath: str,
    width: int,
    height: int,
    quality: int = 95,
    svg_string: str | None = None,
) -> int:
    svg_s = svg_string if svg_string is not None else export_svg_string(doc, include_inkscape_ns=False)
    img = render_svg_to_pil(svg_s, width=width, height=height)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality, subsampling=0, optimize=True)
    data = buf.getvalue()
    img.close()
    with open(filepath, "wb") as f:
        f.write(data)
    return len(data)


def render_thumbnail_png_bytes(doc: SceneDocument, max_side: int = 480) -> bytes:
    scale = min(max_side / max(1.0, doc.width), max_side / max(1.0, doc.height))
    tw = max(64, int(round(doc.width * scale)))
    th = max(64, int(round(doc.height * scale)))
    svg_s = export_svg_string(doc, include_inkscape_ns=False)
    return resvg_py.svg_to_bytes(svg_string=svg_s, width=tw, height=th, dpi=72.0)


def _dhash_64_from_gray(arr_9x8: np.ndarray) -> int:
    """Compute 64-bit difference hash from an 8-row x 9-col grayscale numpy array."""
    diff = arr_9x8[:, 1:] > arr_9x8[:, :-1]
    bits = diff.flatten()
    val = 0
    for b in bits:
        val = (val << 1) | int(bool(b))
    return val


def compute_5sym_dhashes(img: Image.Image) -> Dict[str, int]:
    """Compute 64-bit dHash for 5 symmetries (normal, flip_h, flip_v, rot180, transpose_90)
    plus light/dark inversion check for every symmetry (10 hashes total).

    Uses BOX area-averaging on exact (9, 8) (and transposed (9, 8)) with contrast stretching
    so thin vector borders are faithfully preserved and flip H/V/rot180/transpose match with 0-bit error.
    """
    gray = img.convert("L")
    base = np.asarray(gray.resize((9, 8), Image.Resampling.BOX), dtype=np.float32)
    lo, hi = float(base.min()), float(base.max())
    if hi - lo > 1.0:
        base = (base - lo) * (255.0 / (hi - lo))

    trans = np.asarray(
        gray.transpose(Image.Transpose.TRANSPOSE).resize((9, 8), Image.Resampling.BOX),
        dtype=np.float32,
    )
    tlo, thi = float(trans.min()), float(trans.max())
    if thi - tlo > 1.0:
        trans = (trans - tlo) * (255.0 / (thi - tlo))

    transforms = {
        "normal": base,
        "flip_h": np.fliplr(base),
        "flip_v": np.flipud(base),
        "rot180": np.rot90(base, 2),
        "transpose_90": trans,
    }

    hashes: Dict[str, int] = {}
    for name, arr in transforms.items():
        hashes[name] = _dhash_64_from_gray(arr)
        hashes[f"{name}_inv"] = _dhash_64_from_gray(255.0 - arr)
    return hashes


def hamming_distance_64(h1: int, h2: int) -> int:
    return (h1 ^ h2).bit_count()


def compute_doc_dhashes(doc: SceneDocument, svg_string: str | None = None) -> Dict[str, int]:
    svg_s = svg_string if svg_string is not None else export_svg_string(doc, include_inkscape_ns=False)
    scale = min(160.0 / max(1.0, doc.width), 160.0 / max(1.0, doc.height))
    tw = max(32, int(round(doc.width * scale)))
    th = max(32, int(round(doc.height * scale)))
    img = render_svg_to_pil(svg_s, width=tw, height=th)
    try:
        return compute_5sym_dhashes(img)
    finally:
        img.close()


def render_seamless_grid_png(doc: SceneDocument, repeat: int = 2, tile_px: int = 260) -> bytes:
    """Render a 2x2 or 3x3 seamless test preview PNG preserving the document's exact aspect ratio."""
    svg_s = export_svg_string(doc, include_inkscape_ns=False)
    scale = tile_px / max(1.0, doc.width, doc.height)
    tw = max(32, int(round(doc.width * scale)))
    th = max(32, int(round(doc.height * scale)))
    tile = render_svg_to_pil(svg_s, width=tw, height=th)
    canvas = Image.new("RGB", (tw * repeat, th * repeat))
    for r in range(repeat):
        for c in range(repeat):
            canvas.paste(tile, (c * tw, r * th))
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    tile.close()
    canvas.close()
    return buf.getvalue()
