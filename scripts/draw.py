"""Small hidden-line drawing helper for the case previews. Z points up in every picture."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepLib import BRepLib
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Shape

INK, SOFT, PAPER, ACCENT = "#21251e", "#8b9184", "#ffffff", "#dd5730"


@dataclass
class Drawing:
    sharp: list[np.ndarray]  # visible sharp edges and outlines
    smooth: list[np.ndarray]  # visible tangent edges, drawn lighter

    @property
    def bounds(self) -> tuple[np.ndarray, np.ndarray]:
        points = np.vstack(self.sharp + self.smooth)
        return points.min(axis=0), points.max(axis=0)


def _lines(compound: TopoDS_Shape | None, deflection: float) -> list[np.ndarray]:
    if compound is None or compound.IsNull():
        return []
    BRepLib.BuildCurves3d_s(compound)
    result = []
    explorer = TopExp_Explorer(compound, TopAbs_EDGE)
    while explorer.More():
        sampled = GCPnts_QuasiUniformDeflection(BRepAdaptor_Curve(TopoDS.Edge_s(explorer.Current())), deflection)
        if sampled.IsDone():
            points = [sampled.Value(i + 1) for i in range(sampled.NbPoints())]
            result.append(np.array([(p.X(), -p.Y()) for p in points]))
        explorer.Next()
    return result


def draw(shape: TopoDS_Shape, view: tuple[float, float, float]) -> Drawing:
    """Project a shape as seen from ``view``, a direction pointing from the part to the viewer."""
    direction = np.array(view, float) / np.linalg.norm(view)
    right = np.cross([0, 0, 1.0], direction)
    right /= np.linalg.norm(right)
    algorithm = HLRBRep_Algo()
    algorithm.Add(shape)
    algorithm.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*direction), gp_Dir(*right))))
    algorithm.Update()
    algorithm.Hide()
    parts = HLRBRep_HLRToShape(algorithm)
    sharp = _lines(parts.VCompound(), 0.02) + _lines(parts.OutLineVCompound(), 0.02)
    return Drawing(sharp, _lines(parts.Rg1LineVCompound(), 0.02))


def paths(drawing: Drawing, x: float, y: float, width: float, height: float, stroke: float = 1.3) -> str:
    """SVG paths that fit a drawing into a rectangle."""
    low, high = drawing.bounds
    scale = min(width / (high[0] - low[0]), height / (high[1] - low[1]))
    shift = np.array([x + width / 2, y + height / 2]) - scale * (low + high) / 2
    rows = []
    for lines, colour, weight in ((drawing.smooth, SOFT, stroke * 0.6), (drawing.sharp, INK, stroke)):
        data = " ".join(
            "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in line * scale + shift) for line in lines if len(line)
        )
        if data:
            rows.append(f'<path d="{data}" stroke="{colour}" stroke-width="{weight:.2f}"/>')
    return '<g fill="none" stroke-linecap="round" stroke-linejoin="round">\n' + "\n".join(rows) + "\n</g>"


def svg(width: int, height: int, body: str, label: str, background: str = PAPER) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{label}">\n<rect width="{width}" height="{height}" rx="10" fill="{background}"/>\n'
        f"{body}\n</svg>\n"
    )
