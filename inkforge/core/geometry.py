"""Computational Geometry Engine for InkForge Studio.

Implements:
- Exact Artboard Clipping (no <clipPath>):
  - Sutherland-Hodgman for polygons
  - Liang-Barsky for line segments
  - De Casteljau cubic Bezier subdivision + exact clipping
- Shapely stroke expansion to closed polygons
- Closed path enforcement & exact deduplication
- Poisson-Disk Sampling (Bridson's algorithm) for non-overlapping Terrazzo/organics
- Toroidal 3x3 wrap & 5 textile drop systems (Full-Drop, Half-Drop, Half-Brick, Hexagonal/Diamond, Mirror/Kaleidoscope)
"""

from __future__ import annotations

import hashlib
import math
import random
from typing import Iterable, List, Optional, Sequence, Tuple

from shapely.geometry import LineString, MultiPolygon, Polygon as ShapelyPolygon
from shapely.ops import unary_union

from .scene import PathCommand, Point, SceneDocument, VectorPath


# ---------------------------------------------------------------------------
# 1. Exact Clipping Algorithms (0 <clipPath>)
# ---------------------------------------------------------------------------

def liang_barsky_clip(
    x0: float, y0: float, x1: float, y1: float,
    xmin: float, ymin: float, xmax: float, ymax: float,
) -> Optional[Tuple[float, float, float, float]]:
    """Exact Liang-Barsky line-segment clipping against [xmin, xmax] x [ymin, ymax]."""
    dx = x1 - x0
    dy = y1 - y0
    p = (-dx, dx, -dy, dy)
    q = (x0 - xmin, xmax - x0, y0 - ymin, ymax - y0)
    u1, u2 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if abs(pi) < 1e-12:
            if qi < 0.0:
                return None
        else:
            t = qi / pi
            if pi < 0.0:
                if t > u2:
                    return None
                if t > u1:
                    u1 = t
            else:
                if t < u1:
                    return None
                if t < u2:
                    u2 = t
    return (x0 + u1 * dx, y0 + u1 * dy, x0 + u2 * dx, y0 + u2 * dy)


def sutherland_hodgman_clip(
    polygon: Sequence[Point],
    xmin: float, ymin: float, xmax: float, ymax: float,
) -> List[Point]:
    """Exact Sutherland-Hodgman polygon clipping against axis-aligned artboard rectangle."""
    if len(polygon) < 3:
        return []

    def _clip_edge(pts: List[Point], inside_fn, intersect_fn) -> List[Point]:
        if not pts:
            return []
        out: List[Point] = []
        s = pts[-1]
        s_in = inside_fn(s)
        for e in pts:
            e_in = inside_fn(e)
            if e_in:
                if not s_in:
                    out.append(intersect_fn(s, e))
                out.append(e)
            elif s_in:
                out.append(intersect_fn(s, e))
            s = e
            s_in = e_in
        return out

    def _ix(p1: Point, p2: Point, x_edge: float) -> Point:
        dx = p2[0] - p1[0]
        if abs(dx) < 1e-12:
            return (x_edge, p1[1])
        t = (x_edge - p1[0]) / dx
        return (x_edge, p1[1] + t * (p2[1] - p1[1]))

    def _iy(p1: Point, p2: Point, y_edge: float) -> Point:
        dy = p2[1] - p1[1]
        if abs(dy) < 1e-12:
            return (p1[0], y_edge)
        t = (y_edge - p1[1]) / dy
        return (p1[0] + t * (p2[0] - p1[0]), y_edge)

    pts = list(polygon)
    pts = _clip_edge(pts, lambda p: p[0] >= xmin, lambda a, b: _ix(a, b, xmin))
    pts = _clip_edge(pts, lambda p: p[0] <= xmax, lambda a, b: _ix(a, b, xmax))
    pts = _clip_edge(pts, lambda p: p[1] >= ymin, lambda a, b: _iy(a, b, ymin))
    pts = _clip_edge(pts, lambda p: p[1] <= ymax, lambda a, b: _iy(a, b, ymax))

    # Remove consecutive degenerate points
    cleaned: List[Point] = []
    for p in pts:
        if not cleaned or math.hypot(p[0] - cleaned[-1][0], p[1] - cleaned[-1][1]) > 1e-5:
            cleaned.append(p)
    if len(cleaned) >= 2 and math.hypot(cleaned[0][0] - cleaned[-1][0], cleaned[0][1] - cleaned[-1][1]) <= 1e-5:
        cleaned.pop()
    return cleaned if len(cleaned) >= 3 else []


