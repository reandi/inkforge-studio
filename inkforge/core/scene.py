"""Single Scene Graph for InkForge Studio.

One unified in-memory geometry representation drives identical SVG, EPS, and JPG outputs.
Strictly zero opacity/alpha attributes, zero filters, zero masks, zero clipPaths, zero images, zero live text.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Union


Point = Tuple[float, float]


@dataclass(frozen=True)
class GradientStop:
    offset: float  # 0.0 .. 1.0
    color: str     # Solid #RRGGBB only


@dataclass(frozen=True)
class LinearGradient:
    id: str
    x1: float
    y1: float
    x2: float
    y2: float
    stops: Tuple[GradientStop, ...]


@dataclass(frozen=True)
class RadialGradient:
    id: str
    cx: float
    cy: float
    r: float
    fx: Optional[float] = None
    fy: Optional[float] = None
    stops: Tuple[GradientStop, ...] = ()


FillStyle = Union[str, LinearGradient, RadialGradient, None]


@dataclass
class PathCommand:
    """Normalized vector path command.

    Supported commands:
      - 'M': (x, y)
      - 'L': (x, y)
      - 'C': (x1, y1, x2, y2, x, y)
      - 'Z': ()
    """
    cmd: str
    args: Tuple[float, ...] = ()


@dataclass
class VectorPath:
    """Single atomic vector element in the Scene Graph."""
    commands: List[PathCommand]
    fill: FillStyle = None
    stroke: Optional[str] = None
    stroke_width: float = 0.0
    stroke_linecap: str = "round"      # butt | round | square
    stroke_linejoin: str = "round"     # miter | round | bevel
    fill_rule: str = "nonzero"         # nonzero | evenodd
    role: str = "artwork"              # background | artwork | accent | placeholder | shadow | grain
    closed: bool = True

    def is_empty(self) -> bool:
        return len(self.commands) < 2

    def clone(self) -> "VectorPath":
        return VectorPath(
            commands=[PathCommand(c.cmd, c.args) for c in self.commands],
            fill=self.fill,
            stroke=self.stroke,
            stroke_width=self.stroke_width,
            stroke_linecap=self.stroke_linecap,
            stroke_linejoin=self.stroke_linejoin,
            fill_rule=self.fill_rule,
            role=self.role,
            closed=self.closed,
        )


@dataclass
class Layer:
    """Named vector layer (English microstock standard: 01_Background, 02_Main_Artwork, 03_Accents, 04_Placeholder)."""
    name: str
    paths: List[VectorPath] = field(default_factory=list)

    def add(self, path: VectorPath) -> None:
        if not path.is_empty():
            self.paths.append(path)


@dataclass
class SceneDocument:
    """Root Single Scene Graph container with artboard in PostScript points (1 unit = 1 pt)."""
    width: float
    height: float
    layers: List[Layer] = field(default_factory=list)
    metadata: Dict[str, object] = field(default_factory=dict)
    _grad_counter: int = 0

    def __post_init__(self) -> None:
        if not self.layers:
            self.layers = [
                Layer("01_Background"),
                Layer("02_Main_Artwork"),
                Layer("03_Accents"),
                Layer("04_Placeholder"),
            ]

    def get_layer(self, name: str) -> Layer:
        for layer in self.layers:
            if layer.name == name:
                return layer
        new_layer = Layer(name)
        self.layers.append(new_layer)
        return new_layer

    def next_gradient_id(self, prefix: str = "grad") -> str:
        self._grad_counter += 1
        return f"{prefix}_{self._grad_counter:04d}"

    def add_polygon(
        self,
        points: List[Point],
        fill: FillStyle = None,
        stroke: Optional[str] = None,
        stroke_width: float = 0.0,
        layer: str = "02_Main_Artwork",
        role: str = "artwork",
        fill_rule: str = "nonzero",
    ) -> Optional[VectorPath]:
        if len(points) < 3:
            return None
        cmds = [PathCommand("M", (float(points[0][0]), float(points[0][1])))]
        for x, y in points[1:]:
            cmds.append(PathCommand("L", (float(x), float(y))))
        cmds.append(PathCommand("Z", ()))
        vp = VectorPath(
            commands=cmds,
            fill=fill,
            stroke=stroke,
            stroke_width=float(stroke_width),
            fill_rule=fill_rule,
            role=role,
            closed=True,
        )
        self.get_layer(layer).add(vp)
        return vp

    def add_compound_polygons(
        self,
        rings: List[List[Point]],
        fill: FillStyle = None,
        stroke: Optional[str] = None,
        stroke_width: float = 0.0,
        layer: str = "02_Main_Artwork",
        role: str = "artwork",
        fill_rule: str = "evenodd",
    ) -> Optional[VectorPath]:
        cmds: List[PathCommand] = []
        for pts in rings:
            if len(pts) < 3:
                continue
            cmds.append(PathCommand("M", (float(pts[0][0]), float(pts[0][1]))))
            for x, y in pts[1:]:
                cmds.append(PathCommand("L", (float(x), float(y))))
            cmds.append(PathCommand("Z", ()))
        if not cmds:
            return None
        vp = VectorPath(
            commands=cmds,
            fill=fill,
            stroke=stroke,
            stroke_width=float(stroke_width),
            fill_rule=fill_rule,
            role=role,
            closed=True,
        )
        self.get_layer(layer).add(vp)
        return vp

    def add_polyline(
        self,
        points: List[Point],
        stroke: str,
        stroke_width: float = 2.0,
        layer: str = "02_Main_Artwork",
        role: str = "artwork",
        closed: bool = False,
        fill: FillStyle = None,
        linecap: str = "round",
        linejoin: str = "round",
    ) -> Optional[VectorPath]:
        if len(points) < 2:
            return None
        cmds = [PathCommand("M", (float(points[0][0]), float(points[0][1])))]
        for x, y in points[1:]:
            cmds.append(PathCommand("L", (float(x), float(y))))
        if closed:
            cmds.append(PathCommand("Z", ()))
        vp = VectorPath(
            commands=cmds,
            fill=fill,
            stroke=stroke,
            stroke_width=float(stroke_width),
            stroke_linecap=linecap,
            stroke_linejoin=linejoin,
            role=role,
            closed=closed,
        )
        self.get_layer(layer).add(vp)
        return vp

    def add_rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: FillStyle = None,
        stroke: Optional[str] = None,
        stroke_width: float = 0.0,
        layer: str = "02_Main_Artwork",
        role: str = "artwork",
        rx: float = 0.0,
    ) -> Optional[VectorPath]:
        if w <= 0 or h <= 0:
            return None
        if rx <= 0.0:
            pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
            return self.add_polygon(pts, fill=fill, stroke=stroke, stroke_width=stroke_width, layer=layer, role=role)
        r = min(rx, w * 0.5, h * 0.5)
        k = 0.5522847498 * r
        cmds = [
            PathCommand("M", (x + r, y)),
            PathCommand("L", (x + w - r, y)),
            PathCommand("C", (x + w - r + k, y, x + w, y + r - k, x + w, y + r)),
            PathCommand("L", (x + w, y + h - r)),
            PathCommand("C", (x + w, y + h - r + k, x + w - r + k, y + h, x + w - r, y + h)),
            PathCommand("L", (x + r, y + h)),
            PathCommand("C", (x + r - k, y + h, x, y + h - r + k, x, y + h - r)),
            PathCommand("L", (x, y + r)),
            PathCommand("C", (x, y + r - k, x + r - k, y, x + r, y)),
            PathCommand("Z", ()),
        ]
        vp = VectorPath(commands=cmds, fill=fill, stroke=stroke, stroke_width=float(stroke_width), role=role, closed=True)
        self.get_layer(layer).add(vp)
        return vp

    def add_circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: FillStyle = None,
        stroke: Optional[str] = None,
        stroke_width: float = 0.0,
        layer: str = "02_Main_Artwork",
        role: str = "artwork",
    ) -> Optional[VectorPath]:
        if r <= 0:
            return None
        k = 0.5522847498 * r
        cmds = [
            PathCommand("M", (cx + r, cy)),
            PathCommand("C", (cx + r, cy + k, cx + k, cy + r, cx, cy + r)),
            PathCommand("C", (cx - k, cy + r, cx - r, cy + k, cx - r, cy)),
            PathCommand("C", (cx - r, cy - k, cx - k, cy - r, cx, cy - r)),
            PathCommand("C", (cx + k, cy - r, cx + r, cy - k, cx + r, cy)),
            PathCommand("Z", ()),
        ]
        vp = VectorPath(commands=cmds, fill=fill, stroke=stroke, stroke_width=float(stroke_width), role=role, closed=True)
        self.get_layer(layer).add(vp)
        return vp

    def add_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: FillStyle = None,
        stroke: Optional[str] = None,
        stroke_width: float = 0.0,
        layer: str = "02_Main_Artwork",
        role: str = "artwork",
    ) -> Optional[VectorPath]:
        if rx <= 0 or ry <= 0:
            return None
        kx = 0.5522847498 * rx
        ky = 0.5522847498 * ry
        cmds = [
            PathCommand("M", (cx + rx, cy)),
            PathCommand("C", (cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry)),
            PathCommand("C", (cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy)),
            PathCommand("C", (cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry)),
            PathCommand("C", (cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy)),
            PathCommand("Z", ()),
        ]
        vp = VectorPath(commands=cmds, fill=fill, stroke=stroke, stroke_width=float(stroke_width), role=role, closed=True)
        self.get_layer(layer).add(vp)
        return vp

    def add_cubic_bezier_path(
        self,
        start: Point,
        cubics: List[Tuple[float, float, float, float, float, float]],
        fill: FillStyle = None,
        stroke: Optional[str] = None,
        stroke_width: float = 0.0,
        closed: bool = False,
        layer: str = "02_Main_Artwork",
        role: str = "artwork",
    ) -> Optional[VectorPath]:
        if not cubics:
            return None
        cmds = [PathCommand("M", (float(start[0]), float(start[1])))]
        for c in cubics:
            cmds.append(PathCommand("C", tuple(float(v) for v in c)))
        if closed:
            cmds.append(PathCommand("Z", ()))
        vp = VectorPath(commands=cmds, fill=fill, stroke=stroke, stroke_width=float(stroke_width), role=role, closed=closed)
        self.get_layer(layer).add(vp)
        return vp

    def add_background(self, fill: FillStyle) -> VectorPath:
        bg_layer = self.get_layer("01_Background")
        # Keep background rect at the very bottom
        pts = [(0.0, 0.0), (self.width, 0.0), (self.width, self.height), (0.0, self.height)]
        cmds = [
            PathCommand("M", pts[0]),
            PathCommand("L", pts[1]),
            PathCommand("L", pts[2]),
            PathCommand("L", pts[3]),
            PathCommand("Z", ()),
        ]
        vp = VectorPath(commands=cmds, fill=fill, role="background", closed=True)
        bg_layer.paths.insert(0, vp)
        return vp

    def all_paths(self) -> List[VectorPath]:
        out: List[VectorPath] = []
        for layer in self.layers:
            out.extend(layer.paths)
        return out

    def all_gradients(self) -> List[Union[LinearGradient, RadialGradient]]:
        seen: Dict[str, Union[LinearGradient, RadialGradient]] = {}
        for vp in self.all_paths():
            if isinstance(vp.fill, (LinearGradient, RadialGradient)):
                seen[vp.fill.id] = vp.fill
        return list(seen.values())

    def total_path_count(self) -> int:
        return sum(len(layer.paths) for layer in self.layers)
