"""OKLCH Color Space, Pre-Blending, Contrast Guard, and 42 Curated Editorial Palettes.

Enforces the 60-30-10 color proportion system and strictly avoids raw saturated RGB
or alpha transparency by providing solid pre-blending against local backgrounds.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple


RGB = Tuple[int, int, int]
RGBFloat = Tuple[float, float, float]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def srgb_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c: float) -> float:
    c = clamp(c, 0.0, 1.0)
    if c <= 0.0031308:
        return 12.92 * c
    return 1.055 * (c ** (1.0 / 2.4)) - 0.055


def oklch_to_rgb(L: float, C: float, H_deg: float) -> RGB:
    """Convert OKLCH (L in [0,1], C >= 0, H in degrees) to sRGB (0..255) with gamut clamping."""
    h_rad = math.radians(H_deg % 360.0)
    # Binary-search chroma reduction if out of sRGB gamut to preserve perceptual hue & lightness
    lo_c, hi_c = 0.0, max(0.0, C)
    best_rgb = (0.0, 0.0, 0.0)

    def _raw(c_val: float) -> Tuple[float, float, float]:
        a = c_val * math.cos(h_rad)
        b = c_val * math.sin(h_rad)
        l_ = L + 0.3963377774 * a + 0.2158037573 * b
        m_ = L - 0.1055613458 * a - 0.0638541728 * b
        s_ = L - 0.0894841775 * a - 1.2914855480 * b
        l3 = l_ * l_ * l_
        m3 = m_ * m_ * m_
        s3 = s_ * s_ * s_
        r = +4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3
        g = -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3
        bl = -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3
        return r, g, bl

    r0, g0, b0 = _raw(hi_c)
    if 0.0 <= r0 <= 1.0 and 0.0 <= g0 <= 1.0 and 0.0 <= b0 <= 1.0:
        best_rgb = (r0, g0, b0)
    else:
        for _ in range(12):
            mid = 0.5 * (lo_c + hi_c)
            rm, gm, bm = _raw(mid)
            if -1e-4 <= rm <= 1.0001 and -1e-4 <= gm <= 1.0001 and -1e-4 <= bm <= 1.0001:
                best_rgb = (rm, gm, bm)
                lo_c = mid
            else:
                hi_c = mid
        if best_rgb == (0.0, 0.0, 0.0):
            best_rgb = _raw(lo_c)

    sr = int(round(linear_to_srgb(best_rgb[0]) * 255))
    sg = int(round(linear_to_srgb(best_rgb[1]) * 255))
    sb = int(round(linear_to_srgb(best_rgb[2]) * 255))
    return (max(0, min(255, sr)), max(0, min(255, sg)), max(0, min(255, sb)))


def rgb_to_hex(rgb: RGB) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, int(rgb[0]))),
        max(0, min(255, int(rgb[1]))),
        max(0, min(255, int(rgb[2]))),
    )


def hex_to_rgb(hex_str: str) -> RGB:
    s = hex_str.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def rgb_to_oklch(rgb: RGB) -> Tuple[float, float, float]:
    r = srgb_to_linear(rgb[0] / 255.0)
    g = srgb_to_linear(rgb[1] / 255.0)
    b = srgb_to_linear(rgb[2] / 255.0)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_ = math.copysign(abs(l) ** (1.0 / 3.0), l)
    m_ = math.copysign(abs(m) ** (1.0 / 3.0), m)
    s_ = math.copysign(abs(s) ** (1.0 / 3.0), s)
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    C = math.hypot(a, b_)
    H = (math.degrees(math.atan2(b_, a)) + 360.0) % 360.0
    return (L, C, H)


def relative_luminance(hex_color: str) -> float:
    r, g, b = hex_to_rgb(hex_color)
    return 0.2126 * srgb_to_linear(r / 255.0) + 0.7152 * srgb_to_linear(g / 255.0) + 0.0722 * srgb_to_linear(b / 255.0)


def contrast_ratio(hex1: str, hex2: str) -> float:
    l1 = relative_luminance(hex1)
    l2 = relative_luminance(hex2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def preblend_hex(fg_hex: str, bg_hex: str, alpha: float) -> str:
    """Solid color pre-blending in linear light space (produces 0-opacity solid hex)."""
    alpha = clamp(alpha, 0.0, 1.0)
    fr, fg, fb = hex_to_rgb(fg_hex)
    br, bg, bb = hex_to_rgb(bg_hex)
    rl = srgb_to_linear(fr / 255.0) * alpha + srgb_to_linear(br / 255.0) * (1.0 - alpha)
    gl = srgb_to_linear(fg / 255.0) * alpha + srgb_to_linear(bg / 255.0) * (1.0 - alpha)
    bl = srgb_to_linear(fb / 255.0) * alpha + srgb_to_linear(bb / 255.0) * (1.0 - alpha)
    return rgb_to_hex((
        int(round(linear_to_srgb(rl) * 255)),
        int(round(linear_to_srgb(gl) * 255)),
        int(round(linear_to_srgb(bl) * 255)),
    ))


def adjust_lightness(hex_color: str, delta_L: float, chroma_scale: float = 1.0) -> str:
    L, C, H = rgb_to_oklch(hex_to_rgb(hex_color))
    new_L = clamp(L + delta_L, 0.06, 0.98)
    new_C = max(0.0, min(0.24, C * chroma_scale))
    return rgb_to_hex(oklch_to_rgb(new_L, new_C, H))


def ensure_contrast(fg_hex: str, bg_hex: str, min_ratio: float = 3.0) -> str:
    """Adjust foreground lightness in OKLCH until contrast against bg_hex >= min_ratio."""
    if contrast_ratio(fg_hex, bg_hex) >= min_ratio:
        return fg_hex
    bg_lum = relative_luminance(bg_hex)
    L, C, H = rgb_to_oklch(hex_to_rgb(fg_hex))
    direction = -1.0 if bg_lum > 0.35 else 1.0
    cur_L = L
    for _ in range(18):
        cur_L = clamp(cur_L + direction * 0.05, 0.05, 0.98)
        cand = rgb_to_hex(oklch_to_rgb(cur_L, C, H))
        if contrast_ratio(cand, bg_hex) >= min_ratio:
            return cand
    return "#16181D" if bg_lum > 0.35 else "#F5F3EE"


@dataclass(frozen=True)
class Palette:
    name: str
    family: str
    bg: str           # 60% dominant background
    surface: str      # secondary background / paper tone
    primary: str      # 30% main artwork color
    secondary: str    # supporting artwork tone
    accent: str       # 10% focal highlight
    ink: str          # high-contrast detail / stroke color

    @property
    def colors(self) -> List[str]:
        return [self.bg, self.surface, self.primary, self.secondary, self.accent, self.ink]

    def shade(self, base: str, steps: int = 5) -> List[str]:
        out = []
        for i in range(steps):
            t = (i / max(1, steps - 1)) - 0.5
            out.append(adjust_lightness(base, t * 0.26, 0.95))
        return out


def _make_oklch_palette(
    name: str,
    family: str,
    bg_lch: Tuple[float, float, float],
    surf_lch: Tuple[float, float, float],
    prim_lch: Tuple[float, float, float],
    sec_lch: Tuple[float, float, float],
    acc_lch: Tuple[float, float, float],
    ink_lch: Tuple[float, float, float],
) -> Palette:
    bg = rgb_to_hex(oklch_to_rgb(*bg_lch))
    surf = rgb_to_hex(oklch_to_rgb(*surf_lch))
    prim = ensure_contrast(rgb_to_hex(oklch_to_rgb(*prim_lch)), bg, 2.2)
    sec = ensure_contrast(rgb_to_hex(oklch_to_rgb(*sec_lch)), bg, 1.6)
    acc = ensure_contrast(rgb_to_hex(oklch_to_rgb(*acc_lch)), bg, 2.4)
    ink = ensure_contrast(rgb_to_hex(oklch_to_rgb(*ink_lch)), bg, 4.5)
    return Palette(name=name, family=family, bg=bg, surface=surf, primary=prim, secondary=sec, accent=acc, ink=ink)


# 42 Curated Editorial OKLCH Palettes across 7 cohesive families
CURATED_PALETTES: List[Palette] = [
    # --- Family 1: Luxury & Editorial (6) ---
    _make_oklch_palette("Obsidian Gold", "Luxury", (0.16, 0.012, 255), (0.23, 0.015, 255), (0.76, 0.11, 82), (0.56, 0.07, 75), (0.87, 0.09, 88), (0.94, 0.02, 85)),
    _make_oklch_palette("Champagne Marble", "Luxury", (0.96, 0.015, 85), (0.91, 0.022, 80), (0.34, 0.04, 65), (0.64, 0.07, 78), (0.72, 0.11, 72), (0.20, 0.02, 60)),
    _make_oklch_palette("Emerald Velvet", "Luxury", (0.18, 0.04, 162), (0.25, 0.05, 160), (0.58, 0.09, 155), (0.76, 0.10, 84), (0.86, 0.08, 86), (0.95, 0.02, 95)),
    _make_oklch_palette("Burgundy Atelier", "Luxury", (0.20, 0.05, 18), (0.28, 0.06, 20), (0.62, 0.10, 24), (0.79, 0.08, 78), (0.88, 0.06, 84), (0.96, 0.015, 80)),
    _make_oklch_palette("Royal Sapphire", "Luxury", (0.17, 0.05, 260), (0.24, 0.06, 256), (0.55, 0.12, 250), (0.75, 0.09, 82), (0.86, 0.07, 88), (0.95, 0.015, 240)),
    _make_oklch_palette("Pearl Bronze", "Luxury", (0.95, 0.012, 75), (0.89, 0.025, 70), (0.45, 0.07, 58), (0.65, 0.08, 66), (0.30, 0.05, 45), (0.19, 0.02, 50)),

    # --- Family 2: Corporate & Presentation (6) ---
    _make_oklch_palette("Executive Slate", "Corporate", (0.97, 0.008, 250), (0.92, 0.015, 250), (0.36, 0.08, 252), (0.58, 0.09, 242), (0.64, 0.14, 210), (0.21, 0.03, 255)),
    _make_oklch_palette("Nordic Fintech", "Corporate", (0.98, 0.006, 220), (0.93, 0.014, 215), (0.38, 0.09, 232), (0.62, 0.11, 188), (0.72, 0.13, 155), (0.20, 0.025, 235)),
    _make_oklch_palette("Boardroom Navy", "Corporate", (0.20, 0.045, 258), (0.27, 0.055, 255), (0.58, 0.12, 238), (0.76, 0.10, 200), (0.78, 0.13, 72), (0.95, 0.01, 240)),
    _make_oklch_palette("Alpine Consulting", "Corporate", (0.97, 0.007, 175), (0.92, 0.016, 175), (0.35, 0.07, 190), (0.56, 0.09, 170), (0.68, 0.13, 45), (0.20, 0.02, 195)),
    _make_oklch_palette("Minimal Titanium", "Corporate", (0.96, 0.004, 260), (0.90, 0.008, 260), (0.42, 0.03, 258), (0.64, 0.04, 252), (0.58, 0.15, 258), (0.18, 0.015, 260)),
    _make_oklch_palette("Clean Cobalt", "Corporate", (0.98, 0.006, 248), (0.92, 0.020, 248), (0.44, 0.15, 258), (0.66, 0.11, 235), (0.68, 0.14, 34), (0.20, 0.03, 260)),

    # --- Family 3: Botanical & Earth (6) ---
    _make_oklch_palette("Sage Herbarium", "Botanical", (0.95, 0.016, 118), (0.89, 0.025, 122), (0.44, 0.07, 142), (0.65, 0.06, 134), (0.58, 0.11, 48), (0.22, 0.03, 145)),
    _make_oklch_palette("Terracotta Olive", "Botanical", (0.95, 0.018, 78), (0.88, 0.030, 74), (0.54, 0.11, 42), (0.46, 0.07, 128), (0.72, 0.10, 72), (0.22, 0.03, 50)),
    _make_oklch_palette("Forest Canopy", "Botanical", (0.20, 0.04, 148), (0.28, 0.05, 144), (0.54, 0.09, 138), (0.72, 0.09, 108), (0.78, 0.11, 68), (0.94, 0.02, 110)),
    _make_oklch_palette("Linen Eucalyptus", "Botanical", (0.96, 0.014, 92), (0.90, 0.020, 100), (0.50, 0.065, 165), (0.68, 0.055, 158), (0.62, 0.09, 55), (0.23, 0.025, 168)),
    _make_oklch_palette("Desert Clay", "Botanical", (0.94, 0.022, 68), (0.87, 0.035, 62), (0.55, 0.11, 38), (0.68, 0.09, 58), (0.42, 0.06, 155), (0.22, 0.03, 40)),
    _make_oklch_palette("Moss & Ochre", "Botanical", (0.93, 0.020, 96), (0.86, 0.030, 94), (0.40, 0.07, 126), (0.64, 0.11, 82), (0.52, 0.10, 42), (0.20, 0.03, 120)),

    # --- Family 4: Swiss & Bauhaus (6) ---
    _make_oklch_palette("Bauhaus Primary", "Bauhaus", (0.95, 0.015, 88), (0.89, 0.022, 85), (0.52, 0.17, 28), (0.42, 0.14, 258), (0.78, 0.15, 86), (0.16, 0.01, 250)),
    _make_oklch_palette("Zurich Poster", "Bauhaus", (0.96, 0.008, 80), (0.90, 0.014, 80), (0.22, 0.02, 260), (0.55, 0.17, 26), (0.68, 0.13, 55), (0.14, 0.01, 260)),
    _make_oklch_palette("Mid-Century Mustard", "Bauhaus", (0.94, 0.022, 86), (0.88, 0.032, 82), (0.68, 0.13, 82), (0.42, 0.09, 198), (0.54, 0.14, 34), (0.20, 0.02, 60)),
    _make_oklch_palette("Brutalist Concrete", "Bauhaus", (0.86, 0.008, 90), (0.78, 0.010, 90), (0.26, 0.015, 255), (0.48, 0.02, 255), (0.58, 0.17, 32), (0.15, 0.01, 255)),
    _make_oklch_palette("Kandinsky Studio", "Bauhaus", (0.95, 0.018, 92), (0.89, 0.024, 90), (0.40, 0.13, 252), (0.62, 0.14, 152), (0.60, 0.16, 22), (0.17, 0.015, 255)),
    _make_oklch_palette("Archival Ink", "Bauhaus", (0.96, 0.016, 82), (0.90, 0.022, 78), (0.24, 0.03, 252), (0.52, 0.09, 222), (0.64, 0.13, 38), (0.15, 0.02, 250)),

    # --- Family 5: Tech, Data & Sci-Fi (6) ---
    _make_oklch_palette("Cyber Telemetry", "Tech", (0.15, 0.025, 252), (0.22, 0.035, 248), (0.72, 0.13, 202), (0.58, 0.14, 262), (0.82, 0.14, 165), (0.94, 0.02, 210)),
    _make_oklch_palette("Quantum Indigo", "Tech", (0.16, 0.04, 275), (0.23, 0.05, 272), (0.64, 0.15, 288), (0.72, 0.13, 212), (0.82, 0.12, 182), (0.95, 0.015, 260)),
    _make_oklch_palette("Blueprint Cyan", "Tech", (0.24, 0.07, 252), (0.31, 0.08, 250), (0.82, 0.07, 220), (0.68, 0.10, 232), (0.88, 0.09, 86), (0.97, 0.01, 220)),
    _make_oklch_palette("Radar Matrix", "Tech", (0.14, 0.025, 165), (0.21, 0.035, 165), (0.72, 0.14, 155), (0.55, 0.10, 175), (0.82, 0.13, 95), (0.93, 0.02, 155)),
    _make_oklch_palette("Graphite Signal", "Tech", (0.18, 0.012, 260), (0.25, 0.018, 260), (0.68, 0.15, 38), (0.64, 0.11, 228), (0.84, 0.11, 78), (0.95, 0.01, 260)),
    _make_oklch_palette("Light Telemetry", "Tech", (0.97, 0.008, 228), (0.91, 0.018, 226), (0.38, 0.11, 245), (0.58, 0.12, 200), (0.62, 0.15, 28), (0.18, 0.025, 248)),

    # --- Family 6: Heritage, Batik & Print (6) ---
    _make_oklch_palette("Sogan Keraton", "Heritage", (0.94, 0.024, 78), (0.87, 0.035, 74), (0.36, 0.07, 52), (0.56, 0.10, 62), (0.26, 0.05, 252), (0.18, 0.03, 45)),
    _make_oklch_palette("Indigo Shibori", "Heritage", (0.96, 0.012, 85), (0.90, 0.020, 240), (0.30, 0.08, 258), (0.52, 0.09, 248), (0.66, 0.11, 42), (0.18, 0.04, 260)),
    _make_oklch_palette("Kyoto Vermilion", "Heritage", (0.95, 0.016, 84), (0.89, 0.024, 80), (0.52, 0.15, 28), (0.34, 0.05, 248), (0.76, 0.11, 82), (0.17, 0.02, 40)),
    _make_oklch_palette("Moroccan Zellige", "Heritage", (0.96, 0.014, 82), (0.90, 0.022, 80), (0.42, 0.10, 215), (0.58, 0.11, 45), (0.72, 0.12, 78), (0.20, 0.03, 220)),
    _make_oklch_palette("Risograph Coral", "Heritage", (0.96, 0.016, 86), (0.91, 0.024, 84), (0.62, 0.15, 24), (0.42, 0.11, 242), (0.78, 0.12, 90), (0.20, 0.04, 248)),
    _make_oklch_palette("Woodcut Sepia", "Heritage", (0.94, 0.022, 82), (0.88, 0.030, 78), (0.30, 0.05, 55), (0.50, 0.07, 62), (0.64, 0.10, 42), (0.18, 0.03, 50)),

    # --- Family 7: Modern Pastel & Aurora (6) ---
    _make_oklch_palette("Aurora Mist", "Modern", (0.18, 0.035, 268), (0.26, 0.045, 260), (0.72, 0.13, 178), (0.68, 0.14, 315), (0.84, 0.11, 95), (0.96, 0.015, 240)),
    _make_oklch_palette("Blush Editorial", "Modern", (0.96, 0.018, 22), (0.91, 0.028, 26), (0.56, 0.10, 14), (0.70, 0.08, 42), (0.42, 0.07, 168), (0.22, 0.03, 18)),
    _make_oklch_palette("Nordic Lilac", "Modern", (0.96, 0.014, 300), (0.91, 0.024, 298), (0.48, 0.11, 292), (0.68, 0.09, 325), (0.70, 0.11, 165), (0.20, 0.03, 290)),
    _make_oklch_palette("Coastal Sand", "Modern", (0.96, 0.016, 80), (0.90, 0.025, 76), (0.48, 0.09, 212), (0.66, 0.08, 195), (0.68, 0.11, 48), (0.21, 0.03, 220)),
    _make_oklch_palette("Sunset Silk", "Modern", (0.96, 0.018, 66), (0.90, 0.030, 58), (0.58, 0.14, 28), (0.68, 0.12, 62), (0.44, 0.11, 295), (0.20, 0.03, 28)),
    _make_oklch_palette("Celadon Mist", "Modern", (0.95, 0.016, 162), (0.89, 0.025, 162), (0.46, 0.08, 175), (0.66, 0.07, 152), (0.64, 0.12, 34), (0.19, 0.03, 180)),
]

PALETTE_BY_NAME: Dict[str, Palette] = {p.name: p for p in CURATED_PALETTES}
PALETTE_FAMILIES: List[str] = sorted({p.family for p in CURATED_PALETTES})


def get_palette(name: str | None = None, family: str | None = None, rng: random.Random | None = None) -> Palette:
    if name and name in PALETTE_BY_NAME:
        return PALETTE_BY_NAME[name]
    pool = CURATED_PALETTES
    if family and family != "All":
        filtered = [p for p in CURATED_PALETTES if p.family.lower() == family.lower()]
        if filtered:
            pool = filtered
    r = rng or random.Random()
    return r.choice(pool)


def generate_harmonic_variant(base: Palette, rng: random.Random) -> Palette:
    """Create a fresh OKLCH harmonic variant while preserving 60-30-10 & contrast guards."""
    hue_shift = rng.uniform(-28.0, 28.0)
    l_shift = rng.uniform(-0.03, 0.03)

    def _shift(hx: str, h_mult: float = 1.0, l_mult: float = 1.0) -> str:
        L, C, H = rgb_to_oklch(hex_to_rgb(hx))
        return rgb_to_hex(oklch_to_rgb(
            clamp(L + l_shift * l_mult, 0.08, 0.98),
            clamp(C * rng.uniform(0.92, 1.08), 0.0, 0.22),
            (H + hue_shift * h_mult) % 360.0,
        ))

    bg = _shift(base.bg, 0.5, 0.5)
    surface = _shift(base.surface, 0.5, 0.5)
    primary = ensure_contrast(_shift(base.primary, 1.0, 1.0), bg, 2.3)
    secondary = ensure_contrast(_shift(base.secondary, 1.2, 1.0), bg, 1.7)
    accent = ensure_contrast(_shift(base.accent, 1.5, 0.8), bg, 2.5)
    ink = ensure_contrast(_shift(base.ink, 0.5, 0.5), bg, 4.5)
    return Palette(
        name=f"{base.name} Variant",
        family=base.family,
        bg=bg,
        surface=surface,
        primary=primary,
        secondary=secondary,
        accent=accent,
        ink=ink,
    )