def de_casteljau_split(
    p0: Point, p1: Point, p2: Point, p3: Point, t: float = 0.5
) -> Tuple[Tuple[Point, Point, Point, Point], Tuple[Point, Point, Point, Point]]:
    """Split a cubic Bezier curve at parameter t via De Casteljau's algorithm."""
    def lerp(a: Point, b: Point) -> Point:
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    q0 = lerp(p0, p1)
    q1 = lerp(p1, p2)
    q2 = lerp(p2, p3)
    r0 = lerp(q0, q1)
    r1 = lerp(q1, q2)
    s = lerp(r0, r1)
    return ((p0, q0, r0, s), (s, r1, q2, p3))


def flatten_cubic_de_casteljau(
    p0: Point, p1: Point, p2: Point, p3: Point,
    tolerance: float = 0.35, max_depth: int = 8
) -> List[Point]:
    """Adaptive De Casteljau flattening of a cubic Bezier curve (excludes p0, includes p3)."""
    def _flatness(a: Point, b: Point, c: Point, d: Point) -> float:
        ux = 3.0 * b[0] - 2.0 * a[0] - d[0]
        uy = 3.0 * b[1] - 2.0 * a[1] - d[1]
        vx = 3.0 * c[0] - 2.0 * d[0] - a[0]
        vy = 3.0 * c[1] - 2.0 * d[1] - a[1]
        return max(ux * ux, vx * vx) + max(uy * uy, vy * vy)

    tol_sq = 16.0 * tolerance * tolerance
    out: List[Point] = []

    def _recurse(a: Point, b: Point, c: Point, d: Point, depth: int) -> None:
        if depth >= max_depth or _flatness(a, b, c, d) <= tol_sq:
            out.append(d)
            return
        left, right = de_casteljau_split(a, b, c, d, 0.5)
        _recurse(*left, depth + 1)
        _recurse(*right, depth + 1)

    _recurse(p0, p1, p2, p3, 0)
    return out


def _commands_bbox(commands: Sequence[PathCommand]) -> Tuple[float, float, float, float]:
    xs: List[float] = []
    ys: List[float] = []
    for c in commands:
        if c.cmd in ("M", "L"):
            xs.append(c.args[0])
            ys.append(c.args[1])
        elif c.cmd == "C":
            xs.extend((c.args[0], c.args[2], c.args[4]))
            ys.extend((c.args[1], c.args[3], c.args[5]))
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))


def path_to_subpaths_points(vp: VectorPath, flatness: float = 0.45) -> List[Tuple[List[Point], bool]]:
    """Convert PathCommands to list of (points, is_closed) subpaths using adaptive De Casteljau."""
    subpaths: List[Tuple[List[Point], bool]] = []
    cur: List[Point] = []
    cur_pt: Point = (0.0, 0.0)
    start_pt: Point = (0.0, 0.0)

    for c in vp.commands:
        if c.cmd == "M":
            if cur:
                subpaths.append((cur, False))
            cur_pt = (c.args[0], c.args[1])
            start_pt = cur_pt
            cur = [cur_pt]
        elif c.cmd == "L":
            nxt = (c.args[0], c.args[1])
            if not cur:
                cur = [nxt]
            else:
                cur.append(nxt)
            cur_pt = nxt
        elif c.cmd == "C":
            p1 = (c.args[0], c.args[1])
            p2 = (c.args[2], c.args[3])
            p3 = (c.args[4], c.args[5])
            pts = flatten_cubic_de_casteljau(cur_pt, p1, p2, p3, tolerance=flatness)
            cur.extend(pts)
            cur_pt = p3
        elif c.cmd == "Z":
            if cur:
                subpaths.append((cur, True))
                cur = []
            cur_pt = start_pt
    if cur:
        subpaths.append((cur, vp.closed))
    return subpaths


