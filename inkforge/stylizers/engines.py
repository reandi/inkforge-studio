"""5 Separated Vector Style Engines (/stylizers/engines.py).

Operates purely on the Single Scene Graph (0 opacity, 0 blur/filter, 0 raster):
1. editorial_flat       - Editorial Flat & Two-Tone
2. papercut_3d          - 3D Layered Papercut (solid light-aligned drop shadows)
3. woodcut_engraving    - Woodcut / Ink Engraving (parallel dynamic-width hatch engraving)
4. risograph_halftone   - Risograph / Halftone Editorial (halftone screen + print micro-offset)
5. luxury_gold_foil     - Luxury Gold Foil & Precision Line-Art (fine gold hairlines + vector star glints)
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..core.art_director import LightVector
from ..core.color import Palette, adjust_lightness, preblend_hex
from ..core.geometry import path_to_subpaths_points, star_polygon_points
from ..core.scene import (
    LinearGradient,
    PathCommand,
    RadialGradient,
    SceneDocument,
    VectorPath,
)


@dataclass(frozen=True)
class StyleSpec:
    id: str
    name: str
    description: str


STYLIZERS: Dict[str, StyleSpec] = {
    "editorial_flat": StyleSpec(
        id="editorial_flat",
        name="Editorial Flat & Two-Tone",
        description="Gaya datar editorial bersih dengan kontras dua-nada terukur dan garis tajam.",
    ),
    "papercut_3d": StyleSpec(
        id="papercut_3d",
        name="3D Layered Papercut",
        description="Efek tumpukan kertas 3D dengan bayangan jatuh solid satu arah tanpa blur.",
    ),
    "woodcut_engraving": StyleSpec(
        id="woodcut_engraving",
        name="Woodcut / Ink Engraving",
        description="Arsiran cukil kayu / ukiran tinta sejajar bervariasi ketebalan dinamis.",
    ),
    "risograph_halftone": StyleSpec(
        id="risograph_halftone",
        name="Risograph / Halftone Editorial",
        description="Pola halftone titik editorial dan micro-offset registrasi cetak Risograph.",
    ),
    "luxury_gold_foil": StyleSpec(
        id="luxury_gold_foil",
        name="Luxury Gold Foil & Precision Line-Art",
        description="Garis tipis presisi bernuansa emas foil dengan aksen kilau bintang vektor.",
    ),
}


def list_stylizers() -> List[Dict[str, str]]:
    return [{"id": s.id, "name": s.name, "description": s.description} for s in STYLIZERS.values()]


def _translate_path(vp: VectorPath, dx: float, dy: float) -> VectorPath:
    cmds: List[PathCommand] = []
    for c in vp.commands:
        if c.cmd in ("M", "L"):
            cmds.append(PathCommand(c.cmd, (c.args[0] + dx, c.args[1] + dy)))
        elif c.cmd == "C":
            cmds.append(PathCommand("C", (
                c.args[0] + dx, c.args[1] + dy,
                c.args[2] + dx, c.args[3] + dy,
                c.args[4] + dx, c.args[5] + dy,
            )))
        else:
            cmds.append(c)
    cp = vp.clone()
    cp.commands = cmds
    return cp


def _path_bbox(vp: VectorPath) -> Tuple[float, float, float, float]:
    xs: List[float] = []
    ys: List[float] = []
    for c in vp.commands:
        if c.cmd in ("M", "L"):
            xs.append(c.args[0])
            ys.append(c.args[1])
        elif c.cmd == "C":
            xs.extend((c.args[0], c.args[2], c.args[4]))
            ys.extend((c.args[1], c.args[3], c.args[5]))
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))


def _scanline_segments_in_polygon(poly: List[Tuple[float, float]], y: float) -> List[Tuple[float, float]]:
    """Exact horizontal scanline intersection intervals inside a polygon."""
    xs: List[float] = []
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 <= y < y2) or (y2 <= y < y1):
            t = (y - y1) / (y2 - y1)
            xs.append(x1 + t * (x2 - x1))
    xs.sort()
    segs: List[Tuple[float, float]] = []
    for i in range(0, len(xs) - 1, 2):
        if xs[i + 1] - xs[i] > 2.5:
            segs.append((xs[i], xs[i + 1]))
    return segs


def apply_stylizer(
    doc: SceneDocument,
    style_id: str,
    palette: Palette,
    seed: int,
    light: LightVector | None = None,
    is_seamless: bool = False,
) -> SceneDocument:
    """Apply one of the 5 separated style engines cleanly to the Scene Graph."""
    doc.metadata["style_engine"] = style_id
    if style_id == "editorial_flat":
        # Convert gradients on main artwork to crisp flat editorial two-tone fills
        for layer in doc.layers:
            if layer.name == "01_Background":
                continue
            for vp in layer.paths:
                if isinstance(vp.fill, (LinearGradient, RadialGradient)) and vp.fill.stops:
                    vp.fill = vp.fill.stops[0].color
        return doc

    lv = light or LightVector(135.0, 0.65)
    rng = random.Random(seed ^ 0xA5A5A5)

    if style_id == "papercut_3d":
        dx, dy = lv.shadow_offset(8.0)
        shadow_col = preblend_hex(palette.ink, palette.bg, 0.24)
        for layer in doc.layers:
            if layer.name != "02_Main_Artwork":
                continue
            new_paths: List[VectorPath] = []
            # Cap shadows on ultra-dense scenes to keep performance crisp
            stride = max(1, len(layer.paths) // 90)
            for idx, vp in enumerate(layer.paths):
                if vp.fill is not None and vp.role not in ("shadow", "background", "grain") and idx % stride == 0:
                    sh = _translate_path(vp, dx, dy)
                    sh.fill = shadow_col
                    sh.stroke = None
                    sh.stroke_width = 0.0
                    sh.role = "shadow"
                    new_paths.append(sh)
                    # Add crisp paper highlight bevel edge
                    if not vp.stroke:
                        vp.stroke = preblend_hex(palette.surface, palette.bg, 0.72)
                        vp.stroke_width = 1.0
                new_paths.append(vp)
            layer.paths = new_paths
        return doc

    if style_id == "woodcut_engraving":
        # Add parallel dynamic-width engraving hatch lines inside filled artwork polygons
        art_layer = doc.get_layer("02_Main_Artwork")
        hatch_paths: List[VectorPath] = []
        ink_c = palette.ink
        spacing = max(9.0, min(doc.width, doc.height) * 0.011)
        candidates = [vp for vp in art_layer.paths if vp.fill is not None and vp.role == "artwork"]
        stride = max(1, len(candidates) // 28)

        for idx, vp in enumerate(candidates):
            if not vp.stroke:
                vp.stroke = ink_c
                vp.stroke_width = 1.4
            if idx % stride != 0:
                continue
            subpaths = path_to_subpaths_points(vp, flatness=1.2)
            for pts, _closed in subpaths[:2]:
                if len(pts) < 3:
                    continue
                ys = [p[1] for p in pts]
                ymin, ymax = max(2.0, min(ys)), min(doc.height - 2.0, max(ys))
                if ymax - ymin < spacing * 1.5:
                    continue
                y = ymin + spacing * 0.5
                line_i = 0
                while y < ymax and len(hatch_paths) < 420:
                    segs = _scanline_segments_in_polygon(pts, y)
                    sw = 0.8 + 1.3 * (0.5 + 0.5 * math.sin(line_i * 0.7))
                    for x0, x1 in segs:
                        hatch_paths.append(VectorPath(
                            commands=[PathCommand("M", (x0 + 1.5, y)), PathCommand("L", (x1 - 1.5, y))],
                            fill=None,
                            stroke=ink_c,
                            stroke_width=sw,
                            role="accent",
                            closed=False,
                        ))
                    y += spacing
                    line_i += 1
        art_layer.paths.extend(hatch_paths)
        return doc

    if style_id == "risograph_halftone":
        # Authentic Risograph misregistration micro-offset + halftone dot pattern in accents
        dx, dy = (4.5, -3.5) if not is_seamless else (0.0, 0.0)
        art_layer = doc.get_layer("02_Main_Artwork")
        if dx != 0.0 or dy != 0.0:
            ghosts: List[VectorPath] = []
            stride = max(1, len(art_layer.paths) // 45)
            riso_tint = preblend_hex(palette.accent, palette.bg, 0.34)
            for idx, vp in enumerate(art_layer.paths):
                if vp.fill is not None and idx % stride == 0 and vp.role == "artwork":
                    g = _translate_path(vp, dx, dy)
                    g.fill = riso_tint
                    g.stroke = None
                    g.stroke_width = 0.0
                    g.role = "accent"
                    ghosts.append(g)
            art_layer.paths = ghosts + art_layer.paths

        # Editorial halftone screen dots (strictly periodic when is_seamless=True)
        acc_layer = doc.get_layer("03_Accents")
        dot_c = preblend_hex(palette.primary, palette.bg, 0.28)
        cols = 18 if is_seamless else 16
        rows = max(10, int(round(cols * doc.height / doc.width)))
        cw = doc.width / cols
        ch = doc.height / rows
        for r in range(rows):
            for c in range(cols):
                u = (c + 0.5) / cols
                v = (r + 0.5) / rows
                if is_seamless:
                    strength = 0.5 + 0.5 * math.sin(math.tau * u) * math.cos(math.tau * v)
                else:
                    strength = max(0.0, 1.0 - math.hypot(u - 0.85, v - 0.15) * 1.6)
                if strength > 0.38:
                    rad = min(cw, ch) * 0.16 * strength
                    doc.add_circle(u * doc.width, v * doc.height, rad, fill=dot_c, layer="03_Accents", role="accent")
        return doc

    if style_id == "luxury_gold_foil":
        # Precision gold foil outlines + delicate 4-point vector star sparkles
        gold_bright = "#E6C775"
        gold_mid = "#C8A14D"
        art_layer = doc.get_layer("02_Main_Artwork")
        stride = max(1, len(art_layer.paths) // 80)
        for idx, vp in enumerate(art_layer.paths):
            if idx % stride == 0 and vp.role == "artwork":
                if vp.fill is not None and not vp.stroke:
                    vp.stroke = gold_mid
                    vp.stroke_width = 1.25
                elif vp.stroke is not None:
                    vp.stroke = gold_bright if idx % 2 == 0 else gold_mid

        # Subtle metallic sparkle star accents (skip random edge stars on seamless tiles to preserve periodicity)
        n_stars = 0 if is_seamless else rng.randint(8, 14)
        for _ in range(n_stars):
            sx = rng.uniform(doc.width * 0.10, doc.width * 0.90)
            sy = rng.uniform(doc.height * 0.10, doc.height * 0.90)
            sr = rng.uniform(7.0, 16.0)
            pts = star_polygon_points(sx, sy, sr, sr * 0.22, 4, 0.0)
            doc.add_polygon(pts, fill=gold_bright, stroke=gold_mid, stroke_width=0.8, layer="03_Accents", role="accent")
        return doc

    return doc