def clip_vector_path_to_artboard(
    vp: VectorPath,
    width: float,
    height: float,
    flatness: float = 0.45,
) -> List[VectorPath]:
    """Exact artboard clipping of any VectorPath to [0, width] x [0, height].

    Fast path: if all control points are strictly inside [0, width] x [0, height],
    preserve original cubic Bezier curves untouched.
    Otherwise:
      - Closed filled paths: flatten curves via De Casteljau, clip with Sutherland-Hodgman
      - Open stroked paths: flatten curves via De Casteljau, clip segments with Liang-Barsky
    """
    xmin, ymin, xmax, ymax = _commands_bbox(vp.commands)
    eps = 1e-4
    if xmin >= -eps and ymin >= -eps and xmax <= width + eps and ymax <= height + eps:
        # Clamp tiny floating-point epsilons to exact [0, W] x [0, H]
        clamped_cmds: List[PathCommand] = []
        for c in vp.commands:
            if c.cmd in ("M", "L"):
                clamped_cmds.append(PathCommand(c.cmd, (
                    max(0.0, min(width, c.args[0])),
                    max(0.0, min(height, c.args[1])),
                )))
            elif c.cmd == "C":
                clamped_cmds.append(PathCommand("C", (
                    max(0.0, min(width, c.args[0])),
                    max(0.0, min(height, c.args[1])),
                    max(0.0, min(width, c.args[2])),
                    max(0.0, min(height, c.args[3])),
                    max(0.0, min(width, c.args[4])),
                    max(0.0, min(height, c.args[5])),
                )))
            else:
                clamped_cmds.append(c)
        cp = vp.clone()
        cp.commands = clamped_cmds
        return [cp]

    # Completely outside
    if xmax < 0.0 or ymax < 0.0 or xmin > width or ymin > height:
        return []

    subpaths = path_to_subpaths_points(vp, flatness=flatness)
    out_paths: List[VectorPath] = []

    if vp.fill is not None:
        # Compound closed path (preserve evenodd holes if multiple rings)
        clipped_rings: List[List[Point]] = []
        for pts, _is_closed in subpaths:
            if len(pts) < 3:
                continue
            clipped = sutherland_hodgman_clip(pts, 0.0, 0.0, width, height)
            if len(clipped) >= 3:
                clipped_rings.append(clipped)
        if clipped_rings:
            cmds: List[PathCommand] = []
            for ring in clipped_rings:
                cmds.append(PathCommand("M", ring[0]))
                for pt in ring[1:]:
                    cmds.append(PathCommand("L", pt))
                cmds.append(PathCommand("Z", ()))
            new_vp = VectorPath(
                commands=cmds,
                fill=vp.fill,
                stroke=vp.stroke if len(clipped_rings) == 1 else None,
                stroke_width=vp.stroke_width if len(clipped_rings) == 1 else 0.0,
                stroke_linecap=vp.stroke_linecap,
                stroke_linejoin=vp.stroke_linejoin,
                fill_rule=vp.fill_rule,
                role=vp.role,
                closed=True,
            )
            out_paths.append(new_vp)
    elif vp.stroke is not None and vp.stroke_width > 0.0:
        # Open or stroked polyline -> clip each segment via Liang-Barsky and stitch contiguous chains
        for pts, is_closed in subpaths:
            if len(pts) < 2:
                continue
            seg_pts = list(pts) + ([pts[0]] if is_closed else [])
            chains: List[List[Point]] = []
            current_chain: List[Point] = []
            for i in range(len(seg_pts) - 1):
                a, b = seg_pts[i], seg_pts[i + 1]
                clipped = liang_barsky_clip(a[0], a[1], b[0], b[1], 0.0, 0.0, width, height)
                if clipped is None:
                    if len(current_chain) >= 2:
                        chains.append(current_chain)
                    current_chain = []
                else:
                    cx0, cy0, cx1, cy1 = clipped
                    if not current_chain:
                        current_chain = [(cx0, cy0), (cx1, cy1)]
                    else:
                        if math.hypot(cx0 - current_chain[-1][0], cy0 - current_chain[-1][1]) < 1e-3:
                            current_chain.append((cx1, cy1))
                        else:
                            if len(current_chain) >= 2:
                                chains.append(current_chain)
                            current_chain = [(cx0, cy0), (cx1, cy1)]
            if len(current_chain) >= 2:
                chains.append(current_chain)

            for ch in chains:
                cmds = [PathCommand("M", ch[0])] + [PathCommand("L", p) for p in ch[1:]]
                out_paths.append(VectorPath(
                    commands=cmds,
                    fill=None,
                    stroke=vp.stroke,
                    stroke_width=vp.stroke_width,
                    stroke_linecap=vp.stroke_linecap,
                    stroke_linejoin=vp.stroke_linejoin,
                    role=vp.role,
                    closed=False,
                ))

    return out_paths


# ---------------------------------------------------------------------------
# 2. Expand Stroke to Closed Polygons via Shapely
# ---------------------------------------------------------------------------

def expand_stroke_to_polygons(vp: VectorPath, flatness: float = 0.5) -> List[VectorPath]:
    """Convert a stroked VectorPath into closed filled polygon(s) using Shapely buffer."""
    if not vp.stroke or vp.stroke_width <= 0.0:
        return [vp]

    cap_map = {"round": 1, "butt": 2, "square": 3}
    join_map = {"round": 1, "miter": 2, "bevel": 3}
    cap_style = cap_map.get(vp.stroke_linecap, 1)
    join_style = join_map.get(vp.stroke_linejoin, 1)

    subpaths = path_to_subpaths_points(vp, flatness=flatness)
    geoms = []
    for pts, is_closed in subpaths:
        if len(pts) < 2:
            continue
        coords = list(pts) + ([pts[0]] if is_closed and pts[0] != pts[-1] else [])
        try:
            ls = LineString(coords)
            if ls.length < 1e-4:
                continue
            buf = ls.buffer(
                vp.stroke_width * 0.5,
                quad_segs=6,
                cap_style=cap_style,
                join_style=join_style,
            )
            if not buf.is_empty:
                geoms.append(buf)
        except Exception:
            continue

    if not geoms:
        return []

    merged = unary_union(geoms)
    polys: List[ShapelyPolygon] = []
    if isinstance(merged, ShapelyPolygon):
        polys = [merged]
    elif isinstance(merged, MultiPolygon):
        polys = list(merged.geoms)
    elif hasattr(merged, "geoms"):
        for g in merged.geoms:
            if isinstance(g, ShapelyPolygon):
                polys.append(g)

    results: List[VectorPath] = []
    for poly in polys:
        ext = list(poly.exterior.coords)
        if len(ext) < 4:
            continue
        rings = [ext[:-1]]
        for interior in poly.interiors:
            ic = list(interior.coords)
            if len(ic) >= 4:
                rings.append(ic[:-1])
        cmds: List[PathCommand] = []
        for ring in rings:
            cmds.append(PathCommand("M", (float(ring[0][0]), float(ring[0][1]))))
            for x, y in ring[1:]:
                cmds.append(PathCommand("L", (float(x), float(y))))
            cmds.append(PathCommand("Z", ()))
        results.append(VectorPath(
            commands=cmds,
            fill=vp.stroke,
            stroke=None,
            stroke_width=0.0,
            fill_rule="evenodd" if len(rings) > 1 else "nonzero",
            role=vp.role,
            closed=True,
        ))
    return results


# ---------------------------------------------------------------------------
# 3. Path Normalization, Closed Enforcement & Deduplication
# ---------------------------------------------------------------------------

def path_signature(vp: VectorPath) -> str:
    """Stable geometric + style fingerprint for exact duplicate elimination."""
    parts = [
        str(vp.fill.id if hasattr(vp.fill, "id") else vp.fill),
        str(vp.stroke),
        f"{vp.stroke_width:.2f}",
        vp.fill_rule,
        "1" if vp.closed else "0",
    ]
    for c in vp.commands:
        args_s = ",".join(f"{v:.2f}" for v in c.args)
        parts.append(f"{c.cmd}:{args_s}")
    return hashlib.sha1("|".join(parts).encode("ascii")).hexdigest()


def normalize_and_clip_document(
    doc: SceneDocument,
    expand_strokes: bool = False,
) -> SceneDocument:
    """Clip all paths exactly to artboard, enforce closed filled paths, optionally expand strokes, remove duplicates."""
    seen_sigs = set()
    for layer in doc.layers:
        new_paths: List[VectorPath] = []
        for vp in layer.paths:
            if vp.is_empty():
                continue
            # Ensure all filled paths are explicitly closed with Z
            if vp.fill is not None:
                vp.closed = True
                if vp.commands and vp.commands[-1].cmd != "Z":
                    vp.commands.append(PathCommand("Z", ()))

            # If path has both fill and stroke and expand_strokes is requested, split into fill + expanded stroke
            candidates: List[VectorPath] = []
            if expand_strokes and vp.stroke is not None and vp.stroke_width > 0.0:
                if vp.fill is not None:
                    fill_only = vp.clone()
                    fill_only.stroke = None
                    fill_only.stroke_width = 0.0
                    candidates.append(fill_only)
                candidates.extend(expand_stroke_to_polygons(vp))
            else:
                candidates.append(vp)

            for cand in candidates:
                clipped_list = clip_vector_path_to_artboard(cand, doc.width, doc.height)
                for cl in clipped_list:
                    if cl.fill is not None and cl.commands and cl.commands[-1].cmd != "Z":
                        cl.commands.append(PathCommand("Z", ()))
                        cl.closed = True
                    sig = path_signature(cl)
                    if sig not in seen_sigs:
                        seen_sigs.add(sig)
                        new_paths.append(cl)
        layer.paths = new_paths
    return doc


# ---------------------------------------------------------------------------
# 4. Poisson-Disk Sampling (Bridson's Algorithm, Toroidal & Standard)
# ---------------------------------------------------------------------------

def poisson_disk_samples(
    width: float,
    height: float,
    min_dist: float,
    rng: random.Random,
    k: int = 30,
    toroidal: bool = False,
    max_points: int = 400,
) -> List[Point]:
    """Bridson's fast Poisson-disk sampling ensuring strict minimum distance (with optional toroidal wrap)."""
    cell_size = min_dist / math.sqrt(2.0)
    grid_w = max(1, int(math.ceil(width / cell_size)))
    grid_h = max(1, int(math.ceil(height / cell_size)))
    grid: List[Optional[int]] = [None] * (grid_w * grid_h)

    points: List[Point] = []
    active: List[int] = []

    def _grid_idx(x: float, y: float) -> Tuple[int, int]:
        return (int(x / cell_size) % grid_w, int(y / cell_size) % grid_h)

    def _dist_sq(a: Point, b: Point) -> float:
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        if toroidal:
            if dx > width * 0.5:
                dx = width - dx
            if dy > height * 0.5:
                dy = height - dy
        return dx * dx + dy * dy

    def _fits(cand: Point) -> bool:
        gx, gy = _grid_idx(cand[0], cand[1])
        min_d2 = min_dist * min_dist
        for oy in range(-2, 3):
            for ox in range(-2, 3):
                nx = gx + ox
                ny = gy + oy
                if toroidal:
                    nx %= grid_w
                    ny %= grid_h
                elif nx < 0 or nx >= grid_w or ny < 0 or ny >= grid_h:
                    continue
                idx = grid[ny * grid_w + nx]
                if idx is not None and _dist_sq(cand, points[idx]) < min_d2:
                    return False
        return True

    first = (rng.uniform(0.0, width), rng.uniform(0.0, height))
    points.append(first)
    active.append(0)
    fx, fy = _grid_idx(*first)
    grid[fy * grid_w + fx] = 0

    while active and len(points) < max_points:
        ai = rng.randrange(len(active))
        base = points[active[ai]]
        found = False
        for _ in range(k):
            ang = rng.uniform(0.0, math.tau)
            rad = rng.uniform(min_dist, 2.0 * min_dist)
            cx = base[0] + rad * math.cos(ang)
            cy = base[1] + rad * math.sin(ang)
            if toroidal:
                cx %= width
                cy %= height
            elif cx < 0.0 or cx >= width or cy < 0.0 or cy >= height:
                continue
            cand = (cx, cy)
            if _fits(cand):
                idx = len(points)
                points.append(cand)
                active.append(idx)
                gx, gy = _grid_idx(cx, cy)
                grid[gy * grid_w + gx] = idx
                found = True
                break
        if not found:
            active.pop(ai)

    return points


# ---------------------------------------------------------------------------
# 5. Seamless Toroidal 3x3 Wrap & 5 Textile Drop Layout Systems
# ---------------------------------------------------------------------------

DROP_LAYOUTS = (
    "Full-Drop",
    "Half-Drop",
    "Half-Brick",
    "Hexagonal/Diamond",
    "Mirror/Kaleidoscope",
)


def transform_points(
    pts: Sequence[Point],
    dx: float = 0.0,
    dy: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    rot_rad: float = 0.0,
    origin: Point = (0.0, 0.0),
) -> List[Point]:
    ox, oy = origin
    ca, sa = math.cos(rot_rad), math.sin(rot_rad)
    out: List[Point] = []
    for x, y in pts:
        lx = (x - ox) * scale_x
        ly = (y - oy) * scale_y
        rx = lx * ca - ly * sa + ox + dx
        ry = lx * sa + ly * ca + oy + dy
        out.append((rx, ry))
    return out


def toroidal_offsets(width: float, height: float) -> List[Tuple[float, float]]:
    """3x3 toroidal wrap offsets guaranteeing left==right and top==bottom edge continuity."""
    return [
        (ix * width, iy * height)
        for iy in (-1, 0, 1)
        for ix in (-1, 0, 1)
    ]


def drop_layout_instances(
    cx: float,
    cy: float,
    tile_w: float,
    tile_h: float,
    cols: int,
    rows: int,
    drop_layout: str = "Full-Drop",
) -> List[Tuple[float, float, float, float]]:
    """Return list of (center_x, center_y, flip_x, flip_y) placements in a seamless tile.

    Every drop layout guarantees exact mathematical periodicity over [0, tile_w] x [0, tile_h]
    when wrapped with toroidal 3x3 offsets:
      - Full-Drop: rectangular grid (cols x rows)
      - Half-Drop: odd columns shifted vertically by +0.5*cell_h (requires even cols)
      - Half-Brick: odd rows shifted horizontally by +0.5*cell_w (requires even rows)
      - Hexagonal/Diamond: interleaved diamond lattice (2 sub-lattices, exact periodic)
      - Mirror/Kaleidoscope: 2x2 dihedral mirror symmetry (flip_x, flip_y) per super-cell
    """
    if drop_layout == "Half-Drop" and cols % 2 != 0:
        cols += 1
    if drop_layout == "Half-Brick" and rows % 2 != 0:
        rows += 1
    if drop_layout == "Mirror/Kaleidoscope":
        if cols % 2 != 0:
            cols += 1
        if rows % 2 != 0:
            rows += 1

    cell_w = tile_w / cols
    cell_h = tile_h / rows
    placements: List[Tuple[float, float, float, float]] = []

    if drop_layout == "Full-Drop":
        for r in range(rows):
            for c in range(cols):
                placements.append(((c + 0.5) * cell_w + cx, (r + 0.5) * cell_h + cy, 1.0, 1.0))

    elif drop_layout == "Half-Drop":
        for r in range(rows):
            for c in range(cols):
                y_off = 0.5 * cell_h if (c % 2 == 1) else 0.0
                px = ((c + 0.5) * cell_w + cx) % tile_w
                py = ((r + 0.5) * cell_h + y_off + cy) % tile_h
                placements.append((px, py, 1.0, 1.0))

    elif drop_layout == "Half-Brick":
        for r in range(rows):
            for c in range(cols):
                x_off = 0.5 * cell_w if (r % 2 == 1) else 0.0
                px = ((c + 0.5) * cell_w + x_off + cx) % tile_w
                py = ((r + 0.5) * cell_h + cy) % tile_h
                placements.append((px, py, 1.0, 1.0))

    elif drop_layout == "Hexagonal/Diamond":
        for r in range(rows):
            for c in range(cols):
                px1 = ((c + 0.25) * cell_w + cx) % tile_w
                py1 = ((r + 0.25) * cell_h + cy) % tile_h
                px2 = ((c + 0.75) * cell_w + cx) % tile_w
                py2 = ((r + 0.75) * cell_h + cy) % tile_h
                placements.append((px1, py1, 1.0, 1.0))
                placements.append((px2, py2, 1.0, 1.0))

    elif drop_layout == "Mirror/Kaleidoscope":
        for r in range(rows):
            for c in range(cols):
                fx = -1.0 if (c % 2 == 1) else 1.0
                fy = -1.0 if (r % 2 == 1) else 1.0
                px = ((c + 0.5) * cell_w + cx) % tile_w
                py = ((r + 0.5) * cell_h + cy) % tile_h
                placements.append((px, py, fx, fy))

    else:
        for r in range(rows):
            for c in range(cols):
                placements.append(((c + 0.5) * cell_w + cx, (r + 0.5) * cell_h + cy, 1.0, 1.0))

    return placements


def add_toroidal_polygon(
    doc: SceneDocument,
    points: Sequence[Point],
    fill=None,
    stroke: Optional[str] = None,
    stroke_width: float = 0.0,
    layer: str = "02_Main_Artwork",
    role: str = "artwork",
) -> None:
    """Stamp a polygon across all overlapping 3x3 toroidal wrap positions for seamless edges."""
    if len(points) < 3:
        return
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w, h = doc.width, doc.height

    for ox, oy in toroidal_offsets(w, h):
        if max_x + ox < -1.0 or min_x + ox > w + 1.0 or max_y + oy < -1.0 or min_y + oy > h + 1.0:
            continue
        shifted = [(p[0] + ox, p[1] + oy) for p in points]
        doc.add_polygon(shifted, fill=fill, stroke=stroke, stroke_width=stroke_width, layer=layer, role=role)


def add_toroidal_polyline(
    doc: SceneDocument,
    points: Sequence[Point],
    stroke: str,
    stroke_width: float = 2.0,
    layer: str = "02_Main_Artwork",
    role: str = "artwork",
    closed: bool = False,
) -> None:
    """Stamp a polyline across all overlapping 3x3 toroidal wrap positions for seamless edges."""
    if len(points) < 2:
        return
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w, h = doc.width, doc.height
    pad = stroke_width + 2.0

    for ox, oy in toroidal_offsets(w, h):
        if max_x + ox < -pad or min_x + ox > w + pad or max_y + oy < -pad or min_y + oy > h + pad:
            continue
        shifted = [(p[0] + ox, p[1] + oy) for p in points]
        doc.add_polyline(shifted, stroke=stroke, stroke_width=stroke_width, layer=layer, role=role, closed=closed)


def regular_polygon_points(cx: float, cy: float, r: float, sides: int, rot_rad: float = 0.0) -> List[Point]:
    return [
        (cx + r * math.cos(rot_rad + math.tau * i / sides), cy + r * math.sin(rot_rad + math.tau * i / sides))
        for i in range(sides)
    ]


def star_polygon_points(cx: float, cy: float, r_outer: float, r_inner: float, points_n: int, rot_rad: float = -math.pi / 2) -> List[Point]:
    pts: List[Point] = []
    for i in range(points_n * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = rot_rad + math.pi * i / points_n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
